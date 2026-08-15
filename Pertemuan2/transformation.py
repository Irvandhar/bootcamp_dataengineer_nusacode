from pandas.core.groupby import groupby
import pandas as pd
import numpy as np

data = {
    'Nama': ['Andi', 'Budi', 'Cici', 'Dedi', 'Eka', 'Fani'],
    'Gender': ['L', 'L', 'P', 'L', 'P', 'P'],
    'Gaji_Juta': [8, 12, 15, 7, 10, np.nan],
    'Usia': [25, 30, 28, 35, 22, 40],
    'Kota': ['Jakarta', 'Bandung', 'Jakarta', 'Surabaya', 'Bandung', 'Surabaya'],
    'Tanggal_Masuk': [
        '2020-01-15', '2019-06-10', '2021-03-20',
        '2018-11-05', '2022-07-01', '2017-09-12'
    ],
    'Status': ['Tetap', 'Kontrak', 'Tetap', 'Kontrak', 'Tetap', 'Tetap']
}

df = pd.DataFrame(data)
print("DataFrame Awal:")
print(df)
print(df.info())



## element - wise transformation

df['Gender_lengkap'] = df['Gender'].map({'L': 'Laki-laki', 'P': 'Perempuan'})
df['status_baru'] = df['Status'].replace({'Tetap': 'Permanent', 'Kontrak': 'Contract'})
df['Gaji_naik10%'] = df['Gaji_Juta'].apply(lambda x: x * 1.1 if pd.notna(x) else x)

print("\nDataFrame Setelah Element-Wise Transformation : ")
print(df)
print(df.info())


#string transformation
df['Nama_kapital'] = df['Nama'].str.upper()
df['nama_count'] = df['Nama'].str.len()


print("\nDataFrame Setelah String Transformation : ")
print(df)
print(df.info())


## Date - Transformation
df['Tanggal_Masuk'] = pd.to_datetime(df['Tanggal_Masuk'])
df['tahun_masuk'] = df['Tanggal_Masuk'].dt.year
df['bulan_masuk'] = df['Tanggal_Masuk'].dt.month
df['nama_bulan_masuk'] = df['Tanggal_Masuk'].dt.strftime('%B')

print("\nDataFrame Setelah Date Transformation : ")
print(df)
print(df.info())

## handling missing values
print("\nDataFrame Sebelum Missing Value Handling : ")


df['gaji_Filled_mean'] = df['Gaji_Juta'].fillna(df['Gaji_Juta'].mean())
df['gaji_filled_zero'] = df['Gaji_Juta'].fillna(0)

print('\nDataFrame Setelah Missing Value Handling : ')

print(df)
print(df.info())


## groupby transformation
df['Gaji_Rata2_Kota'] = df.groupby('Kota')['Gaji_Juta'].transform('mean')
df['Selisih_Rata2_Kota'] = df['Gaji_Juta'] - df['Gaji_Rata2_Kota']


print('\nDataFrame Setelah Groupby Transformation : ')
print(df)
print(df.info())
