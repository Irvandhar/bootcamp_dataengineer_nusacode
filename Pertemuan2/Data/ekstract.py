import kaggle
import pandas as pd
import os

dataset_name = 'carrie1/ecommerce-data'
folder_tujuan = 'Data'

print("Sedang mendownload dataset dari Kaggle...")
kaggle.api.dataset_download_files(dataset_name, path=folder_tujuan, unzip=True)
print("Download dan Ekstrak selesai")

file_path = f'{folder_tujuan}/data.csv'

if os.path.exists(file_path):
    print(f"Sedang membaca file {file_path}...")
    
    df = pd.read_csv(file_path, encoding='ISO-8859-1')
    
    print("\nDataset berhasil di-load")
    
    print(f"Jumlah baris dan kolom: {df.shape}")
    
    print("\n5 baris pertama dari dataset:")
    print(df.head())
else:
    print(f"file {file_path} tidak ditemukan")