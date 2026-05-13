import sqlite3
import os

# Database path
db_path = 'db.sqlite3'

# Connect to database (creates it if it doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create the fuel_fuelstation table
create_table_sql = """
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

cursor.execute(create_table_sql)

# Create indexes
cursor.execute("CREATE INDEX IF NOT EXISTS fuel_fuelstation_latitude_idx ON fuel_fuelstation (latitude);")
cursor.execute("CREATE INDEX IF NOT EXISTS fuel_fuelstation_longitude_idx ON fuel_fuelstation (longitude);")
cursor.execute("CREATE INDEX IF NOT EXISTS fuel_fuelstation_retail_price_idx ON fuel_fuelstation (retail_price);")

# Commit changes
conn.commit()

print("✅ fuel_fuelstation table created successfully!")

# Verify the table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='fuel_fuelstation';")
result = cursor.fetchone()
if result:
    print("✅ Table verification: fuel_fuelstation exists")
else:
    print("❌ Table verification failed")

conn.close()