import subprocess
import logging
import os
from prefect import flow, task

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Path untuk lokasi folder pert5
DBT_PROJECT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "Pertemuan5",
    "nusacodes_august"
)

def get_dbt_env(): # Read env
    env_vars = os.environ.copy()
    env_file = os.path.join(DBT_PROJECT_DIR, ".env")
    if os.path.exists(env_file):
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                # Abaikan baris kosong atau komentar
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, val = line.split("=", 1)
                        env_vars[key.strip()] = val.strip()
    return env_vars

@task(name="Run DBT - Silver Layer")
def run_dbt_silver():
    logging.info("Menjalankan model DBT untuk layer Silver...")
    result = subprocess.run(
        ["dbt", "run", "--select", "models/silver"], 
        capture_output=True, 
        text=True,
        shell=True,
        cwd=DBT_PROJECT_DIR,
        env=get_dbt_env()
    )
    
    if result.returncode == 0:
        logging.info("Berhasil menjalankan model Silver")
        logging.info(result.stdout)
    else:
        logging.error("Gagal menjalankan model Silver")
        logging.error(result.stdout)
        logging.error(result.stderr)
        raise Exception("DBT Run Silver Failed")

@task(name="Run DBT - Gold Layer")
def run_dbt_gold():
    logging.info("Menjalankan model DBT untuk layer Gold...")
    result = subprocess.run(
        ["dbt", "run", "--select", "models/gold"], 
        capture_output=True, 
        text=True,
        shell=True,
        cwd=DBT_PROJECT_DIR,
        env=get_dbt_env()
    )
    
    if result.returncode == 0:
        logging.info("Berhasil menjalankan model Gold")
        logging.info(result.stdout)
    else:
        logging.error("Gagal menjalankan model Gold")
        logging.error(result.stdout)
        logging.error(result.stderr)
        raise Exception("DBT Run Gold Failed")

@flow(name="DBT ClickHouse Processing Flow")
def dbt_processing_flow():
    run_dbt_silver()
    run_dbt_gold()

if __name__ == "__main__":
    dbt_processing_flow.serve(
        name="dbt-run-deployment",
        tags=["dbt"]
    )

