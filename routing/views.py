from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import APIException

from .serializers import RouteSerializer

from routing.services.geocode_service import (
    geocode_location
)

from routing.services.route_service import (
    get_route
)

from routing.services.fuel_optimizer import (
    optimize_fuel_stops
)


class OptimizeRouteView(APIView):

    def post(self, request):

        serializer = RouteSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        start = serializer.validated_data["start"]
        destination = serializer.validated_data["destination"]

        try:
            start_coords = geocode_location(start)
            end_coords = geocode_location(destination)

            route = get_route(
                start_coords,
                end_coords
            )
        except Exception as exc:
            raise APIException(
                "Could not fetch route data. Please check the locations and routing API key."
            ) from exc

        meters = route["features"][0]["properties"][
            "summary"
        ]["distance"]

        miles = meters * 0.000621371

        optimization = optimize_fuel_stops(
            route,
            miles
        )

        return Response({
            "start": start,
            "destination": destination,
            "distance_miles": round(miles, 2),
            "fuel_needed_gallons": optimization["total_gallons"],
            "estimated_cost": optimization["total_cost"],
            "vehicle": {
                "max_range_miles": optimization["max_range_miles"],
                "miles_per_gallon": optimization["miles_per_gallon"],
                "tank_gallons": optimization["tank_gallons"],
            },
            "route_states": optimization["route_states"],
            "fuel_stops": optimization["fuel_stops"],
            "map": {
                "type": "geojson",
                "provider": "OpenRouteService",
            },
            "route": route
        })
