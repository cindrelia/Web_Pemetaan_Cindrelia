#!/bin/bash

echo "Starting Clustering Data Penjualan Application..."
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""
echo "Starting Streamlit app..."
streamlit run app.py
