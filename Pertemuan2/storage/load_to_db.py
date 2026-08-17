import os
import pandas as pd
import clickhouse_connect
from dotenv import load_dotenv

print("Membaca konfigurasi dan data...")
current_dir = os.path.dirname(os.path.abspath(__file__))

load_dotenv()

file_path = os.path.join(current_dir, '..', 'Data', 'data_bersih.csv')


df_bersih = pd.read_csv(file_path)
df_bersih['InvoiceDate'] = pd.to_datetime(df_bersih['InvoiceDate'])


print("Menghubungkan ke Clickhouse...")
client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST"),
    username=os.getenv("CLICKHOUSE_USER"),     
    password=os.getenv("CLICKHOUSE_PASS"),   
    port=int(os.getenv("CLICKHOUSE_PORT"))
)

# Buat tabel
query_buat_tabel = """
CREATE TABLE IF NOT EXISTS nusacode_db.ecommerce_cleaned (
    InvoiceNo String,
    Quantity Int64,
    InvoiceDate DateTime,
    UnitPrice Float64,
    CustomerID String,
    Country String,
    TotalAmount Float64,
    Hour Int32,
    Month Int32,
    Year Int32,
    TotalAmount_Naik5Persen Float64,
    Selisih_Harga Float64
) ENGINE = MergeTree()
ORDER BY InvoiceNo
"""
client.command(query_buat_tabel)

data_list = df_bersih.values.tolist()

nama_kolom = [
    'InvoiceNo', 'Quantity', 'InvoiceDate', 'UnitPrice', 'CustomerID', 
    'Country', 'TotalAmount', 'Hour', 'Month', 'Year', 
    'TotalAmount_Naik5Persen', 'Selisih_Harga'
]

client.insert('nusacode_db.ecommerce_cleaned', data_list, column_names=nama_kolom)

print("Data dimasukkan ke clickhouse")
