# Geo Processor Microservice (FastAPI)

A minimal stateless microservice to process geographic coordinates. It accepts a list of latitude/longitude points and returns centroid and bounds.

## Features
- Validates request shape and types; returns clear 400 errors.
- Computes bounds (north/south/east/west) and centroid (simple average).
- Stateless service; any caching should be applied by upstream systems.

## Requirements
- Python 3.10+

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the service

```bash
uvicorn geo_service:app --host 0.0.0.0 --port 8000
```

Health check:

```bash
curl http://localhost:8000/health
```

## API

### POST /process
Process a list of points and return centroid and bounds.

Request body:

```json
{
  "points": [
    { "lat": 40.7128, "lng": -74.006 },
    { "lat": 34.0522, "lng": -118.2437 }
  ]
}
```

Successful response (200):

```json
{
  "centroid": { "lat": 37.3825, "lng": -96.12485 },
  "bounds": {
    "north": 40.7128,
    "south": 34.0522,
    "east": -74.006,
    "west": -118.2437
  }
}
```

### Error handling (400 Bad Request)
The service returns HTTP 400 with a clear message for invalid inputs, for example:
- Missing top-level `points`
- `points` not an array or empty
- Any entry without numeric `lat` and `lng`

Example error response:

```json
{
  "detail": "Field 'points' must be a non-empty array."
}
```

## Notes
- Validation is performed manually to produce precise error messages.
- Uses Python built-ins `min`, `max`, and `sum` for calculations.
- This service is stateless by design.

