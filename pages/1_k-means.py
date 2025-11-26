import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import silhouette_score
import folium
from streamlit_folium import st_folium
import warnings
import io
import os
import json
from utils import match_cities_with_coordinates, calculate_city_metrics, get_feature_descriptions, clean_city_name
warnings.filterwarnings('ignore')

# Set page config
st.set_page_config(
    page_title="Clustering K-Means Data Pembelian Per Kota/Kabupaten",
    page_icon="📊",
    layout="wide"
)

# Custom CSS to fix layer control display issues
st.markdown("""
<style>
    /* Fix for Folium layer control being cut off */
    .folium-control {
        z-index: 1000 !important;
        max-height: 80vh !important;
        overflow-y: auto !important;
    }
    
    /* Ensure map container has enough space */
    .stFolium {
        margin: 20px 0 !important;
        padding: 10px !important;
    }
    
    /* Fix layer control positioning */
    .leaflet-control-layers {
        max-height: 300px !important;
        overflow-y: auto !important;
        background: white !important;
        border: 2px solid #ccc !important;
        border-radius: 5px !important;
        padding: 10px !important;
    }
    
    /* Ensure checkboxes are visible */
    .leaflet-control-layers input[type="checkbox"] {
        margin-right: 8px !important;
        transform: scale(1.2) !important;
    }
    
    /* Better label styling */
    .leaflet-control-layers label {
        font-size: 14px !important;
        font-weight: 500 !important;
        margin: 5px 0 !important;
        cursor: pointer !important;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📊 Clustering K-Means Data Pembelian Per Kota/Kabupaten")
st.markdown("---")

@st.cache_data
def load_city_data():
    """Load city data for mapping"""
    # Load city data
    cities_df = pd.read_csv('daftar-kota.csv')
    return cities_df

def load_sales_data_from_file(uploaded_file):
    """Load sales data from uploaded file"""
    try:
        if uploaded_file.name.endswith('.csv'):
            sales_df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            sales_df = pd.read_excel(uploaded_file)
        else:
            st.error("Format file tidak didukung. Gunakan file CSV atau Excel (.xlsx, .xls)")
            return None
        
        return sales_df
    except Exception as e:
        st.error(f"Error membaca file: {str(e)}")
        return None

def validate_sales_data(sales_df):
    """Validate that the uploaded sales data has required columns"""
    required_columns = ['Kota/Kabupaten', 'Provinsi', 'Total Harga Produk', 'Jumlah']
    
    missing_columns = [col for col in required_columns if col not in sales_df.columns]
    
    if missing_columns:
        st.error(f"Kolom yang diperlukan tidak ditemukan: {', '.join(missing_columns)}")
        st.info("Kolom yang diperlukan: Kota/Kabupaten, Provinsi, Total Harga Produk, Jumlah")
        return False
    
    return True

@st.cache_data
def preprocess_sales_data(sales_df):
    """Preprocess sales data for clustering"""
    # Use utility function for comprehensive metrics
    city_metrics = calculate_city_metrics(sales_df)
    return city_metrics

@st.cache_data
def preprocess_city_data(cities_df):
    """Preprocess city data for mapping"""
    # Filter only cities and regencies (type = 2)
    cities_filtered = cities_df.copy()
    
    # Convert coordinates to float
    cities_filtered['latitude'] = pd.to_numeric(cities_filtered['latitude'], errors='coerce')
    cities_filtered['longitude'] = pd.to_numeric(cities_filtered['longitude'], errors='coerce')
    
    # Clean city names for matching
    cities_filtered['name_clean'] = cities_filtered['name'].str.upper()
    
    return cities_filtered

@st.cache_data
def load_geojson_centroids(geojson_dir: str = 'geojson'):
    """Load GeoJSON files and compute centroids for administrative areas.

    Returns a dict mapping cleaned area names to (latitude, longitude).
    """
    name_to_centroid = {}

    def ensure_ring_closed(ring_coords):
        if not ring_coords:
            return ring_coords
        if ring_coords[0] != ring_coords[-1]:
            ring_coords = ring_coords + [ring_coords[0]]
        return ring_coords

    def polygon_centroid(rings):
        # Use only the exterior ring for centroid calculation
        if not rings:
            return None
        exterior = ensure_ring_closed(rings[0])
        area_sum = 0.0
        centroid_x_sum = 0.0
        centroid_y_sum = 0.0
        for i in range(len(exterior) - 1):
            x0, y0 = exterior[i]
            x1, y1 = exterior[i + 1]
            cross = x0 * y1 - x1 * y0
            area_sum += cross
            centroid_x_sum += (x0 + x1) * cross
            centroid_y_sum += (y0 + y1) * cross
        if area_sum == 0:
            # Fallback: average of points
            xs = [p[0] for p in exterior]
            ys = [p[1] for p in exterior]
            return (sum(xs) / len(xs), sum(ys) / len(ys))
        area = area_sum / 2.0
        cx = centroid_x_sum / (6.0 * area)
        cy = centroid_y_sum / (6.0 * area)
        return (cx, cy)

    def geometry_centroid(geometry):
        if geometry is None:
            return None
        gtype = geometry.get('type')
        coords = geometry.get('coordinates')
        if gtype == 'Point':
            # coords: [lon, lat]
            return (coords[0], coords[1])
        if gtype == 'MultiPoint':
            if not coords:
                return None
            xs = [p[0] for p in coords]
            ys = [p[1] for p in coords]
            return (sum(xs) / len(xs), sum(ys) / len(ys))
        if gtype == 'Polygon':
            return polygon_centroid(coords)
        if gtype == 'MultiPolygon':
            if not coords:
                return None
            weighted_cx = 0.0
            weighted_cy = 0.0
            total_area = 0.0
            for poly in coords:
                c = polygon_centroid(poly)
                if c is None:
                    continue
                # Approximate area using exterior ring area_sum/2
                exterior = ensure_ring_closed(poly[0]) if poly and poly[0] else []
                area_sum = 0.0
                for i in range(len(exterior) - 1):
                    x0, y0 = exterior[i]
                    x1, y1 = exterior[i + 1]
                    area_sum += x0 * y1 - x1 * y0
                area = abs(area_sum) / 2.0
                weighted_cx += c[0] * area
                weighted_cy += c[1] * area
                total_area += area
            if total_area == 0.0:
                return None
            return (weighted_cx / total_area, weighted_cy / total_area)
        return None

    def extract_feature_name(properties: dict):
        if not properties:
            return None
        candidate_keys = [
            'name', 'NAME', 'NamObj', 'NAMOBJ', 'WADMKK', 'WADMKC',
            'kabupaten_kota', 'kab_kota', 'KABKOT', 'KAB_KOTA',
            'adm2_en', 'adm2_id', 'ADM2_EN', 'ADM2_ID', 'CITY', 'KOTAKAB'
        ]
        for key in candidate_keys:
            if key in properties and properties[key]:
                return str(properties[key])
        # Fallback: try any string-looking property
        for key, val in properties.items():
            if isinstance(val, str) and val.strip():
                return val
        return None

    if not os.path.isdir(geojson_dir):
        return name_to_centroid

    for fname in os.listdir(geojson_dir):
        if not fname.lower().endswith('.geojson'):
            continue
        fpath = os.path.join(geojson_dir, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            continue
        features = []
        if isinstance(data, dict) and data.get('type') == 'FeatureCollection':
            features = data.get('features', [])
        elif isinstance(data, dict) and data.get('type') == 'Feature':
            features = [data]
        else:
            continue
        for feat in features:
            props = feat.get('properties', {})
            geom = feat.get('geometry')
            name_val = extract_feature_name(props)
            if not name_val:
                continue
            centroid = geometry_centroid(geom)
            if centroid is None:
                continue
            # GeoJSON uses (lon, lat); convert to (lat, lon) for folium
            lon, lat = centroid
            cleaned = clean_city_name(name_val)
            # Only set if not existing to keep first occurrence
            if cleaned and cleaned not in name_to_centroid:
                name_to_centroid[cleaned] = (lat, lon)

    return name_to_centroid

def format_rupiah(value):
    """Format angka menjadi format rupiah Indonesia yang benar"""
    if pd.isna(value) or value is None:
        return 'Rp 0'
    
    try:
        # Convert to float and handle negative values
        num_value = float(value)
        if num_value < 0:
            return 'Rp 0'
        
        # Format with thousand separators - use dot (.) for Indonesian format
        # Ensure proper formatting for Indonesian currency
        formatted = f"Rp {num_value:,.0f}".replace(',', '.')
        
        # Debug: print the formatting process
        print(f"DEBUG format_rupiah: {value} -> {num_value} -> {formatted}")
        
        return formatted
    except (ValueError, TypeError) as e:
        print(f"ERROR format_rupiah: {value} -> {e}")
        return 'Rp 0'

def find_optimal_k(data, max_k=10):
    """Find optimal number of clusters using silhouette score"""
    silhouette_scores = []
    k_values = range(3, min(max_k + 1, len(data) + 1))
    
    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(data)
        silhouette_avg = silhouette_score(data, cluster_labels)
        silhouette_scores.append(silhouette_avg)
    
    optimal_k = k_values[np.argmax(silhouette_scores)]
    return optimal_k, silhouette_scores, k_values

def create_cluster_map(clustered_data, cities_data, geo_centroids=None):
    """Create an interactive map with clusters"""
    # Create base map centered on Indonesia
    m = folium.Map(
        location=[-2.548926, 118.014863],
        zoom_start=5,
        tiles='OpenStreetMap'
    )
    
    # Color palette for clusters
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'beige', 'darkblue', 'darkgreen']
    
    # Map city name -> cluster and metrics for styling
    name_to_cluster = {}
    name_to_data = {}
    admin_type_mapping = {}  # Track ADMIN_TYPE for each city
    
    for _, row in clustered_data.iterrows():
        cleaned = clean_city_name(row['Kota/Kabupaten'])
        name_to_cluster[cleaned] = int(row['Cluster']) if pd.notna(row['Cluster']) else None
        name_to_data[cleaned] = {
            'original_name': row['Kota/Kabupaten'],
            'cluster': int(row['Cluster']) if pd.notna(row['Cluster']) else None,
            'total_penjualan': row['Total_Penjualan'],
            'jumlah_transaksi': row['Jumlah_Transaksi'],
            'rata_rata_transaksi': row['Rata_Rata_Transaksi']
        }
        
        # Determine expected ADMIN_TYPE based on original name
        original_name = row['Kota/Kabupaten'].upper()
        if original_name.startswith('KOTA '):
            admin_type_mapping[cleaned] = 'Kota'
        elif original_name.startswith(('KABUPATEN ', 'KAB. ')):
            admin_type_mapping[cleaned] = 'Kabupaten'
        else:
            # Try to infer from the name pattern
            if 'KOTA' in original_name:
                admin_type_mapping[cleaned] = 'Kota'
            elif 'KABUPATEN' in original_name or 'KAB.' in original_name:
                admin_type_mapping[cleaned] = 'Kabupaten'
            else:
                admin_type_mapping[cleaned] = 'Unknown'
    
    # Debug: Track matching
    matched_cities = set()
    unmatched_geojson = []

    # Helper to extract best name from feature properties
    def extract_feature_name(properties: dict):
        if not properties:
            return None
        
        # Priority order for GeoJSON properties based on your file structure
        candidate_keys = [
            'NAMA_BERSIH',  # Clean name without prefix
            'Kabupaten',    # Full name with prefix
            'name', 'NAME', 'NamObj', 'NAMOBJ', 'WADMKK', 'WADMKC',
            'kabupaten_kota', 'kab_kota', 'KABKOT', 'KAB_KOTA',
            'adm2_en', 'adm2_id', 'ADM2_EN', 'ADM2_ID', 'CITY', 'KOTAKAB'
        ]
        
        for key in candidate_keys:
            if key in properties and properties[key]:
                name = str(properties[key]).strip()
                if name:
                    return name
        
        # Fallback: try any string-looking property
        for key, val in properties.items():
            if isinstance(val, str) and val.strip():
                return val.strip()
        return None

    # Feature group for boundaries
    boundaries_group = folium.FeatureGroup(name='Batas Administrasi', show=True)

    # Enhanced name matching function with ADMIN_TYPE validation
    def find_matching_city(geojson_name, geojson_admin_type):
        if not geojson_name:
            return None
        
        # Try direct cleaned match first with strict ADMIN_TYPE validation
        cleaned_geojson = clean_city_name(geojson_name)
        if cleaned_geojson in name_to_cluster:
            expected_admin_type = admin_type_mapping.get(cleaned_geojson)
            # STRICT: Must match both name and ADMIN_TYPE exactly
            if expected_admin_type and geojson_admin_type and expected_admin_type == geojson_admin_type:
                return cleaned_geojson
        
        # NO FUZZY MATCHING - Only exact matches with correct ADMIN_TYPE
        # This prevents false matches like KABUPATEN BOGOR matching KOTA BOGOR
        return None

    # Style and highlight functions with strict validation
    def style_function(feature):
        props = feature.get('properties', {})
        name_val = extract_feature_name(props)
        geojson_admin_type = props.get('ADMIN_TYPE')
        
        # Find matching city with STRICT ADMIN_TYPE validation
        matched_city = find_matching_city(name_val, geojson_admin_type)
        
        # Only proceed if we have an exact match
        if not matched_city:
            if name_val:
                unmatched_geojson.append(f"{name_val} ({geojson_admin_type})")
            return {
                'color': '#888888',
                'weight': 1,
                'fillColor': '#aaaaaa',
                'fillOpacity': 0.1
            }
        
        # Double-check: ensure the city actually exists in our clustering data
        cluster = name_to_cluster.get(matched_city)
        if cluster is None:
            return {
                'color': '#888888',
                'weight': 1,
                'fillColor': '#aaaaaa',
                'fillOpacity': 0.1
            }
        
        # Track successful match
        matched_cities.add(matched_city)
        
        color = colors[cluster % len(colors)]
        return {
            'color': color,
            'weight': 2,
            'fillColor': color,
            'fillOpacity': 0.4
        }

    def highlight_function(feature):
        base = style_function(feature)
        base['weight'] = 3
        base['fillOpacity'] = 0.3
        return base

    # Load all geojson files and add to map
    geojson_dir = 'geojson'
    if os.path.isdir(geojson_dir):
        for fname in os.listdir(geojson_dir):
            if not fname.lower().endswith('.geojson'):
                continue
            fpath = os.path.join(geojson_dir, fname)
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception:
                continue

            # Enrich minimal display properties for tooltip where possible
            if isinstance(data, dict) and data.get('type') == 'FeatureCollection':
                for feat in data.get('features', []) or []:
                    props = feat.setdefault('properties', {})
                    name_val = extract_feature_name(props)
                    geojson_admin_type = props.get('ADMIN_TYPE')
                    matched_city = find_matching_city(name_val, geojson_admin_type)
                    city_data = name_to_data.get(matched_city) if matched_city else None
                    
                    props['DISPLAY_NAME'] = name_val or '-'
                    props['ORIGINAL_CITY'] = city_data['original_name'] if city_data else 'Tidak ada data'
                    props['CLUSTER'] = city_data['cluster'] if city_data and city_data['cluster'] is not None else 'Tidak ada cluster'
                    props['TOTAL_PENJUALAN'] = format_rupiah(city_data['total_penjualan']) if city_data else 'Rp 0'
                    props['ADMIN_TYPE_DISPLAY'] = props.get('ADMIN_TYPE', '-')
                    props['ADMIN_TYPE_MATCH'] = '✅ Ada data' if city_data else '❌ Tidak ada data'
                    
            elif isinstance(data, dict) and data.get('type') == 'Feature':
                props = data.setdefault('properties', {})
                name_val = extract_feature_name(props)
                geojson_admin_type = props.get('ADMIN_TYPE')
                matched_city = find_matching_city(name_val, geojson_admin_type)
                city_data = name_to_data.get(matched_city) if matched_city else None
                
                props['DISPLAY_NAME'] = name_val or '-'
                props['ORIGINAL_CITY'] = city_data['original_name'] if city_data else 'Tidak ada data'
                props['CLUSTER'] = city_data['cluster'] if city_data and city_data['cluster'] is not None else 'Tidak ada cluster'
                props['TOTAL_PENJUALAN'] = format_rupiah(city_data['total_penjualan']) if city_data else 'Rp 0'
                props['ADMIN_TYPE_DISPLAY'] = props.get('ADMIN_TYPE', '-')
                props['ADMIN_TYPE_MATCH'] = '✅ Ada data' if city_data else '❌ Tidak ada data'

            gj = folium.GeoJson(
                data=data,
                style_function=style_function,
                highlight_function=highlight_function,
                name=fname
            )
            folium.GeoJsonTooltip(
                fields=['DISPLAY_NAME', 'ORIGINAL_CITY', 'CLUSTER', 'TOTAL_PENJUALAN', 'ADMIN_TYPE_DISPLAY', 'ADMIN_TYPE_MATCH'],
                aliases=['Nama GeoJSON', 'Nama Data', 'Cluster', 'Total Penjualan', 'Tipe Admin', 'Status Match'],
                sticky=True,
                style="""
                    background-color: white;
                    border: 2px solid black;
                    border-radius: 3px;
                    box-shadow: 3px;
                """
            ).add_to(gj)
            gj.add_to(boundaries_group)

    boundaries_group.add_to(m)
    
    # Create layer control with better positioning and styling
    layer_control = folium.LayerControl(
        position='topright',
        collapsed=False,
        overlay=True,
        control=True
    )
    layer_control.add_to(m)
    
    # Debug output (only show if there are issues)
    total_cities_in_data = len(name_to_cluster)
    successful_matches = len(matched_cities)
    
    # ADMIN_TYPE statistics
    admin_type_stats = {}
    for city, admin_type in admin_type_mapping.items():
        if city in matched_cities:
            admin_type_stats[admin_type] = admin_type_stats.get(admin_type, 0) + 1
    
    print(f"\n🔍 Debug Matching Info:")
    print(f"Cities in clustering data: {total_cities_in_data}")
    print(f"Successfully matched on map: {successful_matches}")
    print(f"Unmatched cities from data: {total_cities_in_data - successful_matches}")
    
    # Show actual cities in clustering data for verification
    print(f"\n📋 Cities in clustering data:")
    for city_clean, data in list(name_to_data.items())[:15]:  # Show first 15
        admin_type = admin_type_mapping.get(city_clean, 'Unknown')
        matched = "✅" if city_clean in matched_cities else "❌"
        print(f"  {matched} {data['original_name']} → {city_clean} ({admin_type})")
    if len(name_to_data) > 15:
        print(f"  ... and {len(name_to_data) - 15} more cities")
    
    if admin_type_stats:
        print(f"\n📊 ADMIN_TYPE Matching Statistics:")
        for admin_type, count in admin_type_stats.items():
            print(f"  {admin_type}: {count} cities matched")
    
    if successful_matches < total_cities_in_data:
        unmatched_data_cities = set(name_to_cluster.keys()) - matched_cities
        if unmatched_data_cities:
            print(f"\nCities in data but not found in GeoJSON:")
            for city in list(unmatched_data_cities)[:10]:  # Show first 10
                original = name_to_data[city]['original_name']
                expected_admin_type = admin_type_mapping.get(city, 'Unknown')
                print(f"  - {original} (cleaned: {city}, expected: {expected_admin_type})")
        
        if unmatched_geojson:
            unique_unmatched = list(set(unmatched_geojson))[:10]  # Show first 10
            print(f"\nGeoJSON areas without cluster data:")
            for area in unique_unmatched:
                print(f"  - {area}")
    
    return m

def main():
    # Sidebar Navigation and Info - Place this at the top
    st.sidebar.header("🧭 Menu Navigasi")
    
    st.sidebar.markdown("### 📊 Analisis")
    st.sidebar.markdown("- 🗺️ Peta Clustering")
    st.sidebar.markdown("- 📈 Statistik Cluster")
    st.sidebar.markdown("- 📊 Visualisasi Data")
    st.sidebar.markdown("- 🔍 Analisis Fitur")
    
    st.sidebar.markdown("### 📋 Data")
    st.sidebar.markdown("- 📄 Data Detail")
    st.sidebar.markdown("- 📤 Export Hasil")
    st.sidebar.markdown("- 📁 Info File")
    
    st.sidebar.markdown("### ⚙️ Pengaturan")
    st.sidebar.markdown("- 🎯 Fitur Clustering")
    st.sidebar.markdown("- 🔢 Jumlah Cluster")
    st.sidebar.markdown("- 🗺️ Status Peta")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🏠 Navigasi")
    if st.sidebar.button("🏠 Kembali ke Beranda"):
        st.switch_page("main_app.py")
    
    # Load city data
    cities_df = load_city_data()
    cities_data = preprocess_city_data(cities_df)
    
    # File upload section
    st.subheader("📁 Upload Data Pembelian")
    
    # Show sample data format
    with st.expander("📋 Format Data yang Diperlukan"):
        st.write("**Kolom yang diperlukan:**")
        st.write("- `Kota/Kabupaten`: Nama kota atau kabupaten")
        st.write("- `Provinsi`: Nama provinsi")
        st.write("- `Total Harga Produk`: Total harga produk (numerik)")
        st.write("- `Jumlah`: Kuantitas produk (numerik)")
        st.write("- `Harga produk`: Harga per unit (opsional)")
        st.write("- `No. Pesanan`: Nomor pesanan (opsional)")
        
        st.write("**Format file yang didukung:** CSV, Excel (.xlsx, .xls)")
        
        # Show sample data
        sample_data = pd.read_csv('contoh-data-penjualan.csv').head(3)
        st.write("**Contoh data:**")
        st.dataframe(sample_data, use_container_width=True)
        
        # Download template
        st.write("**Download Template:**")
        template_data = pd.read_csv('contoh-data-penjualan.csv').head(10)
        
        # CSV template
        csv_template = template_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Template CSV",
            data=csv_template,
            file_name="template_data_penjualan.csv",
            mime="text/csv"
        )
        
        # Excel template
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            template_data.to_excel(writer, sheet_name='Data Penjualan', index=False)
        excel_buffer.seek(0)
        
        st.download_button(
            label="📥 Download Template Excel",
            data=excel_buffer.getvalue(),
            file_name="template_data_penjualan.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    # File upload
    uploaded_file = st.file_uploader(
        "Pilih file data pembelian (CSV atau Excel)",
        type=['csv', 'xlsx', 'xls'],
        help="Upload file data pembelian dengan format yang sesuai"
    )
    
    # Check if file is uploaded
    if uploaded_file is None:
        st.info("👆 Silakan upload file data pembelian untuk memulai clustering")
        st.stop()
    
    # Load and validate sales data
    sales_df = load_sales_data_from_file(uploaded_file)
    if sales_df is None:
        st.stop()
    
    # Validate data structure
    if not validate_sales_data(sales_df):
        st.stop()
    
    # Show uploaded data info
    st.success(f"✅ File berhasil diupload: {uploaded_file.name}")
    st.write(f"📊 Data: {len(sales_df)} baris, {len(sales_df.columns)} kolom")
    
    # Show data preview
    with st.expander("👀 Preview Data yang Diupload"):
        st.write("**5 baris pertama:**")
        st.dataframe(sales_df.head(), use_container_width=True)
        
        st.write("**Informasi kolom:**")
        col_info = pd.DataFrame({
            'Kolom': sales_df.columns,
            'Tipe Data': sales_df.dtypes.astype(str),
            'Jumlah Non-Null': sales_df.count(),
            'Jumlah Null': sales_df.isnull().sum()
        })
        st.dataframe(col_info, use_container_width=True)
    
    # Preprocess sales data
    city_metrics = preprocess_sales_data(sales_df)
    
    # Show data info in main area
    st.subheader("📋 Informasi Data")
    col_info1, col_info2, col_info3 = st.columns(3)
    
    with col_info1:
        st.metric("Total Kota/Kabupaten", f"{len(city_metrics)}")
    with col_info2:
        st.metric("Total Transaksi", f"{city_metrics['Jumlah_Transaksi'].sum():,}")
    with col_info3:
        st.metric("Total Penjualan", f"Rp {city_metrics['Total_Penjualan'].sum():,.0f}")
    
    st.markdown("---")
    
    # === Pengaturan Clustering ===
    st.subheader("🎯 Pengaturan Clustering")

    # Get available features and their descriptions
    feature_descriptions = get_feature_descriptions()
    available_features = list(feature_descriptions.keys())

    # === Tambahan: Fitur 'Semua Data Produk' ===
    # Hitung total jumlah pembelian setiap produk per wilayah
    if all(col in sales_df.columns for col in ['Kota/Kabupaten', 'Nama Produk', 'Jumlah']):
        produk_per_wilayah = (
            sales_df.groupby(['Kota/Kabupaten', 'Nama Produk'])['Jumlah']
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )

        # Gabungkan semua kolom produk ke city_metrics
        city_metrics = city_metrics.merge(
            produk_per_wilayah,
            on='Kota/Kabupaten',
            how='left'
        )

        # Tambahkan opsi "Semua Data Produk"
        feature_descriptions['Semua Data Produk'] = (
            "Gunakan seluruh kolom produk (frekuensi pembelian per produk) sebagai fitur clustering"
        )
        available_features.append('Semua Data Produk')
    else:
        st.warning("Kolom 'Kota/Kabupaten', 'Nama Produk', atau 'Jumlah' tidak ditemukan pada dataset.")

    # === Pilihan fitur clustering ===
    features = st.multiselect(
        "Pilih fitur untuk clustering:",
        available_features,
        default=['Total_Penjualan', 'Jumlah_Transaksi', 'Rata_Rata_Transaksi'],
        key="fitur_clustering"  # 🔑 biar unik, gak error duplicate
    )

    # Jika user memilih “Semua Data Produk”, tambahkan seluruh kolom produk ke fitur
    if "Semua Data Produk" in features:
        if 'produk_per_wilayah' in locals():
            product_columns = [col for col in produk_per_wilayah.columns if col != 'Kota/Kabupaten']
            # Ganti 'Semua Data Produk' dengan semua kolom produk
            features = [f for f in features if f != "Semua Data Produk"]
            features.extend(product_columns)
        else:
            st.warning("Data produk tidak tersedia untuk digunakan sebagai fitur.")

    # Validasi pilihan fitur
    if not features:
        st.warning("Silakan pilih minimal satu fitur untuk clustering!")
        st.stop()

    # Siapkan data untuk clustering
    clustering_data = city_metrics[features].copy()

    
    # Apply MinMax scaling
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(clustering_data)
    scaled_df = pd.DataFrame(scaled_data, columns=features)
    
    # === Cari jumlah cluster optimal ===
    from sklearn.metrics import silhouette_score
    from sklearn.cluster import KMeans

    # Fungsi tambahan: Elbow Method
    def find_elbow_k(data, max_k=10):
        distortions = []
        K = range(2, max_k + 1)
        for k in K:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(data)
            distortions.append(kmeans.inertia_)  # inertia = total within-cluster sum of squares
        return K, distortions

    # Silhouette
    optimal_k, silhouette_scores, k_values = find_optimal_k(scaled_data)


    # Elbow
    elbow_k_values, elbow_distortions = find_elbow_k(scaled_data, max_k=10)

    # === Pilih metode penentuan jumlah cluster ===
    col_k1, col_k2 = st.columns(2)

    with col_k1:
        k_method = st.radio(
            "Pilih metode penentuan jumlah cluster:",
            ["Otomatis (Silhouette Score)", "Otomatis (Elbow Method)", "Manual"]
        )

    with col_k2:
        if k_method == "Otomatis (Silhouette Score)":
            n_clusters = optimal_k
            st.success(f"Jumlah cluster optimal (Silhouette): {optimal_k}")
        elif k_method == "Otomatis (Elbow Method)":
            # Ambil elbow berdasarkan perubahan besar antar inertia
            diffs = np.diff(elbow_distortions)
            elbow_k = np.argmin(diffs) + 2
            n_clusters = elbow_k
            st.success(f"Jumlah cluster optimal (Elbow): {elbow_k}")
        else:
            n_clusters = st.slider("Jumlah cluster:", 2, min(10, len(scaled_data)), 3)

    # === Visualisasi Silhouette & Elbow ===
    col_vis1, col_vis2 = st.columns(2)

    with col_vis1:
        fig_silhouette = px.line(
            x=k_values,
            y=silhouette_scores,
            title="📈 Silhouette Score vs Jumlah Cluster (K)",
            labels={'x': 'Jumlah Cluster (K)', 'y': 'Silhouette Score'}
        )
        fig_silhouette.add_vline(
            x=optimal_k,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Optimal K = {optimal_k}"
        )
        st.plotly_chart(fig_silhouette, use_container_width=True)

    with col_vis2:
        fig_elbow = px.line(
            x=elbow_k_values,
            y=elbow_distortions,
            title="💪 Elbow Method (Inertia vs Jumlah Cluster)",
            labels={'x': 'Jumlah Cluster (K)', 'y': 'Inertia (Distortion)'}
        )
        fig_elbow.add_vline(
            x=n_clusters,
            line_dash="dash",
            line_color="orange",
            annotation_text=f"K = {n_clusters}"
        )
        st.plotly_chart(fig_elbow, use_container_width=True)

    # === Lakukan clustering ===
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(scaled_data)

    # Tambahkan hasil cluster ke data
    city_metrics['Cluster'] = cluster_labels

    # Match cities with coordinates using utility function
    merged_data = match_cities_with_coordinates(city_metrics, cities_data)
    
    # Show matching status
    matched_count = merged_data['latitude'].notna().sum()
    unmatched_count = merged_data['latitude'].isna().sum()
    
    # Status peta
    col_status1, col_status2, col_status3 = st.columns(3)
    
    with col_status1:
        st.metric("Kota dengan Koordinat", f"{matched_count}")
    with col_status2:
        st.metric("Kota tanpa Koordinat", f"{unmatched_count}")
    with col_status3:
        if unmatched_count > 0:
            st.warning(f"⚠️ {unmatched_count} kota tidak akan ditampilkan di peta")
        else:
            st.success("✅ Semua kota memiliki koordinat")
    
    st.markdown("---")
    
    # Update sidebar Quick Info with dynamic data
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚡ Quick Info")
    st.sidebar.markdown(f"**File:** {uploaded_file.name}")
    st.sidebar.markdown(f"**Cluster:** {n_clusters}")
    st.sidebar.markdown(f"**Kota:** {len(city_metrics)}")
    st.sidebar.markdown(f"**Algoritma:** K-Means")
    st.sidebar.markdown(f"**Scaling:** MinMax")
    
    # Main content - Give more space to map
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("🗺️ Peta Clustering")
        
        # Create and display map (prefer GeoJSON centroids for marker positions)
        geo_centroids = load_geojson_centroids()
        cluster_map = create_cluster_map(merged_data, cities_data, geo_centroids)
        
        # Use larger container to prevent layer control from being cut off
        st_folium(cluster_map, width=900, height=700, use_container_width=True)
    
    with col2:
        st.subheader("📊 Statistik Cluster")
        
        # Cluster statistics
        cluster_stats = merged_data.groupby('Cluster').agg({
            'Total_Penjualan': ['mean', 'sum'],
            'Jumlah_Transaksi': ['mean', 'sum'],
            'Rata_Rata_Transaksi': 'mean'
        }).round(2)
        
        cluster_stats.columns = ['Avg_Total_Penjualan', 'Sum_Total_Penjualan', 'Avg_Jumlah_Transaksi', 'Sum_Jumlah_Transaksi', 'Avg_Rata_Transaksi']
        
        for cluster in range(n_clusters):
            with st.expander(f"Cluster {cluster}"):
                if cluster in cluster_stats.index:
                    stats = cluster_stats.loc[cluster]
                    st.write(f"**Rata-rata Total Penjualan:** Rp {stats['Avg_Total_Penjualan']:,.0f}")
                    st.write(f"**Total Penjualan:** Rp {stats['Sum_Total_Penjualan']:,.0f}")
                    st.write(f"**Rata-rata Jumlah Transaksi:** {stats['Avg_Jumlah_Transaksi']:.0f}")
                    st.write(f"**Total Transaksi:** {stats['Sum_Jumlah_Transaksi']:.0f}")
                    st.write(f"**Rata-rata Transaksi:** Rp {stats['Avg_Rata_Transaksi']:,.0f}")
                    
                    # Show cities in this cluster
                    cluster_cities = merged_data[merged_data['Cluster'] == cluster]['Kota/Kabupaten'].tolist()
                    st.write(f"**Kota/Kabupaten ({len(cluster_cities)}):**")
                    for city in cluster_cities[:5]:  # Show first 5
                        st.write(f"• {city}")
                    if len(cluster_cities) > 5:
                        st.write(f"• ... dan {len(cluster_cities) - 5} kota lainnya")
    
    # Additional visualizations
    st.markdown("---")
    st.subheader("📈 Visualisasi Clustering")
    
    col3, col4 = st.columns(2)
    
    with col3:
        # Silhouette score plot
        if k_method == "Otomatis (Silhouette Score)":
            fig_silhouette = px.line(
                x=k_values,
                y=silhouette_scores,
                title="Silhouette Score vs Number of Clusters",
                labels={'x': 'Number of Clusters', 'y': 'Silhouette Score'}
            )
            fig_silhouette.add_vline(x=optimal_k, line_dash="dash", line_color="red", annotation_text=f"Optimal K = {optimal_k}")
            st.plotly_chart(fig_silhouette, use_container_width=True)
    
    with col4:
        # Cluster distribution
        cluster_counts = merged_data['Cluster'].value_counts().sort_index()
        fig_dist = px.bar(
            x=cluster_counts.index,
            y=cluster_counts.values,
            title="Distribusi Cluster",
            labels={'x': 'Cluster', 'y': 'Jumlah Kota/Kabupaten'}
        )
        st.plotly_chart(fig_dist, use_container_width=True)
    
    # Feature importance in clusters
    st.subheader("🔍 Analisis Fitur per Cluster")
    
    # Create feature comparison chart
    feature_comparison = merged_data.groupby('Cluster')[features].mean()
    
    fig_features = go.Figure()
    
    for feature in features:
        fig_features.add_trace(go.Bar(
            name=feature,
            x=feature_comparison.index,
            y=feature_comparison[feature],
            text=[f'{val:,.0f}' for val in feature_comparison[feature]],
            textposition='auto'
        ))
    
    fig_features.update_layout(
        title="Rata-rata Fitur per Cluster",
        xaxis_title="Cluster",
        yaxis_title="Nilai",
        barmode='group'
    )
    
    st.plotly_chart(fig_features, use_container_width=True)
    
    # === Data table and export ===
    st.subheader("📋 Data Detail")

    # Pastikan kolom ada di dataset
    if all(col in sales_df.columns for col in ['Kota/Kabupaten', 'Nama Produk', 'Jumlah']):
        # Buat pivot: jumlah pembelian produk per wilayah
        produk_pivot = (
            sales_df.groupby(['Kota/Kabupaten', 'Nama Produk'])['Jumlah']
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )

        # Gabungkan dengan data cluster dan metrik kota
        display_data = merged_data.merge(
            produk_pivot,
            on='Kota/Kabupaten',
            how='left'
        )

        # Urutkan berdasarkan cluster
        display_data = display_data.sort_values('Cluster')

        # Tampilkan tabel lengkap dengan kolom penting di depan
        base_cols = ['Kota/Kabupaten', 'Provinsi', 'Cluster',
                    'Total_Penjualan', 'Jumlah_Transaksi', 'Rata_Rata_Transaksi']

        # Pastikan semua kolom penting ada
        existing_base_cols = [col for col in base_cols if col in display_data.columns]
        other_cols = [col for col in display_data.columns if col not in existing_base_cols]

        # Urutkan: kolom utama di depan, produk di belakang
        display_data = display_data[existing_base_cols + other_cols]

        # Tampilkan tabel
        st.dataframe(display_data, use_container_width=True)

    else:
        st.warning("Kolom 'Kota/Kabupaten', 'Nama Produk', atau 'Jumlah' tidak ditemukan di dataset.")

    
    # Export results
    st.subheader("📤 Export Hasil Clustering")
    
    col_export1, col_export2 = st.columns(2)
    
    with col_export1:
        # Export to CSV
        csv_data = display_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Hasil CSV",
            data=csv_data,
            file_name=f"hasil_clustering_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col_export2:
        # Export to Excel
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            display_data.to_excel(writer, sheet_name='Hasil Clustering', index=False)
            
            # Add cluster summary sheet
            cluster_summary = merged_data.groupby('Cluster').agg({
                'Total_Penjualan': ['count', 'sum', 'mean'],
                'Jumlah_Transaksi': ['sum', 'mean']
            }).round(2)
            cluster_summary.columns = ['Jumlah_Kota', 'Total_Penjualan', 'Rata_Penjualan', 'Total_Transaksi', 'Rata_Transaksi']
            cluster_summary.to_excel(writer, sheet_name='Ringkasan Cluster')
        
        excel_buffer.seek(0)
        st.download_button(
            label="📥 Download Hasil Excel",
            data=excel_buffer.getvalue(),
            file_name=f"hasil_clustering_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
# Kategori SI
    def kategori_silhouette(score):
        if score >= 0.71:
            return "Sangat Baik"
        elif score >= 0.51:
            return "Baik"
        elif score >= 0.26:
            return "Cukup"
        elif score >= 0.00:
            return "Buruk"
        else:
            return "Tidak Valid"
    
    # Additional information section
    st.markdown("---")
    st.subheader("ℹ️ Informasi Tambahan")
    
    # Create columns for additional info
    col_info1, col_info2, col_info3 = st.columns(3)
    
    with col_info1:
        st.markdown("#### 📁 Info File")
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Ukuran:** {uploaded_file.size / 1024:.1f} KB")
        st.write(f"**Baris:** {len(sales_df)}")
        st.write(f"**Kota:** {len(city_metrics)}")
    
    with col_info2:
        st.markdown("#### 📊 Info Cluster")
        st.write(f"**Jumlah Cluster:** {n_clusters}")
        st.write(f"**Fitur yang Dipilih:** {len(features)}")
        nilai_sil = silhouette_scores[k_values.index(n_clusters)]
        kategori_sil = kategori_silhouette(nilai_sil)
        st.write(f"**Silhouette Score:** {nilai_sil:.3f} ({kategori_sil})")

        
        # Show cluster distribution
        st.markdown("#### 📈 Distribusi Cluster")
        cluster_dist = merged_data['Cluster'].value_counts().sort_index()
        for cluster, count in cluster_dist.items():
            st.write(f"Cluster {cluster}: {count} kota")
    
    with col_info3:
        st.markdown("#### 🏆 Top 5 Kota")
        top_cities = merged_data.nlargest(5, 'Total_Penjualan')[['Kota/Kabupaten', 'Total_Penjualan', 'Cluster']]
        for idx, row in top_cities.iterrows():
            st.write(f"**{row['Kota/Kabupaten']}**")
            st.write(f"Rp {row['Total_Penjualan']:,.0f} [Cluster {row['Cluster']}]")
            st.write("")

       # === Tambahan: Tabel 5 Produk Terlaris per Wilayah ===
    st.markdown("#### 🛒 Top 5 Produk Terlaris per Wilayah")

    # Pastikan nama kolom cocok dengan dataset kamu
    required_cols = ['Kota/Kabupaten', 'Nama Produk', 'Jumlah']
    if all(col in sales_df.columns for col in required_cols):

        # Hitung total pembelian per produk di setiap kota
        top_products_per_city = (
            sales_df.groupby(['Kota/Kabupaten', 'Nama Produk'])['Jumlah']
            .sum()
            .reset_index()
            .sort_values(['Kota/Kabupaten', 'Jumlah'], ascending=[True, False])
        )

        # Ambil 5 produk teratas per kota
        top5_per_city = (
            top_products_per_city.groupby('Kota/Kabupaten')
            .head(5)
            .reset_index(drop=True)
        )

        # Tampilkan sebagai tabel Streamlit
        st.dataframe(top5_per_city.rename(columns={
            'Kota/Kabupaten': 'Wilayah',
            'Nama Produk': 'Nama Produk',
            'Jumlah': 'Jumlah Pembelian'
        }))
    else:
        st.warning("Kolom 'Kota/Kabupaten', 'Nama Produk', atau 'Jumlah' tidak ditemukan di dataset.")



if __name__ == "__main__":
    main()
