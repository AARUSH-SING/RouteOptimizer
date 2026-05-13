#!/usr/bin/env python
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

print("=" * 60)
print("DATABASE TABLE CREATION - DIRECT SQL")
print("=" * 60)

from django.db import connection
from django.conf import settings

print(f"\nUsing database: {settings.DATABASES['default']}")

# SQL to create the fuel_fuelstation table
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
        print("\n1. Creating fuel_fuelstation table...")
        cursor.execute(sql_create_table)
        print("   ✅ Table created")
        
        print("\n2. Creating indexes...")
        for sql in sql_create_indexes:
            cursor.execute(sql)
        print("   ✅ Indexes created")
    
    print("\n3. Verifying table...")
    with connection.cursor() as cursor:
        if 'sqlite' in settings.DATABASES['default']['ENGINE'].lower():
            cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='fuel_fuelstation';")
        else:
            cursor.execute("SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_name='fuel_fuelstation');")
        
        result = cursor.fetchone()
        if result:
            print(f"   ✅ Table verified: {result}")
        else:
            print(f"   ❌ Table not found")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Complete!")