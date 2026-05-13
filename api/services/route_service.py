import os
from typing import Dict

import polyline
import requests
from django.conf import settings
from requests.exceptions import RequestException

from .cache_service import CacheService


class RouteService:
    ORS_API_URL = "https://api.openrouteservice.org/v2/directions/driving-car"

    @classmethod
    def get_route(cls, start: Dict[str, float], finish: Dict[str, float]) -> Dict:
        cache_key = CacheService.route_cache_key(start["latitude"], start["longitude"], finish["latitude"], finish["longitude"])
        cached = CacheService.get(cache_key)
        if cached:
            return cached

        api_key = settings.ORS_API_KEY

        if not api_key:
            raise ValueError("OpenRouteService API key is required. Set ORS_API_KEY in environment.")

        body = {
            "coordinates": [
                [start["longitude"], start["latitude"]],
                [finish["longitude"], finish["latitude"]],
            ],
            "units": "m",
            "geometry": True,
            "instructions": False,
        }
        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(cls.ORS_API_URL, json=body, headers=headers, timeout=20)
            response.raise_for_status()
        except RequestException as exc:
            response = getattr(exc, "response", None)
            if response is not None and response.status_code in {401, 403, 404}:
                try:
                    response = requests.post(
                        cls.ORS_API_URL,
                        json=body,
                        params={"api_key": api_key},
                        headers={"Content-Type": "application/json"},
                        timeout=20,
                    )
                    response.raise_for_status()
                except RequestException:
                    detail = response.text if response is not None else str(exc)
                    raise ValueError(
                        f"Unable to retrieve route from the routing service. {detail}"
                    ) from exc
            else:
                detail = response.text if response is not None else str(exc)
                raise ValueError(
                    f"Unable to retrieve route from the routing service. {detail}"
                ) from exc

        data = response.json()
        routes = data.get("routes")
        if not routes:
            error_detail = data.get("error") or data
            raise ValueError(
                f"No route geometry returned from routing service. {error_detail}"
            )

        route = routes[0]
        summary = route.get("summary", {})
        geometry_str = route.get("geometry", "")
        coordinates = []
        if geometry_str:
            coordinates = polyline.decode(geometry_str)

        if not coordinates or "distance" not in summary:
            raise ValueError(
                f"Invalid route response from OpenRouteService. {data}"
            )

        distance_meters = summary["distance"]
        distance_miles = distance_meters / 1609.34
        polyline_str = polyline.encode([(lat, lon) for lon, lat in coordinates], precision=5)
        result = {
            "distance_meters": distance_meters,
            "distance_miles": distance_miles,
            "coordinates": coordinates,
            "polyline": polyline_str,
        }
        CacheService.set(cache_key, result, timeout=60 * 60)
        return result
