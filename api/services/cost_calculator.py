from typing import Dict, List


class CostCalculator:
    MPG = 10.0

    @classmethod
    def calculate(cls, route: Dict, fuel_stops: List[Dict]) -> Dict:
        distance_miles = route["distance_miles"]
        total_cost = 0.0

        if fuel_stops:
            total_cost = sum(stop["estimated_cost"] for stop in fuel_stops)
        else:
            estimated_price = cls._estimate_route_price(route)
            total_cost = (distance_miles / cls.MPG) * estimated_price

        return {
            "distance_miles": distance_miles,
            "estimated_total_cost": round(total_cost, 2),
            "fuel_stops": fuel_stops,
        }

    @classmethod
    def _estimate_route_price(cls, route: Dict) -> float:
        return 3.75
