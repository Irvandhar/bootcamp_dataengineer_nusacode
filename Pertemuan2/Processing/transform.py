import sys
import os
import pandas as pd
import psycopg2
import clickhouse_connect 


current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)
import utils.config

file_path = r'./Data/data.csv'

df = pd.read_csv(file_path, encoding='ISO-8859-1')
print(df.info())
print(df.head())


print("\nJumlah Data Kosong per Kolom:")
print(df.isnull().sum())


print("\n Informasi kolom awal :")
print(df.head())

# membuang kolom yang tidak diperlukan
df = df.drop(columns=['StockCode','Description'])

## Standarisasi Teks: Mengganti 'United Kingdom' menjadi 'UK'
df['Country'] = df['Country'].replace('United Kingdom', 'UK')

## Agregasi Total Harga (Quantity * UnitPrice)
df['TotalAmount'] = df['Quantity'] * df['UnitPrice']

## Date - Transformation    
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df['Hour'] = df['InvoiceDate'].dt.hour
df['Month'] = df['InvoiceDate'].dt.month
df['Year'] = df['InvoiceDate'].dt.year

## handling missing values
df['CustomerID'] = df['CustomerID'].fillna(0).astype(int).astype(str)
df['CustomerID'] = df['CustomerID'].replace('0', 'Unknown')

## Kenaikan Harga (Pajak/Biaya Tambahan) sebesar 5%
df['TotalAmount_Naik5Persen'] = df['TotalAmount'] * 1.05
df['Selisih_Harga'] = df['TotalAmount_Naik5Persen'] - df['TotalAmount']

print("\n Informasi kolom after :")
print(df.head(10))

# hasil transformasi ke file baru
# Kita naik 1 folder dari Pertemuan2/Processing ke Pertemuan2, lalu naik lagi ke root, baru masuk ke storage
output_path = os.path.join(parent_dir, '..', 'Data', 'data_bersih.csv')
# Pastikan folder storage ada
os.makedirs(os.path.dirname(output_path), exist_ok=True)

df.to_csv(output_path, index=False)
print(f"\Data bersih berhasil disimpan di: {output_path}")


