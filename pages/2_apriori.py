import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import warnings
import io
warnings.filterwarnings('ignore')


def load_apriori_data_from_file(uploaded_file):
    """Load apriori data from uploaded file"""
    try:
        if uploaded_file.name.endswith('.csv'):
            data_df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            data_df = pd.read_excel(uploaded_file)
        else:
            st.error("Format file tidak didukung. Gunakan file CSV atau Excel (.xlsx, .xls)")
            return None
        
        return data_df
    except Exception as e:
        st.error(f"Error membaca file: {str(e)}")
        return None

def validate_apriori_data(data_df):
    """Validate that the uploaded apriori data has required structure"""
    if len(data_df.columns) < 2:
        st.error("❌ Data harus memiliki minimal 2 kolom (Transaksi dan produk)")
        return False
    
    # Check if first column is transaction ID
    if not any(['transaksi' in col.lower() for col in data_df.columns[:1]]):
        st.warning("⚠️ Kolom pertama sebaiknya berisi ID Transaksi")
    
    # Check if data has any content
    if data_df.empty:
        st.error("❌ File data kosong!")
        return False
    
    # Check if we have enough data for analysis
    if len(data_df) < 2:
        st.error("❌ Data terlalu sedikit untuk analisis (minimal 2 transaksi)")
        return False
    
    # Check if we have any non-zero values in product columns
    product_columns = data_df.columns[1:]
    if len(product_columns) == 0:
        st.error("❌ Tidak ada kolom produk yang ditemukan!")
        return False
    
    # Show data structure info
    st.success(f"✅ Data valid: {len(data_df)} transaksi, {len(product_columns)} produk")
    
    return True

def preprocess_apriori_data(data_df):
    """Preprocess apriori data for analysis"""
    # Set first column as transaction ID
    data_df = data_df.copy()
    data_df.iloc[:, 0] = data_df.iloc[:, 0].astype(str)
    
    # Convert to binary (1 for purchase, 0 for no purchase)
    # Skip first column (transaction ID)
    product_columns = data_df.columns[1:]
    
    # Validate and convert product columns
    for col in product_columns:
        try:
            # Convert to numeric, fill NaN with 0
            data_df[col] = pd.to_numeric(data_df[col], errors='coerce').fillna(0)
            # Convert to binary (1 if > 0, 0 otherwise)
            data_df[col] = (data_df[col] > 0).astype(int)
        except Exception as e:
            st.error(f"❌ Error memproses kolom '{col}': {str(e)}")
            return None
    
    # Validate that we have binary data
    unique_values = set()
    for col in product_columns:
        unique_values.update(data_df[col].unique())
    
    if not unique_values.issubset({0, 1}):
        st.warning("⚠️ Data tidak sepenuhnya binary. Nilai yang ditemukan: " + str(sorted(unique_values)))
        st.info("💡 Data akan dikonversi ke binary (1 jika > 0, 0 jika = 0)")
    
    return data_df

def generate_frequent_itemsets(data_df, min_support):
    """Generate frequent itemsets using Apriori algorithm"""
    # Prepare data for mlxtend
    product_data = data_df.iloc[:, 1:]  # Skip transaction ID column
    
    # Validate data
    if product_data.empty:
        st.error("❌ Data produk kosong!")
        return pd.DataFrame()
    
    # Check if we have any purchases
    if product_data.sum().sum() == 0:
        st.error("❌ Tidak ada pembelian yang ditemukan dalam data!")
        return pd.DataFrame()
    
    # Check if min_support is too high
    total_transactions = len(product_data)
    min_transactions = min_support * total_transactions
    
    if min_transactions < 1:
        st.warning(f"⚠️ Min Support terlalu tinggi! Minimal {1/total_transactions:.3%} untuk data ini")
        return pd.DataFrame()
    
    try:
        # Generate frequent itemsets
        frequent_itemsets = apriori(product_data, min_support=min_support, use_colnames=True)
        return frequent_itemsets
    except Exception as e:
        st.error(f"❌ Error dalam algoritma Apriori: {str(e)}")
        return pd.DataFrame()

def generate_association_rules(frequent_itemsets, min_confidence):
    """Generate association rules from frequent itemsets"""
    # Check if frequent_itemsets is empty
    if frequent_itemsets.empty:
        return pd.DataFrame()
    
    # Check if we have at least 2 itemsets to create rules
    if len(frequent_itemsets) < 2:
        return pd.DataFrame()
    
    try:
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=min_confidence)
        
        # Sort by lift (descending) if rules exist
        if not rules.empty:
            rules = rules.sort_values('lift', ascending=False)
        
        return rules
    except Exception as e:
        st.error(f"Error generating association rules: {str(e)}")
        return pd.DataFrame()

def create_apriori_page():
    st.title("🛒 Analisis Apriori - Association Rules")
    st.markdown("---")
    
    # Sidebar Navigation and Info
    st.sidebar.header("🧭 Menu Navigasi")
    
    st.sidebar.markdown("### 📊 Analisis")
    st.sidebar.markdown("- 🛍️ Frequent Itemsets")
    st.sidebar.markdown("- 🔗 Association Rules")
    st.sidebar.markdown("- 📈 Visualisasi")
    st.sidebar.markdown("- 📊 Statistik")
    
    st.sidebar.markdown("### 📋 Data")
    st.sidebar.markdown("- 📄 Data Detail")
    st.sidebar.markdown("- 📤 Export Hasil")
    st.sidebar.markdown("- 📁 Info File")
    
    st.sidebar.markdown("### ⚙️ Pengaturan")
    st.sidebar.markdown("- 🎯 Min Support")
    st.sidebar.markdown("- 🔢 Min Confidence")
    st.sidebar.markdown("- 📊 Parameter Apriori")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🏠 Navigasi")
    if st.sidebar.button("🏠 Kembali ke Beranda"):
        st.switch_page("main_app.py")
    
    # File upload section
    st.subheader("📁 Upload Data Transaksi")
    
    # Show sample data format
    with st.expander("📋 Format Data yang Diperlukan"):
        st.write("**Struktur data yang diperlukan:**")
        st.write("- **Kolom 1**: ID Transaksi (wajib)")
        st.write("- **Kolom 2+**: Produk (wajib)")
        st.write("- **Nilai**: 1 = dibeli, 0 = tidak dibeli")
        
        st.write("**Format file yang didukung:** CSV, Excel (.xlsx, .xls)")
        
        st.write("**⚠️ PENTING:** Data harus dalam format binary (1/0) bukan jumlah atau harga!")
        
        # Show sample data
        try:
            sample_data = pd.read_csv('contoh-data-apriori.csv').head(5)
            st.write("**Contoh data dari file template:**")
            st.dataframe(sample_data, use_container_width=True)
        except:
            st.write("**Contoh struktur yang benar:**")
            st.write("Transaksi,Produk1,Produk2,Produk3")
            st.write("1,1,0,1")
            st.write("2,0,1,1")
            st.write("3,1,1,0")
            st.write("4,1,0,0")
            st.write("5,0,1,1")
        
        st.write("**💡 Tips:**")
        st.write("- Pastikan ada minimal 2 transaksi")
        st.write("- Pastikan ada minimal 2 produk")
        st.write("- Gunakan nilai 1 untuk dibeli, 0 untuk tidak dibeli")
        st.write("- Jangan gunakan nilai kosong atau NaN")
        
        # Download template
        st.write("**Download Template:**")
        try:
            template_data = pd.read_csv('contoh-data-apriori.csv').head(10)
            
            # CSV template
            csv_template = template_data.to_csv(index=False)
            st.download_button(
                label="📥 Download Template CSV",
                data=csv_template,
                file_name="template_data_apriori.csv",
                mime="text/csv"
            )
            
            # Excel template
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                template_data.to_excel(writer, sheet_name='Data Transaksi', index=False)
            excel_buffer.seek(0)
            
            st.download_button(
                label="📥 Download Template Excel",
                data=excel_buffer.getvalue(),
                file_name="template_data_apriori.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except:
            st.info("Template akan tersedia setelah upload file pertama")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Pilih file data transaksi (CSV atau Excel)",
        type=['csv', 'xlsx', 'xls'],
        help="Upload file data transaksi dengan format yang sesuai"
    )
    
    # Check if file is uploaded
    if uploaded_file is None:
        st.info("👆 Silakan upload file data transaksi untuk memulai analisis Apriori")
        st.stop()
    
    # Load and validate data
    data_df = load_apriori_data_from_file(uploaded_file)
    if data_df is None:
        st.stop()
    
    # Validate data structure
    if not validate_apriori_data(data_df):
        st.stop()
    
    # Show uploaded data info
    st.success(f"✅ File berhasil diupload: {uploaded_file.name}")
    st.write(f"📊 Data: {len(data_df)} transaksi, {len(data_df.columns)-1} produk")
    
    # Show data preview
    with st.expander("👀 Preview Data yang Diupload"):
        st.write("**5 baris pertama:**")
        st.dataframe(data_df.head(), use_container_width=True)
        
        st.write("**Informasi kolom:**")
        col_info = pd.DataFrame({
            'Kolom': data_df.columns,
            'Tipe Data': data_df.dtypes.astype(str),
            'Jumlah Non-Null': data_df.count(),
            'Jumlah Null': data_df.isnull().sum()
        })
        st.dataframe(col_info, use_container_width=True)
    
    # Preprocess data
    processed_data = preprocess_apriori_data(data_df)
    
    if processed_data is None:
        st.error("❌ Gagal memproses data!")
        st.stop()
    
    # Additional validation after preprocessing
    if processed_data.empty:
        st.error("❌ Data kosong setelah preprocessing!")
        st.stop()
    
    # Check if we have any purchases after preprocessing
    product_data = processed_data.iloc[:, 1:]
    if product_data.sum().sum() == 0:
        st.error("❌ Tidak ada pembelian yang ditemukan setelah preprocessing!")
        st.stop()
    
    # Show data info
    st.subheader("📋 Informasi Data")
    col_info1, col_info2, col_info3 = st.columns(3)
    
    with col_info1:
        st.metric("Total Transaksi", f"{len(processed_data)}")
    with col_info2:
        st.metric("Total Produk", f"{len(processed_data.columns)-1}")
    with col_info3:
        total_purchases = processed_data.iloc[:, 1:].sum().sum()
        st.metric("Total Pembelian", f"{total_purchases}")
    
    st.markdown("---")
    
    # Apriori parameters
    st.subheader("⚙️ Pengaturan Apriori")
    
    col_param1, col_param2 = st.columns(2)
    
    with col_param1:
        # Calculate recommended min_support based on data size
        total_transactions = len(processed_data)
        recommended_min_support = max(0.01, 2.0 / total_transactions)  # At least 2 transactions
        
        min_support = st.slider(
            "Minimum Support:",
            min_value=0.01,
            max_value=0.5,
            value=min(0.1, recommended_min_support * 2),  # Use recommended or 0.1, whichever is lower
            step=0.01,
            help=f"Minimum support untuk frequent itemsets. Direkomendasikan: {recommended_min_support:.3%} (minimal 2 transaksi)"
        )
        st.write(f"**Support:** {min_support:.2%}")
        st.write(f"**Minimal transaksi:** {min_support * total_transactions:.0f}")
        
        if min_support * total_transactions < 2:
            st.warning("⚠️ Support terlalu tinggi! Minimal 2 transaksi diperlukan")
    
    with col_param2:
        min_confidence = st.slider(
            "Minimum Confidence:",
            min_value=0.1,
            max_value=1.0,
            value=0.5,
            step=0.05,
            help="Minimum confidence untuk association rules"
        )
        st.write(f"**Confidence:** {min_confidence:.2%}")
    
    # Generate frequent itemsets
    with st.spinner("Menghitung frequent itemsets..."):
        frequent_itemsets = generate_frequent_itemsets(processed_data, min_support)
        
        # Debug info
        st.info(f"📊 Data untuk analisis: {len(processed_data)} transaksi, {len(processed_data.columns)-1} produk")
        st.info(f"🎯 Min Support: {min_support:.2%} ({min_support * len(processed_data):.0f} transaksi minimum)")
        
        if frequent_itemsets.empty:
            st.warning("⚠️ Tidak ada frequent itemsets yang ditemukan!")
            st.warning("💡 Coba turunkan nilai Min Support atau periksa format data")
            
            # Show data sample for debugging
            with st.expander("🔍 Debug: Sample Data"):
                st.write("**Data yang diproses (5 baris pertama):**")
                st.dataframe(processed_data.head(), use_container_width=True)
                
                st.write("**Statistik data:**")
                st.write(f"- Total transaksi: {len(processed_data)}")
                st.write(f"- Total produk: {len(processed_data.columns)-1}")
                st.write(f"- Transaksi dengan pembelian: {(processed_data.iloc[:, 1:] > 0).any(axis=1).sum()}")
                st.write(f"- Produk yang dibeli: {(processed_data.iloc[:, 1:] > 0).any(axis=0).sum()}")
    
    # Generate association rules only if we have frequent itemsets
    if not frequent_itemsets.empty:
        with st.spinner("Menghitung association rules..."):
            rules = generate_association_rules(frequent_itemsets, min_confidence)
    else:
        rules = pd.DataFrame()
        st.warning("⚠️ Tidak bisa membuat association rules tanpa frequent itemsets")
    
    # Show results
    st.markdown("---")
    st.subheader("📊 Hasil Analisis")
    
    # Summary metrics
    col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
    
    with col_sum1:
        st.metric("Frequent Itemsets", len(frequent_itemsets))
    with col_sum2:
        st.metric("Association Rules", len(rules))
    with col_sum3:
        if len(rules) > 0:
            max_lift = rules['lift'].max()
            st.metric("Max Lift", f"{max_lift:.3f}")
        else:
            st.metric("Max Lift", "N/A")
    with col_sum4:
        if len(rules) > 0:
            avg_confidence = rules['confidence'].mean()
            st.metric("Avg Confidence", f"{avg_confidence:.3f}")
        else:
            st.metric("Avg Confidence", "N/A")
    
    # Show frequent itemsets
    st.subheader("🛍️ Frequent Itemsets")
    if len(frequent_itemsets) > 0:
        # Convert itemsets to readable format
        frequent_itemsets_display = frequent_itemsets.copy()
        frequent_itemsets_display['itemsets'] = frequent_itemsets_display['itemsets'].apply(
            lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
        )
        frequent_itemsets_display['support_pct'] = frequent_itemsets_display['support'] * 100
        
        display_frequent = frequent_itemsets_display[['itemsets', 'support_pct']].head(10)
        display_frequent.columns = ['Produk', 'Support (%)']
        
        st.dataframe(display_frequent, use_container_width=True)
    else:
        st.warning("Tidak ada frequent itemsets yang ditemukan dengan support minimum yang diberikan")
    
    # Show association rules
    st.subheader("🔗 Association Rules")
    if len(rules) > 0:

        rules_display = rules.copy()
        rules_display["antecedents"] = rules_display["antecedents"].apply(lambda x: ", ".join(list(x)))
        rules_display["consequents"] = rules_display["consequents"].apply(lambda x: ", ".join(list(x)))

        display_rules = rules_display[
            ["antecedents", "consequents", "support", "confidence", "lift"]
        ].copy()

        display_rules.columns = ["Antecedent", "Consequent", "Support", "Confidence", "Lift"]

        display_rules["Support"] = display_rules["Support"].astype(float).round(3)
        display_rules["Confidence"] = display_rules["Confidence"].astype(float).round(3)
        display_rules["Lift"] = display_rules["Lift"].astype(float).round(3)

        st.dataframe(display_rules.head(10), use_container_width=True)

        # Rekomendasi produk
        st.subheader("🛒 Rekomendasi Produk")
        if len(display_rules) > 0:
            for _, row in display_rules.head(10).iterrows():
                st.write(
                    f"- Pelanggan yang membeli **{row['Antecedent']}** "
                    f"biasanya juga membeli **{row['Consequent']}** "
                    f"(confidence: {row['Confidence']}, lift: {row['Lift']})."
                )
        else:
            st.info("Tidak dapat membuat rekomendasi karena tabel rules kosong.")

    else:
        st.warning("Tidak ada association rules ditemukan.")

    
    # Visualizations
    if len(rules) > 0:
        st.markdown("---")
        st.subheader("📈 Visualisasi")
        
        col_viz1, col_viz2 = st.columns(2)
        
        with col_viz1:
            # Support vs Confidence scatter plot
            # Create a copy of rules with string representations for plotting
            rules_plot = rules.copy()
            rules_plot['antecedents_str'] = rules_plot['antecedents'].apply(
                lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
            )
            rules_plot['consequents_str'] = rules_plot['consequents'].apply(
                lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
            )
            
            fig_scatter = px.scatter(
                rules_plot,
                x='support',
                y='confidence',
                size='lift',
                hover_data=['antecedents_str', 'consequents_str'],
                title="Support vs Confidence (Size = Lift)",
                labels={'support': 'Support', 'confidence': 'Confidence'}
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
        
        with col_viz2:
            # Top rules by lift
            top_rules = rules.head(10)
            # Create labels for the rules
            rule_labels = []
            for idx, rule in top_rules.iterrows():
                antecedent = ', '.join(list(rule['antecedents']))
                consequent = ', '.join(list(rule['consequents']))
                rule_labels.append(f"{antecedent} → {consequent}")
            
            fig_lift = px.bar(
                x=rule_labels,
                y=top_rules['lift'],
                title="Top 10 Rules by Lift",
                labels={'x': 'Rules', 'y': 'Lift'}
            )
            fig_lift.update_xaxes(tickangle=45)
            st.plotly_chart(fig_lift, use_container_width=True)
        
        # top rules
        st.subheader("🕸️Top Rules")
        if len(rules) > 0:
            # Create top rules
            network_data = []
            for idx, rule in rules.head(10).iterrows():
                antecedent = ', '.join(list(rule['antecedents']))
                consequent = ', '.join(list(rule['consequents']))
                network_data.append({
                    'from': antecedent,
                    'to': consequent,
                    'lift': rule['lift'],
                    'confidence': rule['confidence']
                })
            
            network_df = pd.DataFrame(network_data)
            st.dataframe(network_df, use_container_width=True)
    
    # Export results
    st.markdown("---")
    st.subheader("📤 Export Hasil")
    
    col_export1, col_export2 = st.columns(2)
    
    with col_export1:
        if len(frequent_itemsets) > 0:
            # Export frequent itemsets
            frequent_export = frequent_itemsets.copy()
            frequent_export['itemsets'] = frequent_export['itemsets'].apply(
                lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
            )
            frequent_export['support_pct'] = frequent_export['support'] * 100
            
            csv_frequent = frequent_export[['itemsets', 'support_pct']].to_csv(index=False)
            st.download_button(
                label="📥 Download Frequent Itemsets CSV",
                data=csv_frequent,
                file_name=f"frequent_itemsets_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    with col_export2:
        if len(rules) > 0:
            # Export association rules
            rules_export = rules.copy()
            rules_export['antecedents'] = rules_export['antecedents'].apply(
                lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
            )
            rules_export['consequents'] = rules_export['consequents'].apply(
                lambda x: ', '.join(list(x)) if len(x) > 0 else 'Empty'
            )
            
            csv_rules = rules_export[['antecedents', 'consequents', 'support', 'confidence', 'lift']].to_csv(index=False)
            st.download_button(
                label="📥 Download Association Rules CSV",
                data=csv_rules,
                file_name=f"association_rules_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    # Additional information
    st.markdown("---")
    st.subheader("ℹ️ Informasi Tambahan")
    
    col_info1, col_info2, col_info3 = st.columns(3)
    
    with col_info1:
        st.markdown("#### 📁 Info File")
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Ukuran:** {uploaded_file.size / 1024:.1f} KB")
        st.write(f"**Transaksi:** {len(processed_data)}")
        st.write(f"**Produk:** {len(processed_data.columns)-1}")
    
    with col_info2:
        st.markdown("#### ⚙️ Parameter")
        st.write(f"**Min Support:** {min_support:.2%}")
        st.write(f"**Min Confidence:** {min_confidence:.2%}")
        st.write(f"**Frequent Itemsets:** {len(frequent_itemsets)}")
        st.write(f"**Association Rules:** {len(rules)}")
    
    with col_info3:
        st.markdown("#### 📊 Statistik")
        if len(rules) > 0:

            max_lift = rules['lift'].max()
            avg_lift = rules['lift'].mean()
            max_conf = rules['confidence'].max()
            avg_conf = rules['confidence'].mean()

            # --- Kategori Lift ---
            def kategori_lift(value):
                if value < 1:
                    return "tidak berkaitan"
                elif value < 2:
                    return "berkaitan lemah"
                elif value < 5:
                    return "berkaitan kuat"
                else:
                    return "sangat berkaitan"

            # --- Kategori Confidence ---
            def kategori_conf(value):
                if value < 0.50:
                    return "lemah"
                elif value < 0.70:
                    return "cukup"
                elif value < 0.90:
                    return "kuat"
                else:
                    return "sangat kuat"

            # Tampilkan statistik + kategori
            st.write(f"**Max Lift:** {max_lift:.3f} ({kategori_lift(max_lift)})")
            st.write(f"**Avg Lift:** {avg_lift:.3f} ({kategori_lift(avg_lift)})")
            st.write(f"**Max Confidence:** {max_conf:.3f} ({kategori_conf(max_conf)})")
            st.write(f"**Avg Confidence:** {avg_conf:.3f} ({kategori_conf(avg_conf)})")

        else:
            st.write("Tidak ada rules yang ditemukan")


    

if __name__ == "__main__":
    create_apriori_page()
