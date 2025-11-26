#!/usr/bin/env python3
"""
Script untuk menjalankan aplikasi Data Mining Analysis
Aplikasi multi-page dengan Clustering dan Apriori
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import streamlit
        import pandas
        import numpy
        import plotly
        import sklearn
        import folium
        import mlxtend
        print("✅ Semua dependencies terinstall")
        return True
    except ImportError as e:
        print(f"❌ Dependency tidak ditemukan: {e}")
        print("📦 Install dependencies dengan: pip install -r requirements.txt")
        return False

def main():
    print("🚀 Data Mining Analysis - Multi-Page App")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check if required files exist
    required_files = ['daftar-kota.csv', 'contoh-data-penjualan.csv', 'contoh-data-apriori.csv']
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"⚠️ File yang diperlukan tidak ditemukan: {', '.join(missing_files)}")
        print("📁 Pastikan semua file data ada di folder yang sama")
        return
    
    print("✅ Semua file data tersedia")
    print("\n📋 Menu yang tersedia:")
    print("1. 🏠 Beranda - Halaman utama dengan navigasi")
    print("2. 🗺️ Clustering Data Penjualan - Analisis clustering")
    print("3. 🛒 Analisis Apriori - Association rules")
    
    print("\n🌐 Aplikasi akan dibuka di browser...")
    print("📍 URL: http://localhost:8501")
    print("⏹️ Tekan Ctrl+C untuk menghentikan aplikasi")
    
    try:
        # Run Streamlit app
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main_app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Aplikasi dihentikan")
    except Exception as e:
        print(f"❌ Error menjalankan aplikasi: {e}")

if __name__ == "__main__":
    main()
