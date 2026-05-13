import time
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from django.core.management.base import BaseCommand

from fuel.models import FuelStation


class Command(BaseCommand):
    help = "Import fuel station prices from a CSV file and geocode locations when needed."

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default="fuel-prices-for-be-assessment.csv",
            help="Path to the CSV file containing fuel station data.",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=400,
            help="Number of records to bulk insert per batch.",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["path"])
        if not csv_path.exists():
            raise FileNotFoundError(f"Fuel price CSV not found at: {csv_path}")

        self.stdout.write(f"Loading fuel price data from {csv_path}")
        df = pd.read_csv(csv_path)
        df = df.dropna(subset=["Truckstop Name", "City", "State", "Retail Price"])
        df = df.drop_duplicates(subset=["Truckstop Name", "City", "State", "Retail Price"])

        records = []
        for _, row in df.iterrows():
            station_name = str(row["Truckstop Name"]).strip()
            city = str(row["City"]).strip()
            state = str(row["State"]).strip()
            address = str(row.get("Address", "")).strip()
            price = float(row["Retail Price"])

            coordinates = self._geocode_station(station_name, address, city, state)
            if not coordinates:
                continue

            records.append(
                FuelStation(
                    truckstop_name=station_name,
                    address=address,
                    city=city,
                    state=state,
                    latitude=coordinates["latitude"],
                    longitude=coordinates["longitude"],
                    retail_price=round(price, 3),
                )
            )

            if len(records) >= options["batch_size"]:
                FuelStation.objects.bulk_create(records)
                records.clear()
                self.stdout.write("Imported batch of stations.")

        if records:
            FuelStation.objects.bulk_create(records)
            self.stdout.write("Imported final batch of stations.")

        self.stdout.write(self.style.SUCCESS("Fuel station import completed."))

    def _geocode_station(self, name: str, address: str, city: str, state: str) -> Optional[dict]:
        query = f"{address}, {city}, {state}, USA" if address else f"{city}, {state}, USA"
        params = {
            "q": query,
            "format": "json",
            "limit": 1,
            "addressdetails": 0,
        }
        headers = {"User-Agent": "route-fuel-optimizer-import/1.0"}
        
        time.sleep(2)  # To respect Nominatim's usage policy

        try:
            response = requests.get("https://nominatim.openstreetmap.org/search",
            params=params,
            headers=headers,
            timeout=15
            )
            
            if response.status_code != 200:
                print(f"Failed for {city}, {state}")

                return {
                    "latitude": 0.0,
                    "longitude": 0.0,
                }
            
        except Exception as e:
            print(f"Geocoding failed for {city}, {state}: {e}")
            return {
                "latitude": 0.0,
                "longitude": 0.0,
            }

        data = response.json()
        if not data:
            return {
                "latitude": 0.0,
                "longitude": 0.0,
            }

        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        
        return {
            "latitude": lat, 
            "longitude": lon
        }
