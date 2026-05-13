import os
import sys
import django
from pathlib import Path

# Add the project directory to the Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set environment variables
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'route_fuel_optimizer.settings')

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv(project_dir / '.env')

print("Environment variables:")
print(f"USE_SQLITE: {os.getenv('USE_SQLITE')}")
print(f"DATABASE_URL: {os.getenv('DATABASE_URL')}")

# Setup Django
django.setup()

print("Django setup complete")

# Now run the migration
from django.core.management import execute_from_command_line
print("Running migrations...")
execute_from_command_line(['manage.py', 'migrate', '--verbosity=2'])