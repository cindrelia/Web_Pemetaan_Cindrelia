"""
Demo script untuk menunjukkan cara kerja clustering data penjualan
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
import seaborn as sns

def demo_clustering():
    """Demo clustering dengan data sample"""
    
    print("=== DEMO CLUSTERING DATA PENJUALAN ===\n")
    
    # Load data
    print("1. Loading data...")
    sales_df = pd.read_csv('contoh-data-penjualan.csv')
    cities_df = pd.read_csv('daftar-kota.csv')
    
    print(f"   - Data penjualan: {len(sales_df)} transaksi")
    print(f"   - Data kota: {len(cities_df)} kota/kabupaten")
    
    # Preprocess sales data
    print("\n2. Preprocessing data...")
    # Data sudah dalam format numerik, tidak perlu konversi
    print(f"   - Tipe data 'Harga produk': {sales_df['Harga produk'].dtype}")
    print(f"   - Tipe data 'Total Harga Produk': {sales_df['Total Harga Produk'].dtype}")
    
    # Group by city
    city_metrics = sales_df.groupby(['Kota/Kabupaten', 'Provinsi']).agg({
        'Total Harga Produk': ['sum', 'mean', 'count'],
        'Jumlah': 'sum',
        'Harga produk': 'mean'
    }).reset_index()
    
    city_metrics.columns = ['Kota/Kabupaten', 'Provinsi', 'Total_Penjualan', 'Rata_Rata_Transaksi', 'Jumlah_Transaksi', 'Total_Quantity', 'Rata_Rata_Harga']
    
    print(f"   - Kota/kabupaten unik: {len(city_metrics)}")
    
    # Select features for clustering
    features = ['Total_Penjualan', 'Jumlah_Transaksi', 'Rata_Rata_Transaksi']
    clustering_data = city_metrics[features].copy()
    
    print(f"\n3. Fitur clustering: {features}")
    
    # Apply MinMax scaling
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(clustering_data)
    
    # Find optimal k
    print("\n4. Mencari jumlah cluster optimal...")
    silhouette_scores = []
    k_values = range(2, min(11, len(scaled_data) + 1))
    
    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(scaled_data)
        silhouette_avg = silhouette_score(scaled_data, cluster_labels)
        silhouette_scores.append(silhouette_avg)
        print(f"   - K={k}: Silhouette Score = {silhouette_avg:.3f}")
    
    optimal_k = k_values[np.argmax(silhouette_scores)]
    print(f"   - Optimal K = {optimal_k}")
    
    # Perform clustering with optimal k
    print(f"\n5. Melakukan clustering dengan K={optimal_k}...")
    kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(scaled_data)
    
    # Add cluster labels
    city_metrics['Cluster'] = cluster_labels
    
    # Show cluster statistics
    print("\n6. Statistik cluster:")
    cluster_stats = city_metrics.groupby('Cluster').agg({
        'Total_Penjualan': ['mean', 'sum'],
        'Jumlah_Transaksi': ['mean', 'sum'],
        'Rata_Rata_Transaksi': 'mean'
    }).round(2)
    
    for cluster in range(optimal_k):
        cluster_data = city_metrics[city_metrics['Cluster'] == cluster]
        print(f"\n   Cluster {cluster} ({len(cluster_data)} kota):")
        print(f"   - Rata-rata Total Penjualan: Rp {cluster_data['Total_Penjualan'].mean():,.0f}")
        print(f"   - Total Penjualan: Rp {cluster_data['Total_Penjualan'].sum():,.0f}")
        print(f"   - Rata-rata Jumlah Transaksi: {cluster_data['Jumlah_Transaksi'].mean():.0f}")
        print(f"   - Kota: {', '.join(cluster_data['Kota/Kabupaten'].head(3).tolist())}")
        if len(cluster_data) > 3:
            print(f"     ... dan {len(cluster_data) - 3} kota lainnya")
    
    # Show top cities by total sales
    print("\n7. Top 10 kota berdasarkan total penjualan:")
    top_cities = city_metrics.nlargest(10, 'Total_Penjualan')[['Kota/Kabupaten', 'Provinsi', 'Total_Penjualan', 'Cluster']]
    for idx, row in top_cities.iterrows():
        print(f"   {row['Kota/Kabupaten']} ({row['Provinsi']}): Rp {row['Total_Penjualan']:,.0f} [Cluster {row['Cluster']}]")
    
    print("\n=== DEMO SELESAI ===")
    print("\nUntuk menjalankan aplikasi web lengkap, gunakan:")
    print("streamlit run app.py")

if __name__ == "__main__":
    demo_clustering()
