"""Exceptions metier du domaine navigation.

Elles sont mappees vers des codes HTTP par les gestionnaires d'exceptions de
``app.main`` :
- :class:`CommandParseError` -> 400 (la question est mal formee) ;
- :class:`ExternalServiceError` (et filles) -> 502 (souci cote API tierce).
"""

from __future__ import annotations


class NavigationError(Exception):
    """Classe de base des erreurs metier."""


class CommandParseError(NavigationError):
    """La question ne correspond a aucune commande connue."""


class ExternalServiceError(NavigationError):
    """Echec d'un service externe (geocodage, routage, POI)."""


class GeocodingError(ExternalServiceError):
    """Le geocodage n'a renvoye aucun resultat exploitable."""


class RoutingError(ExternalServiceError):
    """Le calcul d'itineraire a echoue."""


class PlacesError(ExternalServiceError):
    """La recherche de POI a echoue."""
