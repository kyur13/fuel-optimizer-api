from django.test import TestCase

from routing.models import FuelStation
from routing.services.fuel_optimizer import optimize_fuel_stops


def route_fixture():
    return {
        "features": [
            {
                "geometry": {
                    "coordinates": [
                        [-74.0060, 40.7128],
                        [-75.1652, 39.9526],
                    ]
                }
            }
        ]
    }


class FuelOptimizerTests(TestCase):
    def test_prefers_station_in_route_state_over_global_cheapest(self):
        FuelStation.objects.create(
            truckstop_id=1,
            name="Far Away Cheap Fuel",
            address="1 Texas Way",
            city="Harrold",
            state="TX",
            fuel_price=1.99,
        )
        FuelStation.objects.create(
            truckstop_id=2,
            name="Route State Fuel",
            address="1 Market Street",
            city="Philadelphia",
            state="PA",
            fuel_price=3.25,
        )

        result = optimize_fuel_stops(route_fixture(), 100)

        self.assertEqual(len(result["fuel_stops"]), 1)
        self.assertEqual(
            result["fuel_stops"][0]["station"]["state"],
            "PA",
        )

    def test_long_routes_require_multiple_fuel_purchases(self):
        FuelStation.objects.create(
            truckstop_id=3,
            name="Pennsylvania Fuel",
            address="1 Market Street",
            city="Philadelphia",
            state="PA",
            fuel_price=3.25,
        )
        FuelStation.objects.create(
            truckstop_id=4,
            name="New York Fuel",
            address="1 Broadway",
            city="New York",
            state="NY",
            fuel_price=3.50,
        )

        result = optimize_fuel_stops(route_fixture(), 650)

        self.assertEqual(len(result["fuel_stops"]), 2)
        self.assertEqual(result["fuel_stops"][0]["gallons"], 50)
        self.assertEqual(result["fuel_stops"][1]["gallons"], 15)

    def test_optimizer_uses_fixed_station_query_count(self):
        for index in range(10):
            FuelStation.objects.create(
                truckstop_id=100 + index,
                name=f"Route Fuel {index}",
                address="1 Market Street",
                city="Philadelphia",
                state="PA",
                fuel_price=3.00 + index,
            )

        with self.assertNumQueries(1):
            result = optimize_fuel_stops(route_fixture(), 1800)

        self.assertEqual(len(result["fuel_stops"]), 4)
