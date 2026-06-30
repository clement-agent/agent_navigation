"""Tests des utilitaires geometriques purs."""

from __future__ import annotations

import pytest

from app.core.geo import (
    haversine_km,
    min_distance_to_polyline_km,
    nearest_point_index,
    sample_points,
)
from app.schemas.navigation import GeoPoint

PARIS = GeoPoint(lat=48.8566, lon=2.3522)
LYON = GeoPoint(lat=45.7640, lon=4.8357)


def test_haversine_zero_distance():
    assert haversine_km(PARIS, PARIS) == pytest.approx(0.0, abs=1e-9)


def test_haversine_paris_lyon_known_distance():
    # La distance a vol d'oiseau Paris-Lyon est d'environ 392 km.
    assert haversine_km(PARIS, LYON) == pytest.approx(392, abs=15)


def test_sample_points_empty():
    assert sample_points([], (0.5,)) == []


def test_sample_points_dedup_indices():
    points = [GeoPoint(lat=0, lon=i) for i in range(5)]
    sampled = sample_points(points, (0.0, 0.0, 1.0))
    # 0.0 deux fois -> dedoublonne ; on garde le premier et le dernier.
    assert sampled == [points[0], points[4]]


def test_sample_points_clamps_out_of_range():
    points = [GeoPoint(lat=0, lon=i) for i in range(3)]
    sampled = sample_points(points, (-1.0, 2.0))
    assert sampled == [points[0], points[2]]


def test_nearest_point_index():
    polyline = [GeoPoint(lat=0, lon=0), GeoPoint(lat=0, lon=1), GeoPoint(lat=0, lon=2)]
    target = GeoPoint(lat=0, lon=1.9)
    assert nearest_point_index(target, polyline) == 2


def test_min_distance_to_polyline_empty_is_inf():
    assert min_distance_to_polyline_km(PARIS, []) == float("inf")


def test_min_distance_to_polyline_picks_closest_vertex():
    polyline = [PARIS, LYON]
    assert min_distance_to_polyline_km(PARIS, polyline) == pytest.approx(0.0, abs=1e-9)
