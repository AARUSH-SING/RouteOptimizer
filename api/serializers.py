from rest_framework import serializers


class OptimizeRouteSerializer(serializers.Serializer):
    start = serializers.CharField(max_length=128)
    finish = serializers.CharField(max_length=128)

    def validate(self, attrs):
        if attrs["start"].strip() == attrs["finish"].strip():
            raise serializers.ValidationError("Start and finish locations must be different.")
        return attrs


class FuelStopSerializer(serializers.Serializer):
    truckstop_name = serializers.CharField()
    city = serializers.CharField()
    state = serializers.CharField()
    retail_price = serializers.FloatField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    fuel_needed_gallons = serializers.FloatField()
    estimated_cost = serializers.FloatField()


class RouteOptimizeResponseSerializer(serializers.Serializer):
    start = serializers.CharField()
    finish = serializers.CharField()
    distance_miles = serializers.FloatField()
    estimated_total_cost = serializers.FloatField()
    fuel_stops = FuelStopSerializer(many=True)
    route_polyline = serializers.CharField()
