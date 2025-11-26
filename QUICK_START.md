# ⚡ Quick Start Guide

## 🚀 Jalankan Aplikasi dalam 3 Langkah

### Langkah 1: Install Dependencies
```bash
pip install streamlit pandas numpy plotly scikit-learn folium streamlit-folium
```

### Langkah 2: Jalankan Aplikasi
```bash
python start_app.py
```

### Langkah 3: Buka Browser
Aplikasi akan terbuka otomatis di: `http://localhost:8501`

---

## 🎯 Fitur Cepat

### Sidebar Controls
- **Fitur Clustering**: Pilih fitur untuk analisis
- **Jumlah Cluster**: Otomatis atau manual
- **Informasi Data**: Statistik real-time

### Peta GIS
- **Marker Berwarna**: Setiap cluster warna berbeda
- **Popup Info**: Klik marker untuk detail kota
- **Zoom/Pan**: Navigasi peta interaktif

### Visualisasi
- **Silhouette Score**: Kualitas clustering
- **Distribusi Cluster**: Grafik batang
- **Analisis Fitur**: Perbandingan antar cluster

---

## 📊 Data Sample

Aplikasi menggunakan data:
- **80 transaksi** dari 23 kota
- **8 provinsi** di Indonesia
- **Produk fashion** wanita

---

## 🔧 Troubleshooting

### Error: "Package tidak ditemukan"
```bash
pip install -r requirements.txt
```

### Error: "File data tidak ditemukan"
Pastikan file ada di folder yang sama:
- `contoh-data-penjualan.csv`
- `daftar-kota.csv`

### Aplikasi Lambat
- Kurangi jumlah fitur
- Gunakan cluster lebih sedikit

---

## 📞 Support

- **Test Aplikasi**: `python test_app.py`
- **Demo Script**: `python demo.py`
- **Dokumentasi Lengkap**: `PANDUAN_PENGGUNAAN.md`

---

## 🎉 Selamat Mencoba!

Aplikasi siap untuk analisis clustering data penjualan per kota/kabupaten dengan visualisasi peta GIS interaktif!
