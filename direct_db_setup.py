#!/usr/bin/env python
"""Direct database setup bypassing Django management issues"""
import os
import sys
from pathlib import Path

# Setup path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Load .env
from dotenv import load_dotenv
load_dotenv(project_dir / '.env')

print("=" * 60)
print("DATABASE SETUP SCRIPT")
print("=" * 60)

# Check environment variables
print(f"\n1. Environment Check:")
print(f"   USE_SQLITE: {os.getenv('USE_SQLITE')}")
print(f"   DEBUG: {os.getenv('DEBUG')}")
print(f"   DATABASE_URL: {os.getenv('DATABASE_URL', 'Not set')}")

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'route_fuel_optimizer.settings')
import django
django.setup()

print(f"\n2. Django Configuration:")
from django.conf import settings
print(f"   DATABASES: {settings.DATABASES}")
print(f"   Database Engine: {settings.DATABASES['default']['ENGINE']}")
print(f"   Database Name: {settings.DATABASES['default'].get('NAME', 'N/A')}")

# Check and create tables
print(f"\n3. Creating Database Tables:")
from django.core.management import call_command
try:
    call_command('makemigrations', verbosity=2)
    print("   ✅ makemigrations completed")
except Exception as e:
    print(f"   ❌ makemigrations failed: {e}")

try:
    call_command('migrate', verbosity=2)
    print("   ✅ migrate completed")
except Exception as e:
    print(f"   ❌ migrate failed: {e}")

# Verify table exists
print(f"\n4. Verifying Tables:")
from django.db import connection
with connection.cursor() as cursor:
    if 'sqlite' in settings.DATABASES['default']['ENGINE'].lower():
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='fuel_fuelstation';")
    elif 'postgres' in settings.DATABASES['default']['ENGINE'].lower():
        cursor.execute("SELECT tablename FROM pg_tables WHERE tablename='fuel_fuelstation';")
    
    result = cursor.fetchone()
    if result:
        print(f"   ✅ fuel_fuelstation table exists")
    else:
        print(f"   ❌ fuel_fuelstation table NOT found")

print("\n" + "=" * 60)
print("Setup complete!")
print("=" * 60)