import os
import pandas as pd
from sqlalchemy import create_engine, text
import logging
import kaggle


## =======
## LOGGING
## =======

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('write_db.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

### =======
## KONFIGURASI DATABASE
### =======


DB_USER = "clickhouse"
DB_PASS = "admin123"
DB_HOST = "localhost"
DB_PORT = "8123"
DB_NAME = "nusacode_db"


DB_URL = f"clickhouse://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

## ==============
## Ekstrak File Kaggle
## ==============

dataset_name = 'olistbr/brazilian-ecommerce'
folder_tujuan = 'archive'


def ekstrak_file():
    file_path = f'{folder_tujuan}/olist_orders_dataset.csv'
    
    # 1. CEK FILE (Bukan cuma folder). Jika file sudah ada, SKIP download.
    if os.path.exists(file_path):
        logging.info("Dataset sudah ada. Melewati proses download.")
        print("Dataset sudah tersedia di lokal, skip download.")
    else:
        # 2. Jika file belum ada, pastikan folder tersedia lalu DOWNLOAD
        if not os.path.exists(folder_tujuan):
            os.makedirs(folder_tujuan)
            logging.info("Folder archive created")
            
        print("Sedang mendownload dataset dari Kaggle...")
        # Pastikan Anda sudah mengonfigurasi kaggle.json dengan benar
        import kaggle
        kaggle.api.dataset_download_files(dataset_name, path=folder_tujuan, unzip=True)
        print("Download dan Ekstrak selesai")

    # 3. MEMBACA FILE DENGAN AMAN
    if os.path.exists(file_path):
        print(f"Sedang membaca file {file_path}...")
        df = pd.read_csv(file_path, encoding='ISO-8859-1')
        
        print("\nDataset berhasil di-load")
        print(f"Jumlah baris dan kolom: {df.shape}")
        print("\nKolom yang tersedia:", df.columns.tolist())
        print("\n5 baris pertama dari dataset:")
        print(df.head())
        return df 
    else:
        # Menangkap error jika setelah didownload file tetap tidak ada
        print(f"ERROR: File {file_path} tidak ditemukan! Cek kembali nama dataset atau proses unzip.")
        return None



### =======
## Mapping CSV to Table Name
### =======

DATASET_MAP = [
    ("dim_customer", "olist_customers_dataset.csv", "dim_customer", "DIM"),
    ("dim_geolocation", "olist_geolocation_dataset.csv", "dim_geolocation", "DIM"),
    ("dim_product", "olist_products_dataset.csv", "dim_product", "DIM"),
    ("dim_product_category", "product_category_name_translation.csv", "dim_product_category", "DIM"),
    ("dim_seller", "olist_sellers_dataset.csv", "dim_seller", "DIM"),
    ("fact_order", "olist_orders_dataset.csv", "fact_order", "FACT"),
    ("fact_order_item", "olist_order_items_dataset.csv", "fact_order_item", "FACT"),
    ("fact_order_payment", "olist_order_payments_dataset.csv", "fact_order_payment", "FACT"),
    ("fact_order_review", "olist_order_reviews_dataset.csv", "fact_order_review", "FACT")
]

ARCHIVE_DIR = os.path.join(os.path.dirname(__file__), "archive")


# drop table if exist
def drop_table_if_exist(engine, table_name: str): 
    with engine.connect() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name};"))
        logging.info(f"✅ Tabel {table_name} berhasil dihapus jika sudah ada")
        conn.commit()
        logging.info(f"Tabel {table_name} berhasil dihapus jika sudah ada")

def create_clickhouse_table(engine, table_name: str, df: pd.DataFrame):
    type_mapping = {
        'int64': 'Int64',
        'float64': 'Float64',
        'bool': 'UInt8',
        'datetime64[ns]': 'DateTime',
        'object': 'String'
    }
    
    columns = []
    for col_name, dtype in df.dtypes.items():
        ch_type = type_mapping.get(str(dtype), 'String')
        columns.append(f"`{col_name}` {ch_type}")
        
    columns_sql = ", ".join(columns)
    
    create_sql = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        {columns_sql}
    ) ENGINE = MergeTree()
    ORDER BY tuple()
    """
    
    with engine.connect() as conn:
        conn.execute(text(create_sql))
        conn.commit()
        logging.info(f"✅ Tabel {table_name} berhasil dibuat di ClickHouse")


# execute write table
def ingest_csv_to_postgres():
    logging.info("Starting CSV ingestion to PostgreSQL...")
    
    try:
        engine = create_engine(DB_URL)
        logging.info("✅ Database connection established successfully")
    except Exception as e:
        logging.error(f"❌ Failed to connect to the database: {e}")
        return


    for label, csv_file, table_name, table_type in DATASET_MAP:
        csv_path = os.path.join(ARCHIVE_DIR, csv_file)
        logging.info(f"Processing {csv_file} for table {table_name} ({table_type})")
        try:
            # Read CSV file
            df = pd.read_csv(csv_path)
            logging.info(f"✅ Successfully read {csv_file} into DataFrame")

            # Drop table if exists
            drop_table_if_exist(engine, table_name)
            
            # Buat tabel secara eksplisit untuk ClickHouse
            create_clickhouse_table(engine, table_name, df)

            # Write DataFrame to ClickHouse
            df.to_sql(
                name = label, 
                con = engine,
                if_exists = 'append',  # Harus append karena tabel sudah dibuat
                index = False,  # Do not write DataFrame index as a column
                chunksize = 1000  # Write in chunks of 1000 rows
            )

        except Exception as e:
            logging.error(f"❌ Failed to ingest {csv_file} into ClickHouse: {e}")


#main function to run the ingestion
if __name__ == "__main__":
    ekstrak_file()
    ingest_csv_to_postgres()
    logging.info("CSV ingestion to PostgreSQL completed.")
