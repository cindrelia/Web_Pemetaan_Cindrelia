# 📊 Clustering Data Penjualan Per Kota/Kabupaten

Aplikasi web untuk melakukan clustering data penjualan per kota dan kabupaten menggunakan metode K-Means dengan scaling MinMax, dan menampilkan hasilnya dalam peta GIS interaktif.

## 🚀 Fitur

- **Clustering K-Means**: Menggunakan algoritma K-Means dengan scaling MinMax
- **Peta GIS Interaktif**: Visualisasi hasil clustering pada peta Indonesia
- **Analisis Optimal K**: Penentuan jumlah cluster optimal menggunakan Silhouette Score
- **Visualisasi Data**: Grafik dan chart untuk analisis cluster
- **Interface Interaktif**: Kontrol panel untuk kustomisasi clustering

## 📋 Prerequisites

Pastikan Anda memiliki Python 3.8+ terinstall di sistem Anda.

## 🛠️ Instalasi

1. Clone atau download repository ini
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 🎯 Cara Menjalankan

1. Pastikan file data kota berada di folder yang sama:
   - `daftar-kota.csv` (untuk koordinat kota)

2. Jalankan aplikasi Streamlit:
```bash
streamlit run app.py
```

3. Buka browser dan akses `http://localhost:8501`

4. Upload file data penjualan Anda (CSV atau Excel) untuk memulai clustering

## 📊 Struktur Data

### Data Penjualan (`contoh-data-penjualan.csv`)
- `No. Pesanan`: Nomor pesanan
- `Nama Produk`: Nama produk yang dijual
- `Kota/Kabupaten`: Kota atau kabupaten pembeli
- `Provinsi`: Provinsi pembeli
- `Harga produk`: Harga per unit produk
- `Jumlah`: Kuantitas produk
- `Total Harga Produk`: Total harga produk

### Data Kota (`daftar-kota.csv`)
- `nid`: ID kota
- `name`: Nama kota/kabupaten
- `latitude`: Koordinat latitude
- `longitude`: Koordinat longitude
- `type`: Tipe wilayah (2 = kota/kabupaten)

## 🎛️ Penggunaan

### 1. Upload Data
- **Upload File**: Upload file data penjualan (CSV atau Excel)
- **Validasi Data**: Sistem akan memvalidasi format dan struktur data
- **Preview Data**: Lihat preview data yang diupload

### 2. Pengaturan Clustering
- **Fitur Clustering**: Pilih fitur yang akan digunakan untuk clustering
- **Jumlah Cluster**: Pilih metode penentuan jumlah cluster (otomatis atau manual)

### 3. Visualisasi
- **Peta GIS**: Lihat hasil clustering pada peta Indonesia
- **Statistik Cluster**: Analisis statistik setiap cluster
- **Grafik**: Visualisasi distribusi dan karakteristik cluster

### 4. Analisis & Export
- **Silhouette Score**: Metrik untuk menentukan jumlah cluster optimal
- **Feature Comparison**: Perbandingan fitur antar cluster
- **Data Detail**: Tabel detail data dengan hasil clustering
- **Export Hasil**: Download hasil clustering dalam format CSV atau Excel
- **Informasi Tambahan**: Info file, cluster, dan top kota di bawah data detail

### 5. Menu Navigasi (Sidebar)
- **Analisis**: Navigasi ke peta, statistik, visualisasi, dan analisis fitur
- **Data**: Akses data detail, export hasil, dan info file
- **Pengaturan**: Kontrol fitur clustering, jumlah cluster, dan status peta
- **Bantuan**: Panduan penggunaan, troubleshooting, dan quick info

## 🔧 Teknologi yang Digunakan

- **Streamlit**: Framework web untuk aplikasi data science
- **Scikit-learn**: Library machine learning untuk K-Means clustering
- **Folium**: Library untuk membuat peta interaktif
- **Plotly**: Library untuk visualisasi data interaktif
- **Pandas**: Library untuk manipulasi data
- **NumPy**: Library untuk komputasi numerik
- **OpenPyXL**: Library untuk membaca file Excel
- **XLRD**: Library untuk membaca file Excel lama

## 📈 Metode Clustering

### K-Means Algorithm
- Menggunakan algoritma K-Means untuk clustering
- Scaling MinMax untuk normalisasi data
- Silhouette Score untuk optimasi jumlah cluster

### Preprocessing Data
- Konversi data harga ke format numerik
- Agregasi data per kota/kabupaten
- Normalisasi fitur menggunakan MinMaxScaler

## 🗺️ Peta GIS

- Peta interaktif menggunakan Folium
- Marker berwarna untuk setiap cluster
- Popup informasi detail setiap kota
- Zoom dan pan untuk navigasi

## 📊 Metrik yang Dihitung

- **Total Penjualan**: Total nilai penjualan per kota
- **Jumlah Transaksi**: Banyaknya transaksi per kota
- **Rata-rata Transaksi**: Rata-rata nilai per transaksi
- **Total Quantity**: Total kuantitas produk terjual
- **Rata-rata Harga**: Rata-rata harga produk

## 🤝 Kontribusi

Silakan berkontribusi dengan membuat pull request atau melaporkan issue.

## 📄 Lisensi

Proyek ini menggunakan lisensi MIT.
