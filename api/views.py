from django.conf import settings
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import OptimizeRouteSerializer, RouteOptimizeResponseSerializer
from .services.cost_calculator import CostCalculator
from .services.fuel_optimizer import FuelOptimizer, RouteOptimizationError
from .services.geocoding_service import GeocodingService
from .services.route_service import RouteService


class HomeView(APIView):
    def get(self, request):
        return Response(
            {
                "message": "Route Fuel Optimizer API",
                "endpoints": ["POST /api/optimize-route/"],
                "notes": "Send JSON with start and finish city/state values.",
            }
        )


class OptimizeRouteView(APIView):
    def post(self, request):
        # Check for required fields
        data = request.data if request.data else {}
        
        if "start" not in data or not data.get("start"):
            return Response(
                {"detail": "Missing required field: 'start'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if "finish" not in data or not data.get("finish"):
            return Response(
                {"detail": "Missing required field: 'finish'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = OptimizeRouteSerializer(data=request.data)
        if not serializer.is_valid():
            errors_str = "; ".join([f"{k}: {v}" for k, v in serializer.errors.items()])
            return Response(
                {"detail": f"Validation error: {errors_str}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        start = serializer.validated_data["start"].strip()
        finish = serializer.validated_data["finish"].strip()

        try:
            start_location = GeocodingService.geocode_city_state(start)
            finish_location = GeocodingService.geocode_city_state(finish)
            route = RouteService.get_route(start_location, finish_location)
            stops = FuelOptimizer(route).find_stops()
            route_summary = CostCalculator.calculate(route, stops)

            response_data = {
                "start": start,
                "finish": finish,
                "distance_miles": round(route_summary["distance_miles"], 2),
                "estimated_total_cost": round(route_summary["estimated_total_cost"], 2),
                "fuel_stops": [
                    {
                        "truckstop_name": stop["truckstop_name"],
                        "city": stop["city"],
                        "state": stop["state"],
                        "retail_price": round(stop["retail_price"], 3),
                        "latitude": stop["latitude"],
                        "longitude": stop["longitude"],
                        "fuel_needed_gallons": round(stop["fuel_needed_gallons"], 2),
                        "estimated_cost": round(stop["estimated_cost"], 2),
                    }
                    for stop in stops
                ],
                "route_polyline": route["polyline"],
            }

            output_serializer = RouteOptimizeResponseSerializer(data=response_data)
            output_serializer.is_valid(raise_exception=True)
            return Response(output_serializer.validated_data)
        except ValidationError:
            raise
        except (ValueError, RouteOptimizationError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        except Exception as exc:
            return Response(
                {
                    "detail": str(exc) if settings.DEBUG else "Unable to optimize route at this time. Please try again later."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
