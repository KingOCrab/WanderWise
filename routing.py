"""Geographic distance and heuristic multi-stop route optimization."""
from math import radians, sin, cos, asin, sqrt

EARTH_RADIUS_KM = 6371.0088


def haversine(a, b):
    lat1, lon1 = radians(float(a["latitude"])), radians(float(a["longitude"]))
    lat2, lon2 = radians(float(b["latitude"])), radians(float(b["longitude"]))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(h))


def estimate_minutes(distance_km, transport="Walking"):
    # Approximate average speeds; actual travel times vary with roads, traffic and terrain.
    speed = {"Walking": 4.5, "Cycling": 15.0, "Driving": 30.0}.get(transport, 4.5)
    return max(1, round((distance_km / speed) * 60))


def route_length(route):
    return sum(haversine(route[i], route[i + 1]) for i in range(len(route) - 1))


def optimize_route(destinations, transport="Walking"):
    """Nearest-neighbour route followed by a 2-opt improvement pass; O(n^2) time."""
    remaining = list(destinations)
    if len(remaining) < 2:
        return remaining
    ordered = [remaining.pop(0)]
    while remaining:
        current = ordered[-1]
        nearest = min(remaining, key=lambda item: haversine(current, item))
        ordered.append(nearest)
        remaining.remove(nearest)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(ordered) - 2):
            for j in range(i + 1, len(ordered)):
                before = haversine(ordered[i - 1], ordered[i]) + haversine(ordered[j], ordered[(j + 1) % len(ordered)]) if j + 1 < len(ordered) else haversine(ordered[i - 1], ordered[i])
                after = haversine(ordered[i - 1], ordered[j]) + (haversine(ordered[i], ordered[j + 1]) if j + 1 < len(ordered) else 0)
                if after + 1e-9 < before:
                    ordered[i:j + 1] = reversed(ordered[i:j + 1])
                    improved = True
    legs = []
    total_distance = 0.0
    total_minutes = 0
    for index in range(1, len(ordered)):
        distance = haversine(ordered[index - 1], ordered[index])
        minutes = estimate_minutes(distance, transport)
        legs.append({"distance_km": distance, "minutes": minutes})
        total_distance += distance
        total_minutes += minutes
    return {"stops": ordered, "legs": legs, "distance_km": total_distance, "travel_minutes": total_minutes,
            "visit_minutes": sum(int(d["visit_minutes"]) for d in ordered),
            "total_minutes": total_minutes + sum(int(d["visit_minutes"]) for d in ordered), "transport": transport}
