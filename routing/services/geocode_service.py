import requests
from django.conf import settings


def geocode_location(location):

    url = "https://api.openrouteservice.org/geocode/search"

    params = {
        "api_key": settings.ORS_API_KEY,
        "text": location,
        "size": 1
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    features = data.get("features", [])

    if not features:
        raise ValueError(f"Location not found: {location}")

    return features[0]["geometry"]["coordinates"]
