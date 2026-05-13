import math
from typing import Dict, List, Optional

from django.db.models import QuerySet

from fuel.models import FuelStation


class RouteOptimizationError(Exception):
    pass


class FuelOptimizer:
    MAX_RANGE_MILES = 500.0
    MPG = 10.0
    SAMPLE_DISTANCE_MILES = 430.0
    SEARCH_RADIUS_MILES = 60.0

    def __init__(self, route: Dict):
        self.route = route
        self.coordinates = route["coordinates"]
        self.distance_miles = route["distance_miles"]
        self._cumulative_distances = self._build_cumulative_distances()

    def find_stops(self) -> List[Dict]:
        if self.distance_miles <= self.MAX_RANGE_MILES:
            return []

        sample_points = self._generate_sample_points()
        stops: List[Dict] = []

        for index, sample in enumerate(sample_points):
            station = self._find_station_near(sample)
            if station is None:
                raise RouteOptimizationError("No reachable fuel station could be found for the route segment.")

            stop = self._build_stop(station, sample, index, sample_points)
            stops.append(stop)

        return stops

    def _generate_sample_points(self) -> List[List[float]]:
        target_mile = self.SAMPLE_DISTANCE_MILES
        sample_points: List[List[float]] = []
        while target_mile < self.distance_miles:
            sample = self._nearest_route_point(target_mile)
            if sample:
                sample_points.append(sample)
            target_mile += self.SAMPLE_DISTANCE_MILES
        return sample_points

    def _build_stop(self, station: Dict, sample_point: List[float], index: int, samples: List[List[float]]) -> Dict:
        next_target = samples[index + 1] if index + 1 < len(samples) else [self.coordinates[-1][0], self.coordinates[-1][1]]
        segment_distance = self._estimate_distance_miles([station["longitude"], station["latitude"]], [next_target[0], next_target[1]])
        fuel_needed = min(self.MAX_RANGE_MILES, max(segment_distance, self.MAX_RANGE_MILES * 0.85)) / self.MPG
        if index + 1 < len(samples):
            next_price = self._estimate_next_price(next_target)
            if next_price and station["retail_price"] < next_price:
                fuel_needed = min(self.MAX_RANGE_MILES / self.MPG, fuel_needed + 3.0)

        return {
            "truckstop_name": station["truckstop_name"],
            "city": station["city"],
            "state": station["state"],
            "retail_price": station["retail_price"],
            "latitude": station["latitude"],
            "longitude": station["longitude"],
            "fuel_needed_gallons": round(fuel_needed, 2),
            "estimated_cost": round(fuel_needed * station["retail_price"], 2),
        }

    def _estimate_next_price(self, next_target: List[float]) -> Optional[float]:
        station = self._find_station_near(next_target)
        return station["retail_price"] if station else None

    def _find_station_near(self, point: List[float]) -> Optional[Dict]:
        lat, lon = point[1], point[0]
        latitude_delta = self.SEARCH_RADIUS_MILES / 69.0
        longitude_delta = self.SEARCH_RADIUS_MILES / max(abs(math.cos(math.radians(lat))), 0.01) / 69.0
        station_queryset: QuerySet = FuelStation.objects.filter(
            latitude__gte=lat - latitude_delta,
            latitude__lte=lat + latitude_delta,
            longitude__gte=lon - longitude_delta,
            longitude__lte=lon + longitude_delta,
        ).order_by("retail_price")[:50]

        best_station = None
        best_score = float("inf")
        for station in station_queryset:
            distance = self._estimate_distance_miles([station.longitude, station.latitude], point)
            if distance > self.SEARCH_RADIUS_MILES:
                continue
            score = station.retail_price + (distance / 100.0)
            if score < best_score:
                best_station = station
                best_score = score

        if best_station is None:
            return None

        return {
            "truckstop_name": best_station.truckstop_name,
            "city": best_station.city,
            "state": best_station.state,
            "retail_price": float(best_station.retail_price),
            "latitude": float(best_station.latitude),
            "longitude": float(best_station.longitude),
        }

    def _nearest_route_point(self, target_miles: float) -> List[float]:
        for idx, cumulative in enumerate(self._cumulative_distances):
            if cumulative >= target_miles:
                return self.coordinates[idx]
        return self.coordinates[-1]

    def _build_cumulative_distances(self) -> List[float]:
        cumulative = [0.0]
        for previous, current in zip(self.coordinates, self.coordinates[1:]):
            previous_coord = (previous[1], previous[0])
            current_coord = (current[1], current[0])
            cumulative.append(cumulative[-1] + self._haversine(previous_coord, current_coord))
        return cumulative

    def _estimate_distance_miles(self, start: List[float], finish: List[float]) -> float:
        return self._haversine((start[1], start[0]), (finish[1], finish[0]))

    @staticmethod
    def _haversine(start: tuple[float, float], end: tuple[float, float]) -> float:
        lat1, lon1 = start
        lat2, lon2 = end
        radius = 3958.8
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return radius * c
