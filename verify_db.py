#!/usr/bin/env python
"""Verify database state"""
import os
import sys
from pathlib import Path
import sqlite3

project_dir = Path(__file__).parent
db_path = project_dir / "db.sqlite3"

print("=" * 60)
print("DATABASE STATE VERIFICATION")
print("=" * 60)

if db_path.exists():
    print(f"\n✅ Database file exists: {db_path}")
    print(f"   Size: {db_path.stat().st_size} bytes")
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print(f"\nTables in database ({len(tables)} total):")
    for table in tables:
        table_name = table[0]
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"  - {table_name}: {count} records")
    
    # Check for fuel_fuelstation specifically
    print("\n" + "-" * 60)
    if ('fuel_fuelstation',) in tables:
        cursor.execute("SELECT COUNT(*) FROM fuel_fuelstation;")
        count = cursor.fetchone()[0]
        print(f"✅ fuel_fuelstation table EXISTS with {count} records")
        
        if count == 0:
            print("   ⚠️  Table is empty - need to import fuel data")
        else:
            print(f"   ✅ Data loaded - {count} fuel stations ready")
            # Show sample
            cursor.execute("SELECT truckstop_name, city, state FROM fuel_fuelstation LIMIT 3;")
            print("   Sample records:")
            for row in cursor.fetchall():
                print(f"     - {row[0]} in {row[1]}, {row[2]}")
    else:
        print("❌ fuel_fuelstation table NOT FOUND")
        print("   Run: python full_setup.py")
    
    conn.close()
else:
    print(f"\n❌ Database file not found: {db_path}")
    print("   Creating new database...")
    conn = sqlite3.connect(str(db_path))
    conn.close()
    print("   ✅ Database created")

print("\n" + "=" * 60)