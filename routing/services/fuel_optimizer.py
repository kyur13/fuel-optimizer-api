import math
from dataclasses import dataclass

from routing.models import FuelStation


MAX_RANGE_MILES = 500
MILES_PER_GALLON = 10
TANK_GALLONS = MAX_RANGE_MILES / MILES_PER_GALLON
CORRIDOR_DEGREES = 1.0


STATE_BOUNDS = {
    "AL": (30.1, 35.1, -88.5, -84.9),
    "AR": (33.0, 36.6, -94.7, -89.6),
    "AZ": (31.2, 37.1, -114.9, -109.0),
    "CA": (32.5, 42.1, -124.5, -114.1),
    "CO": (36.9, 41.1, -109.1, -102.0),
    "CT": (40.9, 42.1, -73.8, -71.7),
    "DC": (38.7, 39.0, -77.2, -76.9),
    "DE": (38.4, 39.9, -75.8, -75.0),
    "FL": (24.4, 31.1, -87.7, -80.0),
    "GA": (30.3, 35.1, -85.7, -80.8),
    "IA": (40.3, 43.6, -96.7, -90.1),
    "ID": (42.0, 49.1, -117.3, -111.0),
    "IL": (36.9, 42.6, -91.6, -87.0),
    "IN": (37.7, 41.8, -88.1, -84.8),
    "KS": (36.9, 40.1, -102.1, -94.5),
    "KY": (36.4, 39.2, -89.6, -81.9),
    "LA": (28.8, 33.1, -94.1, -88.8),
    "MA": (41.2, 42.9, -73.6, -69.9),
    "MD": (37.8, 39.8, -79.5, -75.0),
    "ME": (42.9, 47.5, -71.1, -66.8),
    "MI": (41.7, 48.4, -90.5, -82.1),
    "MN": (43.4, 49.4, -97.3, -89.5),
    "MO": (35.9, 40.7, -95.8, -89.0),
    "MS": (30.1, 35.1, -91.7, -88.1),
    "MT": (44.3, 49.1, -116.1, -104.0),
    "NC": (33.8, 36.7, -84.4, -75.4),
    "ND": (45.9, 49.1, -104.1, -96.5),
    "NE": (39.9, 43.1, -104.1, -95.3),
    "NH": (42.6, 45.4, -72.6, -70.6),
    "NJ": (38.8, 41.4, -75.6, -73.8),
    "NM": (31.3, 37.1, -109.1, -103.0),
    "NV": (35.0, 42.1, -120.1, -114.0),
    "NY": (40.4, 45.1, -79.8, -71.8),
    "OH": (38.3, 42.4, -84.9, -80.5),
    "OK": (33.6, 37.1, -103.1, -94.4),
    "OR": (41.9, 46.3, -124.7, -116.4),
    "PA": (39.7, 42.6, -80.6, -74.6),
    "RI": (41.1, 42.1, -71.9, -71.1),
    "SC": (32.0, 35.3, -83.4, -78.5),
    "SD": (42.4, 45.9, -104.1, -96.4),
    "TN": (34.9, 36.8, -90.4, -81.6),
    "TX": (25.8, 36.6, -106.7, -93.5),
    "UT": (36.9, 42.1, -114.1, -109.0),
    "VA": (36.5, 39.5, -83.8, -75.2),
    "VT": (42.7, 45.1, -73.5, -71.5),
    "WA": (45.5, 49.1, -124.8, -116.9),
    "WI": (42.4, 47.2, -92.9, -86.8),
    "WV": (37.1, 40.7, -82.7, -77.7),
    "WY": (40.9, 45.1, -111.1, -104.0),
}


@dataclass
class RoutePoint:
    longitude: float
    latitude: float
    miles_from_start: float


def optimize_fuel_stops(route, total_miles):
    route_points = _route_points(route)
    route_states = _states_for_route(route_points)
    stop_count = max(1, math.ceil(total_miles / MAX_RANGE_MILES))
    segment_miles = _segment_lengths(total_miles, stop_count)
    route_candidates = _candidate_station_rows(route_states)
    fallback_candidates = []
    selected_stops = []
    used_station_ids = set()

    for index, segment_distance in enumerate(segment_miles, start=1):
        target_mile = min(index * MAX_RANGE_MILES, total_miles)
        marker = _point_at_mile(route_points, target_mile)
        segment_states = _states_near_marker(marker) or route_states
        station = _best_station_for_marker(
            route_candidates,
            segment_states,
            marker,
            used_station_ids,
        )

        if station is None:
            if not fallback_candidates:
                fallback_candidates = _candidate_station_rows()

            station = _best_station_for_marker(
                fallback_candidates,
                set(),
                marker,
                used_station_ids,
            )

        if station is None:
            continue

        used_station_ids.add(station["id"])
        station_latitude, station_longitude, source = _station_marker(
            station,
            marker,
        )
        gallons = segment_distance / MILES_PER_GALLON
        cost = gallons * station["fuel_price"]

        selected_stops.append({
            "sequence": index,
            "route_mile": round(target_mile, 2),
            "gallons": round(gallons, 2),
            "estimated_cost": round(cost, 2),
            "station": {
                "id": station["id"],
                "truckstop_id": station["truckstop_id"],
                "name": station["name"].strip(),
                "address": station["address"].strip(),
                "city": station["city"].strip(),
                "state": station["state"].strip(),
                "fuel_price": station["fuel_price"],
                "latitude": station_latitude,
                "longitude": station_longitude,
                "coordinate_source": source,
            },
        })

    return {
        "max_range_miles": MAX_RANGE_MILES,
        "miles_per_gallon": MILES_PER_GALLON,
        "tank_gallons": TANK_GALLONS,
        "route_states": sorted(route_states),
        "fuel_stops": selected_stops,
        "total_gallons": round(sum(stop["gallons"] for stop in selected_stops), 2),
        "total_cost": round(sum(stop["estimated_cost"] for stop in selected_stops), 2),
    }


def _candidate_station_rows(states=None):
    queryset = FuelStation.objects.all()

    if states:
        queryset = queryset.filter(state__in=states)

    return list(
        queryset
        .order_by("fuel_price")
        .values(
            "id",
            "truckstop_id",
            "name",
            "address",
            "city",
            "state",
            "fuel_price",
            "latitude",
            "longitude",
        )
    )


def _best_station_for_marker(stations, states, marker, used_station_ids):
    for station in stations:
        if station["id"] in used_station_ids:
            continue

        if states and station["state"] not in states:
            continue

        if _station_is_candidate_for_marker(station, marker):
            return station

    return None


def _station_is_candidate_for_marker(station, marker):
    if not marker:
        return True

    has_coordinates = (
        station["latitude"] not in (None, 0) and
        station["longitude"] not in (None, 0)
    )

    if not has_coordinates:
        return True

    return (
        marker.latitude - CORRIDOR_DEGREES <= station["latitude"] <= marker.latitude + CORRIDOR_DEGREES and
        marker.longitude - CORRIDOR_DEGREES <= station["longitude"] <= marker.longitude + CORRIDOR_DEGREES
    )


def _station_marker(station, route_marker):
    has_coordinates = (
        station["latitude"] not in (None, 0) and
        station["longitude"] not in (None, 0)
    )

    if has_coordinates:
        return station["latitude"], station["longitude"], "station"

    return route_marker.latitude, route_marker.longitude, "route_estimate"


def _route_points(route):
    coordinates = route["features"][0]["geometry"]["coordinates"]

    if coordinates and isinstance(coordinates[0][0], list):
        coordinates = [
            coordinate
            for line in coordinates
            for coordinate in line
        ]

    points = []
    total = 0
    previous = None

    for longitude, latitude, *_ in coordinates:
        if previous:
            total += _haversine_miles(
                previous.latitude,
                previous.longitude,
                latitude,
                longitude,
            )

        point = RoutePoint(
            longitude=longitude,
            latitude=latitude,
            miles_from_start=total,
        )
        points.append(point)
        previous = point

    return points


def _point_at_mile(points, target_mile):
    if not points:
        raise ValueError("Route has no coordinates")

    for index, point in enumerate(points):
        if point.miles_from_start >= target_mile:
            if index == 0:
                return point

            previous = points[index - 1]
            span = point.miles_from_start - previous.miles_from_start
            ratio = 0 if span == 0 else (target_mile - previous.miles_from_start) / span

            return RoutePoint(
                longitude=previous.longitude + ((point.longitude - previous.longitude) * ratio),
                latitude=previous.latitude + ((point.latitude - previous.latitude) * ratio),
                miles_from_start=target_mile,
            )

    return points[-1]


def _segment_lengths(total_miles, stop_count):
    lengths = []
    remaining = total_miles

    for _ in range(stop_count):
        segment = min(MAX_RANGE_MILES, remaining)
        lengths.append(segment)
        remaining -= segment

    return lengths


def _states_for_route(points):
    states = set()

    for point in points[::max(1, len(points) // 100)]:
        states.update(_states_near_marker(point))

    return states


def _states_near_marker(marker):
    states = set()

    for state, bounds in STATE_BOUNDS.items():
        min_latitude, max_latitude, min_longitude, max_longitude = bounds

        if (
            min_latitude <= marker.latitude <= max_latitude and
            min_longitude <= marker.longitude <= max_longitude
        ):
            states.add(state)

    return states


def _haversine_miles(lat1, lon1, lat2, lon2):
    earth_radius_miles = 3958.8
    lat1, lon1, lat2, lon2 = map(
        math.radians,
        [lat1, lon1, lat2, lon2],
    )
    delta_latitude = lat2 - lat1
    delta_longitude = lon2 - lon1
    haversine = (
        math.sin(delta_latitude / 2) ** 2 +
        math.cos(lat1) *
        math.cos(lat2) *
        math.sin(delta_longitude / 2) ** 2
    )

    return earth_radius_miles * 2 * math.asin(math.sqrt(haversine))
