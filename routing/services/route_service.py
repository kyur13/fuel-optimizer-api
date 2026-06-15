import requests
from django.conf import settings


def get_route(start_coords, end_coords):

    url = (
        "https://api.openrouteservice.org/"
        "v2/directions/driving-car/geojson"
    )

    headers = {
        "Authorization": settings.ORS_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "coordinates": [
            start_coords,
            end_coords
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    return response.json()
