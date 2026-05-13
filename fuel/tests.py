from django.test import TestCase

from api.services.fuel_optimizer import FuelOptimizer
from fuel.models import FuelStation


class FuelOptimizerTests(TestCase):
    def setUp(self):
        FuelStation.objects.create(
            truckstop_name="Cheap Fill",
            address="I-70",
            city="Columbus",
            state="OH",
            latitude=39.0,
            longitude=-86.0,
            retail_price=3.05,
        )
        FuelStation.objects.create(
            truckstop_name="Midway Fuel",
            address="I-70",
            city="Springfield",
            state="IL",
            latitude=38.0,
            longitude=-98.0,
            retail_price=3.15,
        )

    def test_find_stops_returns_optimized_stations(self):
        route = {
            "distance_miles": 1500.0,
            "coordinates": [
                [-74.0, 40.0],
                [-86.0, 39.0],
                [-98.0, 38.0],
                [-110.0, 37.0],
                [-118.0, 34.0],
            ],
            "polyline": "testpolyline",
        }
        optimizer = FuelOptimizer(route)
        stops = optimizer.find_stops()
        self.assertTrue(len(stops) >= 1)
        self.assertEqual(stops[0]["city"], "Columbus")
        self.assertGreater(stops[0]["fuel_needed_gallons"], 0)
