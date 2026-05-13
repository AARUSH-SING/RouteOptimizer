import sqlite3
import os

# Connect to the database
db_path = 'db.sqlite3'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get all table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print("Tables in database:")
    for table in tables:
        print(f"  {table[0]}")

    # Check if fuel_fuelstation exists
    if ('fuel_fuelstation',) in tables:
        print("\n✅ fuel_fuelstation table exists!")
    else:
        print("\n❌ fuel_fuelstation table does NOT exist")

    conn.close()
else:
    print("Database file does not exist")