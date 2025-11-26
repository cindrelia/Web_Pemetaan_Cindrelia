#!/usr/bin/env python3
"""
Script untuk membuat template Excel untuk data penjualan
"""

import pandas as pd
import numpy as np
from datetime import datetime

def create_excel_template():
    """Create Excel template with sample data and formatting"""
    
    # Sample data
    sample_data = {
        'No. Pesanan': [
            '241001C4CE2SJ9',
            '241001D6K2GJKD', 
            '241001E31GBCVF',
            '241004N40NNMGG',
            '241006TBWF2RDE'
        ],
        'Nama Produk': [
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Emily Top | Cutest Top | Atasan Wanita Pita',
            '[ cindrelia.id ] Tavi Skirt | Rok Mini Korea'
        ],
        'Kota/Kabupaten': [
            'KOTA BANDUNG',
            'KOTA BANDUNG',
            'KOTA JAKARTA SELATAN',
            'KOTA BOGOR',
            'KOTA BANDUNG'
        ],
        'Provinsi': [
            'JAWA BARAT',
            'JAWA BARAT',
            'DKI JAKARTA',
            'JAWA BARAT',
            'JAWA BARAT'
        ],
        'Harga produk': [
            245000,
            245000,
            245000,
            130000,
            135000
        ],
        'Jumlah': [
            1,
            1,
            1,
            1,
            2
        ],
        'Total Harga Produk': [
            245000,
            245000,
            245000,
            130000,
            270000
        ]
    }
    
    # Create DataFrame
    df = pd.DataFrame(sample_data)
    
    # Create Excel file with multiple sheets
    with pd.ExcelWriter('template_data_penjualan.xlsx', engine='openpyxl') as writer:
        # Main data sheet
        df.to_excel(writer, sheet_name='Data Penjualan', index=False)
        
        # Instructions sheet
        instructions_data = {
            'Kolom': [
                'No. Pesanan',
                'Nama Produk', 
                'Kota/Kabupaten',
                'Provinsi',
                'Harga produk',
                'Jumlah',
                'Total Harga Produk'
            ],
            'Deskripsi': [
                'Nomor pesanan (opsional)',
                'Nama produk yang dijual (opsional)',
                'Nama kota atau kabupaten (WAJIB)',
                'Nama provinsi (WAJIB)',
                'Harga per unit produk (opsional)',
                'Kuantitas produk (WAJIB)',
                'Total harga produk (WAJIB)'
            ],
            'Tipe Data': [
                'Text',
                'Text',
                'Text',
                'Text', 
                'Number',
                'Number',
                'Number'
            ],
            'Contoh': [
                '241001C4CE2SJ9',
                'Alicie Dress',
                'KOTA BANDUNG',
                'JAWA BARAT',
                '245000',
                '1',
                '245000'
            ]
        }
        
        instructions_df = pd.DataFrame(instructions_data)
        instructions_df.to_excel(writer, sheet_name='Panduan', index=False)
        
        # Get workbook and worksheet objects
        workbook = writer.book
        worksheet = writer.sheets['Data Penjualan']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    print("✅ Template Excel berhasil dibuat: template_data_penjualan.xlsx")
    print("📋 File berisi:")
    print("   - Sheet 'Data Penjualan': Data contoh")
    print("   - Sheet 'Panduan': Instruksi pengisian data")

def create_csv_template():
    """Create CSV template"""
    
    # Sample data
    sample_data = {
        'No. Pesanan': [
            '241001C4CE2SJ9',
            '241001D6K2GJKD', 
            '241001E31GBCVF',
            '241004N40NNMGG',
            '241006TBWF2RDE'
        ],
        'Nama Produk': [
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Alicie Dress | Coquette Mini Dress | Summer Dress',
            '[ cindrelia.id ] Emily Top | Cutest Top | Atasan Wanita Pita',
            '[ cindrelia.id ] Tavi Skirt | Rok Mini Korea'
        ],
        'Kota/Kabupaten': [
            'KOTA BANDUNG',
            'KOTA BANDUNG',
            'KOTA JAKARTA SELATAN',
            'KOTA BOGOR',
            'KOTA BANDUNG'
        ],
        'Provinsi': [
            'JAWA BARAT',
            'JAWA BARAT',
            'DKI JAKARTA',
            'JAWA BARAT',
            'JAWA BARAT'
        ],
        'Harga produk': [
            245000,
            245000,
            245000,
            130000,
            135000
        ],
        'Jumlah': [
            1,
            1,
            1,
            1,
            2
        ],
        'Total Harga Produk': [
            245000,
            245000,
            245000,
            130000,
            270000
        ]
    }
    
    # Create DataFrame and save to CSV
    df = pd.DataFrame(sample_data)
    df.to_csv('template_data_penjualan.csv', index=False)
    
    print("✅ Template CSV berhasil dibuat: template_data_penjualan.csv")

if __name__ == "__main__":
    print("🔧 Membuat template data penjualan...")
    print("=" * 50)
    
    create_csv_template()
    create_excel_template()
    
    print("=" * 50)
    print("🎉 Semua template berhasil dibuat!")
    print("\n📝 Cara menggunakan:")
    print("1. Download template dari aplikasi web")
    print("2. Isi data sesuai format yang ada")
    print("3. Upload kembali ke aplikasi untuk clustering")
