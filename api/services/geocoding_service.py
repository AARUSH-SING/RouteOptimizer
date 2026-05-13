import os
import time
from typing import Dict

import requests
from requests.exceptions import RequestException
from rest_framework.exceptions import ValidationError

from .cache_service import CacheService


class GeocodingService:
    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    USER_AGENT = os.getenv("GEOCODING_USER_AGENT", "route-fuel-optimizer/1.0")
    
    # Fallback common US city coordinates for testing
    COMMON_CITIES = {
        "new york, ny": {"latitude": 40.7128, "longitude": -74.0060},
        "chicago, il": {"latitude": 41.8781, "longitude": -87.6298},
        "los angeles, ca": {"latitude": 34.0522, "longitude": -118.2437},
        "houston, tx": {"latitude": 29.7604, "longitude": -95.3698},
        "phoenix, az": {"latitude": 33.4484, "longitude": -112.0742},
        "philadelphia, pa": {"latitude": 39.9526, "longitude": -75.1652},
        "san antonio, tx": {"latitude": 29.4241, "longitude": -98.4936},
        "san diego, ca": {"latitude": 32.7157, "longitude": -117.1611},
        "dallas, tx": {"latitude": 32.7767, "longitude": -96.7970},
        "denver, co": {"latitude": 39.7392, "longitude": -104.9903},
        "atlanta, ga": {"latitude": 33.7490, "longitude": -84.3880},
        "miami, fl": {"latitude": 25.7617, "longitude": -80.1918},
        "boston, ma": {"latitude": 42.3601, "longitude": -71.0589},
        "seattle, wa": {"latitude": 47.6062, "longitude": -122.3321},
        "minneapolis, mn": {"latitude": 44.9778, "longitude": -93.2650},
        "charlotte, nc": {"latitude": 35.2271, "longitude": -80.8431},
        "san francisco, ca": {"latitude": 37.7749, "longitude": -122.4194},
        "columbus, oh": {"latitude": 39.9612, "longitude": -82.9988},
        "indianapolis, in": {"latitude": 39.7684, "longitude": -86.1581},
        "austin, tx": {"latitude": 30.2672, "longitude": -97.7431},
    }

    @classmethod
    def geocode_city_state(cls, location: str) -> Dict[str, float]:
        cache_key = CacheService.geocode_cache_key(location)
        cached = CacheService.get(cache_key)
        if cached:
            return cached

        # Normalize location for fallback lookup
        location_lower = location.lower().strip()
        if location_lower in cls.COMMON_CITIES:
            result = cls.COMMON_CITIES[location_lower]
            CacheService.set(cache_key, result, timeout=24 * 60 * 60)
            return result

        # Try Nominatim with retries
        max_retries = 3
        for attempt in range(max_retries):
            try:
                params = {
                    "q": location,
                    "format": "json",
                    "addressdetails": 1,
                    "countrycodes": "us",
                    "limit": 1,
                }
                headers = {
                    "User-Agent": cls.USER_AGENT,
                    "Accept": "application/json",
                }
                response = requests.get(
                    cls.NOMINATIM_URL, params=params, headers=headers, timeout=10
                )
                response.raise_for_status()
                
                results = response.json()
                if results:
                    item = results[0]
                    address = item.get("address", {})
                    country_code = address.get("country_code", "").upper()
                    if country_code != "US":
                        raise ValidationError("Only locations within the United States are supported.")
                    
                    coordinates = {
                        "latitude": float(item["lat"]),
                        "longitude": float(item["lon"]),
                    }
                    CacheService.set(cache_key, coordinates, timeout=24 * 60 * 60)
                    return coordinates
                else:
                    raise ValidationError(f"Unable to geocode location: {location}")
                    
            except RequestException as exc:
                if attempt < max_retries - 1:
                    # Wait before retry (exponential backoff)
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                else:
                    error_detail = ""
                    if hasattr(exc, "response") and exc.response is not None:
                        try:
                            error_detail = f" (HTTP {exc.response.status_code})"
                        except Exception:
                            pass
                    raise ValidationError(
                        f"Geocoding service is unavailable{error_detail}. Try a major US city."
                    ) from exc
            except ValidationError:
                raise
            except Exception as exc:
                raise ValidationError(
                    f"Error geocoding location: {str(exc)}"
                ) from exc
        
        raise ValidationError(f"Unable to geocode location: {location}")

        item = results[0]
        address = item.get("address", {})
        country_code = address.get("country_code", "").upper()
        if country_code != "US":
            raise ValidationError("Only locations within the United States are supported.")

        coordinates = {
            "latitude": float(item["lat"]),
            "longitude": float(item["lon"]),
        }
        CacheService.set(cache_key, coordinates, timeout=24 * 60 * 60)
        return coordinates
