from typing import Any, Dict, List, Tuple

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import JSONResponse


app = FastAPI(title="Geo Processor", version="1.0.0")


def _is_number(value: Any) -> bool:
	"""Return True if value is an int or float but not a boolean."""
	return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_points_payload(payload: Dict[str, Any]) -> List[Dict[str, float]]:
	"""Validate the incoming payload and return a normalized list of points.

	Validation rules (raise HTTPException 400 on failure):
	- Top-level key 'points' must exist
	- 'points' must be a non-empty array
	- Each entry must be an object with numeric 'lat' and 'lng'
	"""
	if not isinstance(payload, dict):
		raise HTTPException(status_code=400, detail="Request body must be a JSON object.")

	if "points" not in payload:
		raise HTTPException(status_code=400, detail="Missing required field: 'points'.")

	points = payload["points"]
	if not isinstance(points, list):
		raise HTTPException(status_code=400, detail="Field 'points' must be an array.")

	if len(points) == 0:
		raise HTTPException(status_code=400, detail="Field 'points' must be a non-empty array.")

	normalized: List[Dict[str, float]] = []
	for idx, entry in enumerate(points):
		if not isinstance(entry, dict):
			raise HTTPException(status_code=400, detail=f"points[{idx}] must be an object with 'lat' and 'lng'.")

		if "lat" not in entry or "lng" not in entry:
			raise HTTPException(status_code=400, detail=f"points[{idx}] missing 'lat' and/or 'lng'.")

		lat = entry["lat"]
		lng = entry["lng"]

		if not _is_number(lat) or not _is_number(lng):
			raise HTTPException(status_code=400, detail=f"points[{idx}].lat and points[{idx}].lng must be numbers.")

		normalized.append({"lat": float(lat), "lng": float(lng)})

	return normalized


def _compute_bounds(points: List[Dict[str, float]]) -> Dict[str, float]:
	"""Compute north/south/east/west bounds from a list of points."""
	lats = [p["lat"] for p in points]
	lngs = [p["lng"] for p in points]
	return {
		"north": max(lats),
		"south": min(lats),
		"east": max(lngs),
		"west": min(lngs),
	}


def _compute_centroid(points: List[Dict[str, float]]) -> Tuple[float, float]:
	"""Compute the simple average centroid of the given points."""
	count = len(points)
	centroid_lat = sum(p["lat"] for p in points) / count
	centroid_lng = sum(p["lng"] for p in points) / count
	return centroid_lat, centroid_lng


@app.post("/process")
def process_points(payload: Dict[str, Any] = Body(...)) -> JSONResponse:
	"""Process a list of latitude/longitude points.

	Request body schema:
	{
	  "points": [
	    { "lat": number, "lng": number },
	    ...
	  ]
	}

	Error responses (400 Bad Request):
	- Missing or invalid 'points' (not array, empty)
	- Any entry without numeric 'lat'/'lng'

	Returns 200 with centroid and bounds for valid input.
	"""
	points = _validate_points_payload(payload)
	bounds = _compute_bounds(points)
	centroid_lat, centroid_lng = _compute_centroid(points)
	return JSONResponse(
		status_code=200,
		content={
			"centroid": {"lat": centroid_lat, "lng": centroid_lng},
			"bounds": bounds,
		},
	)


@app.get("/health")
def health() -> Dict[str, str]:
	"""Simple health check endpoint."""
	return {"status": "ok"}


