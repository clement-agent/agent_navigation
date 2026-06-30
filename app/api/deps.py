"""Cablage des dependances FastAPI (injection de dependances).

Un unique :class:`httpx.AsyncClient` partage est cree au demarrage de l'app
(voir le lifespan dans ``app.main``) et reutilise par tous les services. La
fonction :func:`get_dispatcher` assemble les adaptateurs concrets (OSM) et le
planner, puis fournit un :class:`ToolDispatcher` pret a l'emploi.

Pour les tests, on surcharge simplement :func:`get_dispatcher` avec un
dispatcher base sur des faux services (aucun appel reseau).
"""

from __future__ import annotations

import httpx
from fastapi import Request

from app.services.dispatcher import ToolDispatcher
from app.services.geocoding import NominatimGeocodingService
from app.services.places import OverpassPlacesService
from app.services.planner import NavigationPlanner
from app.services.routing import OSRMRoutingService


def get_http_client(request: Request) -> httpx.AsyncClient:
    """Recupere le client HTTP partage stocke dans l'etat de l'application."""

    return request.app.state.http_client


def build_dispatcher(client: httpx.AsyncClient) -> ToolDispatcher:
    """Assemble le dispatcher a partir des adaptateurs OSM concrets."""

    geocoding = NominatimGeocodingService(client)
    routing = OSRMRoutingService(client)
    places = OverpassPlacesService(client)
    planner = NavigationPlanner(geocoding, routing, places)
    return ToolDispatcher(geocoding, routing, places, planner)


def get_dispatcher(request: Request) -> ToolDispatcher:
    """Dependance FastAPI : fournit un dispatcher pour la requete courante."""

    return build_dispatcher(get_http_client(request))
