# Route Fuel Optimizer

A production-ready Django REST API for optimizing fuel stops between a start and finish location within the United States.

## Features

- Accepts `start` and `finish` locations using city/state strings.
- Uses Nominatim for free geocoding and OpenRouteService for routing.
- Computes a single driving route and returns encoded polyline geometry.
- Uses an imported fuel station dataset to select optimized fuel stops.
- Supports a 500-mile max range with 10 MPG efficiency.
- Implements caching for route and geocoding results.
- Includes Docker + Docker Compose for PostgreSQL and Redis.

## Architecture

- `api/` contains the REST API layer, serializers, views, and service layer.
- `fuel/` stores the `FuelStation` model, admin registration, and import command.
- `route_fuel_optimizer/` contains project settings, URLs, and WSGI/ASGI entrypoints.
- `services/` implement routing, geocoding, stopping logic, cost calculations and caching.

## Setup

1. Copy `.env.example` to `.env` and fill in `ORS_API_KEY`.
2. Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Run database migrations:

```bash
python manage.py migrate
```

4. Import fuel station data:

```bash
python manage.py import_fuel_prices --path fuel-prices-for-be-assessment.csv
```

5. Run the server:

```bash
python manage.py runserver
```

## Docker

Start services with:

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000/api/optimize-route/`.

## API Usage

### Request

POST `/api/optimize-route/`

```json
{
  "start": "New York, NY",
  "finish": "Chicago, IL"
}
```

### Response

```json
{
  "start": "New York, NY",
  "finish": "Chicago, IL",
  "distance_miles": 790.23,
  "estimated_total_cost": 248.52,
  "fuel_stops": [
    {
      "truckstop_name": "Pilot Travel Center",
      "city": "Cleveland",
      "state": "OH",
      "retail_price": 3.12,
      "latitude": 41.4993,
      "longitude": -81.6944,
      "fuel_needed_gallons": 42.5,
      "estimated_cost": 132.6
    }
  ],
  "route_polyline": "encoded_polyline"
}
```

## Optimization Strategy

- Uses one OpenRouteService route call per request.
- Samples the route every ~430 miles for refueling decisions.
- Filters fuel stations by bounding box and chooses the cheapest reachable station.
- Adds cost-aware buffer fuel when cheap stations appear before expensive ones.
- Caches route and geocoding results to minimize external API usage.

## Notes

- Configure `ORS_API_KEY` before first use.
- The `import_fuel_prices` command geocodes station addresses and bulk inserts clean records.
- Redis caching is enabled when `REDIS_URL` is present.
