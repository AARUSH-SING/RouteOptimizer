import os
import sys
import django
from pathlib import Path

# Setup paths
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'route_fuel_optimizer.settings')

# Load environment
from dotenv import load_dotenv
load_dotenv(project_dir / '.env')

# Setup Django
django.setup()

# Run makemigrations
from django.core.management import execute_from_command_line
print("Running makemigrations...")
execute_from_command_line(['manage.py', 'makemigrations'])

print("Running migrate...")
execute_from_command_line(['manage.py', 'migrate'])