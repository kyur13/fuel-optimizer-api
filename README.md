# Fuel Optimizer API

Django REST API for choosing cost-effective fuel stops along a US driving route.

## What It Does

- Accepts a start and destination location in the USA.
- Uses OpenRouteService for geocoding and driving route GeoJSON.
- Uses the provided CSV fuel-price data stored in PostgreSQL.
- Assumes a vehicle range of 500 miles and fuel economy of 10 miles per gallon.
- Returns route GeoJSON, route states, fuel stop markers, gallons, and estimated fuel spend.

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `.env` with your OpenRouteService API key and PostgreSQL settings.

Create the database:

```sql
CREATE DATABASE fuel_optimizer;
```

Run migrations and import the CSV:

```bash
python manage.py migrate
python manage.py import_fuel_data
```

`import_fuel_data` rebuilds the station table from the CSV so repeated setup runs stay clean.

Optional: geocode station records in the background so returned station coordinates can use actual station locations instead of route-estimated marker coordinates.

```bash
python manage.py geocode_stations
```

## Run

```bash
python manage.py runserver
```

API docs:

```text
http://127.0.0.1:8000/api/docs/
```

## Endpoint

`POST /api/optimize-route/`

Request:

```json
{
  "start": "New York, NY",
  "destination": "Philadelphia, PA"
}
```

Response includes:

- `distance_miles`
- `fuel_needed_gallons`
- `estimated_cost`
- `vehicle`
- `route_states`
- `fuel_stops`
- `route` GeoJSON

## Notes For The Assessment

The request path uses three external OpenRouteService calls: geocode start, geocode destination, and fetch the route. Fuel optimization then runs locally against PostgreSQL fuel-price data.

When a station has real latitude/longitude, the response marks `coordinate_source` as `station`. If a station has not been geocoded yet, the API still returns a usable map marker on the route and marks it as `route_estimate`.

## Tests

```bash
python manage.py test
```
