"""Utilitaires geometriques purs (sans dependance reseau).

Ces fonctions servent au planner pour estimer des proximites et echantillonner
l'itineraire de base sans multiplier les appels reseau couteux.
"""

from __future__ import annotations

from math import asin, cos, radians, sin, sqrt

from app.schemas.navigation import GeoPoint

EARTH_RADIUS_KM = 6371.0088


def haversine_km(a: GeoPoint, b: GeoPoint) -> float:
    """Distance orthodromique (en km) entre deux points via la formule de haversine."""

    lat1, lon1, lat2, lon2 = map(radians, (a.lat, a.lon, b.lat, b.lon))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(h))


def sample_points(points: list[GeoPoint], fractions: tuple[float, ...]) -> list[GeoPoint]:
    """Echantillonne quelques points le long d'une polyligne.

    On ne parcourt pas toute la geometrie (potentiellement des milliers de
    points) : on prend ceux situes aux fractions demandees (ex: 0.25, 0.5,
    0.75) pour y chercher des POI proches.
    """

    if not points:
        return []
    last_index = len(points) - 1
    sampled: list[GeoPoint] = []
    seen: set[int] = set()
    for fraction in fractions:
        clamped = min(max(fraction, 0.0), 1.0)
        index = round(clamped * last_index)
        if index not in seen:
            seen.add(index)
            sampled.append(points[index])
    return sampled


def nearest_point_index(point: GeoPoint, polyline: list[GeoPoint]) -> int:
    """Indice du point de ``polyline`` le plus proche de ``point``.

    Utilise pour ordonner les arrets selon leur progression le long de la route.
    """

    best_index = 0
    best_distance = float("inf")
    for index, candidate in enumerate(polyline):
        distance = haversine_km(point, candidate)
        if distance < best_distance:
            best_distance = distance
            best_index = index
    return best_index


def min_distance_to_polyline_km(point: GeoPoint, polyline: list[GeoPoint]) -> float:
    """Distance minimale (km) entre un point et les sommets d'une polyligne."""

    if not polyline:
        return float("inf")
    return min(haversine_km(point, vertex) for vertex in polyline)
