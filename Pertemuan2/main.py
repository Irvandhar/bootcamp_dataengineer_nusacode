import os

print("\n Extract...")
os.system('python Data/ekstract.py')

print("\n Transform...")
os.system('python Processing/transform.py')

print("\n Load ke Database...")
os.system('python storage/load_to_db.py')

print("\n SEMUA PROSES ETL SELESAI")
