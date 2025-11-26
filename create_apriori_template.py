#!/usr/bin/env python3
"""
Script untuk membuat template data Apriori
"""

import pandas as pd
import numpy as np
import io

def create_apriori_template():
    """Create template for Apriori data"""
    
    # Sample data structure
    products = [
        'ROSIE TOP', 'CETA DRESS', 'VELYN DRESS', 'CALLIE DRESS', 'KRISHA DRESS',
        'OLIVER DRESS', 'QUEL DRESS', 'ALICIE DRESS', 'BIEL TOP', 'HALTER TOP',
        'CHEL DRESS', 'LACES TOP', 'EMILY TOP', 'THEOL TOP', 'TAVI SKIRT',
        'STACIE DRESS', 'CHERRY SET DRESS', 'JEANSY TOP', 'RACHEL DRESS', 'SWAN DRESS'
    ]
    
    # Create sample transactions
    num_transactions = 50
    transactions = []
    
    for i in range(1, num_transactions + 1):
        # Random number of products per transaction (1-5 products)
        num_products = np.random.randint(1, 6)
        # Random selection of products
        selected_products = np.random.choice(products, num_products, replace=False)
        
        # Create transaction row
        transaction = {'Transaksi': i}
        for product in products:
            transaction[product] = 1 if product in selected_products else 0
        
        transactions.append(transaction)
    
    # Create DataFrame
    df = pd.DataFrame(transactions)
    
    return df

def create_csv_template():
    """Create CSV template"""
    df = create_apriori_template()
    
    # Save to CSV
    df.to_csv('template_data_apriori.csv', index=False)
    print("✅ Template CSV berhasil dibuat: template_data_apriori.csv")
    
    return df

def create_excel_template():
    """Create Excel template with multiple sheets"""
    df = create_apriori_template()
    
    # Create Excel file with multiple sheets
    with pd.ExcelWriter('template_data_apriori.xlsx', engine='openpyxl') as writer:
        # Sheet 1: Sample Data
        df.to_excel(writer, sheet_name='Data Transaksi', index=False)
        
        # Sheet 2: Panduan
        panduan_data = {
            'Kolom': ['Transaksi', 'Produk 1', 'Produk 2', '...', 'Produk N'],
            'Deskripsi': [
                'ID transaksi (wajib)',
                'Nama produk 1 (wajib)',
                'Nama produk 2 (wajib)',
                '...',
                'Nama produk N (wajib)'
            ],
            'Tipe Data': ['Text/Number', 'Number', 'Number', '...', 'Number'],
            'Nilai': ['1, 2, 3, ...', '1 = dibeli, 0 = tidak dibeli', '1 = dibeli, 0 = tidak dibeli', '...', '1 = dibeli, 0 = tidak dibeli'],
            'Contoh': ['1', '1', '0', '...', '1']
        }
        
        panduan_df = pd.DataFrame(panduan_data)
        panduan_df.to_excel(writer, sheet_name='Panduan', index=False)
        
        # Sheet 3: Contoh Struktur
        contoh_data = {
            'Transaksi': [1, 2, 3, 4, 5],
            'ROSIE TOP': [1, 0, 1, 0, 1],
            'CETA DRESS': [0, 1, 1, 0, 0],
            'VELYN DRESS': [1, 1, 0, 1, 1],
            'CALLIE DRESS': [0, 0, 1, 1, 0],
            'KRISHA DRESS': [1, 1, 1, 0, 1]
        }
        
        contoh_df = pd.DataFrame(contoh_data)
        contoh_df.to_excel(writer, sheet_name='Contoh Struktur', index=False)
    
    print("✅ Template Excel berhasil dibuat: template_data_apriori.xlsx")

def main():
    print("🛒 Membuat Template Data Apriori")
    print("=" * 40)
    
    try:
        # Create CSV template
        create_csv_template()
        
        # Create Excel template
        create_excel_template()
        
        print("\n📋 Template berhasil dibuat!")
        print("📁 File yang dibuat:")
        print("  - template_data_apriori.csv")
        print("  - template_data_apriori.xlsx")
        
        print("\n📖 Cara menggunakan:")
        print("1. Download template dari aplikasi")
        print("2. Isi data sesuai format")
        print("3. Upload ke aplikasi Apriori")
        
    except Exception as e:
        print(f"❌ Error membuat template: {e}")

if __name__ == "__main__":
    main()
