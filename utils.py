import pandas as pd
import numpy as np
import re

def clean_city_name(city_name):
    """
    Clean city name for better matching
    """
    if pd.isna(city_name):
        return ""
    
    # Convert to string and uppercase
    city_name = str(city_name).upper()
    
    # Remove common prefixes
    prefixes_to_remove = ['KOTA ', 'KABUPATEN ', 'KAB. ', 'KOTA. ']
    for prefix in prefixes_to_remove:
        if city_name.startswith(prefix):
            city_name = city_name[len(prefix):]
    
    # Remove extra spaces and special characters
    city_name = re.sub(r'\s+', ' ', city_name).strip()
    city_name = re.sub(r'[^\w\s]', '', city_name)
    
    return city_name

def match_cities_with_coordinates(sales_data, cities_data):
    """
    Match sales data with city coordinates using fuzzy matching
    """
    # Clean city names in both datasets
    sales_data['Kota_Kabupaten_Clean'] = sales_data['Kota/Kabupaten'].apply(clean_city_name)
    cities_data['name_clean'] = cities_data['name'].apply(clean_city_name)
    
    # Create a mapping dictionary for exact matches
    city_mapping = {}
    for _, city_row in cities_data.iterrows():
        city_mapping[city_row['name_clean']] = {
            'latitude': city_row['latitude'],
            'longitude': city_row['longitude']
        }
    
    # Match cities
    matched_data = []
    unmatched_cities = []
    
    for _, sales_row in sales_data.iterrows():
        clean_city = sales_row['Kota_Kabupaten_Clean']
        
        if clean_city in city_mapping:
            # Exact match found
            coords = city_mapping[clean_city]
            row_data = sales_row.to_dict()
            row_data['latitude'] = coords['latitude']
            row_data['longitude'] = coords['longitude']
            matched_data.append(row_data)
        else:
            # No exact match, try partial matching
            best_match = None
            best_score = 0
            
            for city_name, coords in city_mapping.items():
                # Simple partial matching
                if clean_city in city_name or city_name in clean_city:
                    score = len(set(clean_city) & set(city_name)) / len(set(clean_city) | set(city_name))
                    if score > best_score and score > 0.5:  # Threshold for matching
                        best_score = score
                        best_match = coords
            
            if best_match:
                row_data = sales_row.to_dict()
                row_data['latitude'] = best_match['latitude']
                row_data['longitude'] = best_match['longitude']
                matched_data.append(row_data)
            else:
                unmatched_cities.append(clean_city)
                # Add row without coordinates
                row_data = sales_row.to_dict()
                row_data['latitude'] = np.nan
                row_data['longitude'] = np.nan
                matched_data.append(row_data)
    
    # Convert back to DataFrame
    result_df = pd.DataFrame(matched_data)
    
    # Print matching statistics (only in debug mode)
    total_cities = len(sales_data)
    matched_cities = len([row for row in matched_data if pd.notna(row['latitude'])])
    
    # Only print if there are unmatched cities
    if len(unmatched_cities) > 0:
        print(f"Total cities: {total_cities}")
        print(f"Matched cities: {matched_cities}")
        print(f"Unmatched cities: {total_cities - matched_cities}")
        print("\nUnmatched cities:")
        for city in set(unmatched_cities):
            print(f"  - {city}")
    
    return result_df

def calculate_city_metrics(sales_df):
    """
    Calculate comprehensive metrics for each city
    """
    # Check if data is already numeric, if not convert
    # Handle Indonesian number format (e.g., "263.000" -> 263000)
    if sales_df['Harga produk'].dtype == 'object':
        sales_df['Harga produk'] = sales_df['Harga produk'].astype(str).str.replace('.', '').astype(float)
    if sales_df['Total Harga Produk'].dtype == 'object':
        sales_df['Total Harga Produk'] = sales_df['Total Harga Produk'].astype(str).str.replace('.', '').astype(float)
    
    # Group by city and calculate metrics
    city_metrics = sales_df.groupby(['Kota/Kabupaten', 'Provinsi']).agg({
        'Total Harga Produk': ['sum', 'mean', 'count'],
        'Jumlah': ['sum', 'mean'],
        'Harga produk': ['mean', 'min', 'max'],
        'No. Pesanan': 'nunique'  # Unique orders
    }).reset_index()
    
    # Flatten column names
    city_metrics.columns = [
        'Kota/Kabupaten', 'Provinsi', 
        'Total_Penjualan', 'Rata_Rata_Transaksi', 'Jumlah_Transaksi',
        'Total_Quantity', 'Rata_Rata_Quantity',
        'Rata_Rata_Harga', 'Min_Harga', 'Max_Harga',
        'Jumlah_Order_Unik'
    ]
    
    # Calculate additional metrics
    city_metrics['Rata_Rata_Order_Value'] = city_metrics['Total_Penjualan'] / city_metrics['Jumlah_Order_Unik']
    city_metrics['Efisiensi_Penjualan'] = city_metrics['Total_Penjualan'] / city_metrics['Jumlah_Transaksi']
    
    return city_metrics

def get_feature_descriptions():
    """
    Get descriptions for clustering features
    """
    return {
        'Total_Penjualan': 'Total nilai penjualan dalam rupiah',
        'Rata_Rata_Transaksi': 'Rata-rata nilai per transaksi',
        'Jumlah_Transaksi': 'Banyaknya transaksi',
        'Total_Quantity': 'Total kuantitas produk terjual',
        'Rata_Rata_Harga': 'Rata-rata harga produk',
        'Rata_Rata_Quantity': 'Rata-rata kuantitas per transaksi',
        'Jumlah_Order_Unik': 'Banyaknya order unik',
        'Rata_Rata_Order_Value': 'Rata-rata nilai per order',
        'Efisiensi_Penjualan': 'Efisiensi penjualan (total/jumlah transaksi)'
    }
