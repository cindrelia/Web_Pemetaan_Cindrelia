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
from utils import match_cities_with_coordinates, calculate_city_metrics, get_feature_descriptions
warnings.filterwarnings('ignore')

# Set page config
st.set_page_config(
    page_title="Pemetaan Pengelompokkan Pembelian Produk Fashion - CINDRELIA.ID",
    page_icon="📊",
    layout="wide"
)

# Title and navigation
st.title("📊 Pemetaan Pengelompokkan Pembelian Produk Fashion - CINDRELIA.ID")
st.markdown("---")

# Navigation
page = st.sidebar.selectbox(
    "Pilih Menu:",
    ["🏠 Beranda", "🗺️ Clustering Data Pembelian", "🛒 Analisis Apriori"]
)

if page == "🏠 Beranda":
    st.header("🏠 Selamat Datang di Pemetaan Pengelompokkan Pembelian Produk Fashion - CINDRELIA.ID")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🗺️ Clustering Data Pembelian")
        st.write("""
        **Fitur:**
        - Clustering K-Means dengan scaling MinMax
        - Peta GIS interaktif untuk visualisasi
        - Analisis optimal K menggunakan Silhouette Score
        - Upload file data pembelian (CSV/Excel)
        - Export hasil clustering
        """)
        
        if st.button("🚀 Mulai K-Means", use_container_width=True):
            st.switch_page("pages/1_K-means.py")
    
    with col2:
        st.subheader("🛒 Analisis Apriori")
        st.write("""
        **Fitur:**
        - Association Rules menggunakan algoritma Apriori
        - Frequent Itemsets analysis
        - Visualisasi Support vs Confidence
        - Upload file data transaksi (CSV/Excel)
        - Export frequent itemsets dan rules
        """)
        
        if st.button("🚀 Mulai Apriori", use_container_width=True):
            st.switch_page("pages/2_Apriori.py")

elif page == "🗺️ Clustering Data Pembelian":
    st.switch_page("pages/clustering.py")

elif page == "🛒 Analisis Apriori":
    st.switch_page("pages/apriori.py")

# Sidebar Navigation and Info
st.sidebar.header("🧭 Menu Navigasi")

st.sidebar.markdown("### 📊 Analisis")
st.sidebar.markdown("- 🗺️ Clustering Data Pembelian")
st.sidebar.markdown("- 🛒 Analisis Apriori")
st.sidebar.markdown("- 📈 Visualisasi")
st.sidebar.markdown("- 📊 Statistik")

st.sidebar.markdown("### 📋 Data")
st.sidebar.markdown("- 📄 Data Detail")
st.sidebar.markdown("- 📤 Export Hasil")
st.sidebar.markdown("- 📁 Info File")

st.sidebar.markdown("### ⚙️ Pengaturan")
st.sidebar.markdown("- 🎯 Fitur Clustering")
st.sidebar.markdown("- 🔢 Parameter Apriori")
st.sidebar.markdown("- 📊 Konfigurasi")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🏠 Navigasi")
st.sidebar.markdown("**Halaman:** Beranda")
