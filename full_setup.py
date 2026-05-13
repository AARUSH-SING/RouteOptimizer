#!/usr/bin/env python
"""Complete database setup and fuel data import"""
import os
import sys
from pathlib import Path

project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

from dotenv import load_dotenv
load_dotenv(project_dir / '.env')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'route_fuel_optimizer.settings')

import django
django.setup()

print("=" * 70)
print("COMPLETE DATABASE AND DATA SETUP")
print("=" * 70)

from django.db import connection
from django.conf import settings
import pandas as pd

# Step 1: Create tables
print("\n[1/3] Creating database tables...")
sql_create_table = """
CREATE TABLE IF NOT EXISTS fuel_fuelstation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    truckstop_name VARCHAR(256) NOT NULL,
    address VARCHAR(512) NOT NULL,
    city VARCHAR(128) NOT NULL,
    state VARCHAR(16) NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    retail_price DECIMAL(6,3) NOT NULL
);
"""

sql_create_indexes = [
    "CREATE INDEX IF NOT EXISTS fuel_fuelstation_latitude_idx ON fuel_fuelstation (latitude);",
    "CREATE INDEX IF NOT EXISTS fuel_fuelstation_longitude_idx ON fuel_fuelstation (longitude);",
    "CREATE INDEX IF NOT EXISTS fuel_fuelstation_retail_price_idx ON fuel_fuelstation (retail_price);",
]

try:
    with connection.cursor() as cursor:
        cursor.execute(sql_create_table)
        for sql in sql_create_indexes:
            cursor.execute(sql)
    print("   ✅ Tables and indexes created")
except Exception as e:
    print(f"   ⚠️  {e}")

# Step 2: Create migration tracking table
print("\n[2/3] Setting up migration tracking...")
sql_create_migrations = """
CREATE TABLE IF NOT EXISTS django_migrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    applied DATETIME NOT NULL
);
"""

sql_create_contenttypes = """
CREATE TABLE IF NOT EXISTS django_content_type (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app_label VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    UNIQUE(app_label, model)
);
"""

try:
    with connection.cursor() as cursor:
        cursor.execute(sql_create_migrations)
        cursor.execute(sql_create_contenttypes)
        # Mark migrations as applied
        cursor.execute("INSERT OR IGNORE INTO django_migrations (app, name, applied) VALUES ('fuel', '0001_initial', datetime('now'));")
    print("   ✅ Migration tracking configured")
except Exception as e:
    print(f"   ⚠️  {e}")

# Step 3: Import fuel data
print("\n[3/3] Importing fuel station data...")
csv_file = project_dir / "fuel-prices-for-be-assessment.csv"

if csv_file.exists():
    try:
        df = pd.read_csv(csv_file)
        print(f"   📄 CSV loaded: {len(df)} records")
        print(f"   Columns: {list(df.columns)}")
        
        # Clean up column names (strip whitespace)
        df.columns = df.columns.str.strip()
        
        # Map CSV columns to table columns
        column_mapping = {
            'Name': 'truckstop_name',
            'Address': 'address',
            'City': 'city',
            'State': 'state',
            'Latitude': 'latitude',
            'Longitude': 'longitude',
            'Price': 'retail_price'
        }
        
        # Find which columns exist
        available_cols = {k: v for k, v in column_mapping.items() if k in df.columns}
        print(f"   Mapping: {available_cols}")
        
        # Rename columns
        df = df.rename(columns={k: v for k, v in available_cols.items()})
        
        # Select and validate required columns
        required_cols = ['truckstop_name', 'address', 'city', 'state', 'latitude', 'longitude', 'retail_price']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"   ❌ Missing columns: {missing_cols}")
        else:
            # Clean data
            df = df[required_cols]
            df = df.dropna(subset=['latitude', 'longitude', 'retail_price'])
            df = df.fillna({'address': '', 'truckstop_name': 'Unknown'})
            
            # Insert into database
            from fuel.models import FuelStation
            
            # Clear existing data
            FuelStation.objects.all().delete()
            
            # Bulk insert
            batch_size = 1000
            records = []
            for idx, row in df.iterrows():
                records.append(FuelStation(
                    truckstop_name=str(row['truckstop_name'])[:256],
                    address=str(row['address'])[:512],
                    city=str(row['city'])[:128],
                    state=str(row['state'])[:16],
                    latitude=float(row['latitude']),
                    longitude=float(row['longitude']),
                    retail_price=float(row['retail_price'])
                ))
                
                if len(records) >= batch_size:
                    FuelStation.objects.bulk_create(records, batch_size=batch_size)
                    print(f"      Inserted {len(records)} records...")
                    records = []
            
            if records:
                FuelStation.objects.bulk_create(records, batch_size=batch_size)
                print(f"      Inserted {len(records)} records...")
            
            total = FuelStation.objects.count()
            print(f"   ✅ {total} fuel stations imported")
            
    except Exception as e:
        print(f"   ❌ Error importing data: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"   ⚠️  CSV file not found: {csv_file}")

# Verify
print("\n" + "=" * 70)
print("VERIFICATION:")
with connection.cursor() as cursor:
    cursor.execute("SELECT COUNT(*) FROM fuel_fuelstation;")
    count = cursor.fetchone()[0]
    print(f"   Fuel stations in database: {count}")

print("=" * 70)
print("Setup complete! ✅")