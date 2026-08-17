from clickhouse_connect.driver import clickhouse_connect
import os
import psycopg2
from dotenv import load_dotenv
load_dotenv()


# Koneksi DB POSTGREE
try:    
    conn = psycopg2.connect(
        host     = os.getenv("DB_HOST"),
        port     = os.getenv("DB_PORT"),
        dbname   = os.getenv("DB_NAME"),
        user     = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD")
    )
    print("Koneksi DB Postgree berhasil")
    conn.close()
except Exception as e:
    print(f"Koneksi DB Postgree gagal: {e}")


# Koneksi DB CLICKHOUSE
try:
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST"),
        username=os.getenv("CLICKHOUSE_USER"),     
        password=os.getenv("CLICKHOUSE_PASS"),   
        port=int(os.getenv("CLICKHOUSE_PORT"))     
    )
    hasil = client.command('SELECT version()')
    
    print("Koneksi DB clickhouse Berhasil")
    print(f"Versi ClickHouse yang dipakai: {hasil}")

except Exception as e:
    print("Koneksi DB clickhouse koneksi gagal")
    print(f"Error-nya: {e}")