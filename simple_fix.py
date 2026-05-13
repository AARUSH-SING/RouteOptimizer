#!/usr/bin/env python
"""Simple, direct fix for the database issue"""
import sqlite3
from pathlib import Path

db_path = Path('db.sqlite3')

# Connect and create the table
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

print("Creating fuel_fuelstation table...")

# Drop if exists to start fresh
cursor.execute("DROP TABLE IF EXISTS fuel_fuelstation;")

# Create table
cursor.execute("""
CREATE TABLE fuel_fuelstation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    truckstop_name VARCHAR(256) NOT NULL,
    address VARCHAR(512) NOT NULL DEFAULT '',
    city VARCHAR(128) NOT NULL,
    state VARCHAR(16) NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    retail_price REAL NOT NULL
);
""")

# Create indexes
cursor.execute("CREATE INDEX fuel_fuelstation_latitude_idx ON fuel_fuelstation (latitude);")
cursor.execute("CREATE INDEX fuel_fuelstation_longitude_idx ON fuel_fuelstation (longitude);")
cursor.execute("CREATE INDEX fuel_fuelstation_retail_price_idx ON fuel_fuelstation (retail_price);")

# Commit
conn.commit()

print("✅ Table created")

# Try to import CSV data
try:
    import pandas as pd
    csv_file = Path('fuel-prices-for-be-assessment.csv')
    if csv_file.exists():
        print(f"Importing from {csv_file}...")
        df = pd.read_csv(csv_file)
        df.columns = df.columns.str.strip()
        
        # Map columns
        df_mapped = df[[
            'Name', 'Address', 'City', 'State', 'Latitude', 'Longitude', 'Price'
        ]].copy()
        
        df_mapped.columns = [
            'truckstop_name', 'address', 'city', 'state', 'latitude', 'longitude', 'retail_price'
        ]
        
        # Fill missing address
        df_mapped['address'] = df_mapped['address'].fillna('')
        
        # Insert
        for _, row in df_mapped.iterrows():
            cursor.execute("""
            INSERT INTO fuel_fuelstation 
            (truckstop_name, address, city, state, latitude, longitude, retail_price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, tuple(row))
        
        conn.commit()
        count = cursor.execute("SELECT COUNT(*) FROM fuel_fuelstation;").fetchone()[0]
        print(f"✅ Imported {count} fuel stations")
    else:
        print(f"⚠️  CSV not found, skipping import")
except Exception as e:
    print(f"⚠️  Import failed: {e}")

# Verify
cursor.execute("SELECT COUNT(*) FROM fuel_fuelstation;")
count = cursor.fetchone()[0]
print(f"\nFinal count: {count} records in fuel_fuelstation")

conn.close()
print("\n✅ Database ready!")