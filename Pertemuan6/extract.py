import os
import pandas as pd
from sqlalchemy import create_engine, text
import logging
import kaggle
from prefect import task, flow

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Path ke file .env
ENV_FILE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "Pertemuan5",
    "nusacodes_august",
    ".env"
)

# Membaca isi .env
env_vars = {}
if os.path.exists(ENV_FILE_PATH):
    with open(ENV_FILE_PATH, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key.strip()] = val.strip()

DB_USER = env_vars.get("DBT_USER", "clickhouse")
DB_PASS = env_vars.get("DBT_PASSWORD", "admin123")
DB_HOST = env_vars.get("DBT_HOST", "localhost")
DB_PORT = env_vars.get("DBT_PORT", "8123")
DB_NAME = env_vars.get("DBT_SCHEMA", "nusacode_db")

DB_URL = f"clickhouse://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

dataset_name = 'olistbr/brazilian-ecommerce'
folder_tujuan = 'archive'

@task(name="Ekstrak File Dataset dari Kaggle")
def ekstrak_file():
    file_path = f'{folder_tujuan}/olist_orders_dataset.csv'
    
    if os.path.exists(file_path):
        logging.info("Dataset sudah ada. Melewati proses download.")
    else:
        if not os.path.exists(folder_tujuan):
            os.makedirs(folder_tujuan)
            logging.info("Folder archive created")
            
        logging.info("Sedang mendownload dataset dari Kaggle...")
        kaggle.api.dataset_download_files(dataset_name, path=folder_tujuan, unzip=True)
        logging.info("Download dan Ekstrak selesai")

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

def drop_table_if_exist(engine, table_name: str): 
    with engine.connect() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name};"))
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
        logging.info(f"Tabel {table_name} berhasil dibuat di ClickHouse")

@task(name="Ingest CSV ke ClickHouse")
def ingest_csv_to_clickhouse():
    logging.info("Starting CSV ingestion to ClickHouse...")
    
    try:
        engine = create_engine(DB_URL)
        logging.info("Database connection established successfully")
    except Exception as e:
        logging.error(f"Failed to connect to the database: {e}")
        return

    for label, csv_file, table_name, table_type in DATASET_MAP:
        csv_path = os.path.join(ARCHIVE_DIR, csv_file)
        logging.info(f"Processing {csv_file} for table {table_name} ({table_type})")
        try:
            df = pd.read_csv(csv_path)
            drop_table_if_exist(engine, table_name)
            create_clickhouse_table(engine, table_name, df)
            
            df.to_sql(
                name=label, 
                con=engine,
                if_exists='append',
                index=False,
                chunksize=1000
            )
            logging.info(f"Successfully ingested {csv_file}")
        except Exception as e:
            logging.error(f"Failed to ingest {csv_file}: {e}")

@flow(name="Data Extraction and Ingestion Flow")
def extract_data_flow():
    ekstrak_file()
    ingest_csv_to_clickhouse()

if __name__ == "__main__":
    extract_data_flow.serve(
        name="extract-deployment",
        tags=["extract csv to clickhouse"]
    )
