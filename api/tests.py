import json
from unittest.mock import patch

from django.test import TestCase

from .serializers import OptimizeRouteSerializer


class OptimizeRouteSerializerTests(TestCase):
    def test_serializer_rejects_same_start_and_finish(self):
        serializer = OptimizeRouteSerializer(data={"start": "Austin, TX", "finish": "Austin, TX"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)


class OptimizeRouteAPITests(TestCase):
    @patch("api.views.GeocodingService.geocode_city_state")
    @patch("api.views.RouteService.get_route")
    @patch("api.views.FuelOptimizer.find_stops")
    def test_optimize_route_success(self, mock_find_stops, mock_get_route, mock_geocode):
        mock_geocode.side_effect = [
            {"latitude": 40.7128, "longitude": -74.0060},
            {"latitude": 41.8781, "longitude": -87.6298},
        ]
        mock_get_route.return_value = {
            "distance_miles": 790.0,
            "polyline": "abcd1234",
            "coordinates": [[-74.0060, 40.7128], [-87.6298, 41.8781]],
        }
        mock_find_stops.return_value = [
            {
                "truckstop_name": "Test Stop",
                "city": "Cleveland",
                "state": "OH",
                "retail_price": 3.25,
                "latitude": 41.5,
                "longitude": -81.7,
                "fuel_needed_gallons": 42.0,
                "estimated_cost": 136.5,
            }
        ]

        response = self.client.post(
            "/api/optimize-route/",
            data=json.dumps({"start": "New York, NY", "finish": "Chicago, IL"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["start"], "New York, NY")
        self.assertEqual(payload["finish"], "Chicago, IL")
        self.assertEqual(payload["route_polyline"], "abcd1234")
        self.assertEqual(len(payload["fuel_stops"]), 1)

    def test_optimize_route_missing_fields_returns_400(self):
        response = self.client.post(
            "/api/optimize-route/",
            data=json.dumps({"start": "New York, NY"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("finish", response.json())
