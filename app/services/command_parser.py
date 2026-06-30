"""Parseur de commandes par expressions regulieres (dispatch V0, sans LLM).

En V0, ce n'est PAS un LLM qui choisit l'outil : la question doit contenir
explicitement le nom de l'outil et ses parametres. Ce module traduit la
question en une :class:`Command` (outil + parametres normalises).

Grammaire supportee
--------------------
- ``plan from <origine> to <destination> stops <c1,c2> detour <minutes>``
- ``route from <origine> to <destination>``
- ``places <categorie> near <lieu>``
- ``geocode <lieu>``

Les segments ``stops`` et ``detour`` de ``plan`` sont optionnels.

En V1, ce parseur sera remplace (ou precede) par un LLM qui produira la meme
:class:`Command`. Le reste du systeme ne changera pas.
"""

from __future__ import annotations

import re

from app.schemas.navigation import Command, POICategory, ToolName
from app.services.errors import CommandParseError

# Detour par defaut (minutes) si l'utilisateur ne le precise pas.
DEFAULT_MAX_DETOUR_MINUTES = 20

# Synonymes acceptes (FR/EN) -> categorie canonique.
CATEGORY_SYNONYMS: dict[str, POICategory] = {
    "gas_station": POICategory.GAS_STATION,
    "gas": POICategory.GAS_STATION,
    "fuel": POICategory.GAS_STATION,
    "essence": POICategory.GAS_STATION,
    "carburant": POICategory.GAS_STATION,
    "station": POICategory.GAS_STATION,
    "station-service": POICategory.GAS_STATION,
    "restaurant": POICategory.RESTAURANT,
    "resto": POICategory.RESTAURANT,
    "cafe": POICategory.CAFE,
    "café": POICategory.CAFE,
    "coffee": POICategory.CAFE,
    "hotel": POICategory.HOTEL,
    "hôtel": POICategory.HOTEL,
    "parking": POICategory.PARKING,
}

_PLAN_RE = re.compile(
    r"^\s*plan\s+from\s+(?P<origin>.+?)\s+to\s+(?P<destination>.+?)"
    r"(?:\s+stops\s+(?P<stops>[\w,\-\s]+?))?"
    r"(?:\s+detour\s+(?P<detour>\d+))?\s*$",
    re.IGNORECASE,
)
_ROUTE_RE = re.compile(
    r"^\s*route\s+from\s+(?P<origin>.+?)\s+to\s+(?P<destination>.+?)\s*$",
    re.IGNORECASE,
)
_PLACES_RE = re.compile(
    r"^\s*places\s+(?P<category>[\w\-]+)\s+near\s+(?P<place>.+?)\s*$",
    re.IGNORECASE,
)
_GEOCODE_RE = re.compile(r"^\s*geocode\s+(?P<place>.+?)\s*$", re.IGNORECASE)


def normalize_category(token: str) -> POICategory:
    """Convertit un mot en :class:`POICategory`, ou leve une erreur."""

    key = token.strip().lower()
    if key in CATEGORY_SYNONYMS:
        return CATEGORY_SYNONYMS[key]
    raise CommandParseError(
        f"Categorie inconnue: '{token}'. Valeurs supportees: "
        f"{', '.join(sorted({c.value for c in POICategory}))}."
    )


def parse_categories(raw: str) -> list[POICategory]:
    """Parse une liste de categories separees par virgules/espaces."""

    tokens = [t for t in re.split(r"[,\s]+", raw.strip()) if t]
    categories: list[POICategory] = []
    for token in tokens:
        category = normalize_category(token)
        if category not in categories:
            categories.append(category)
    return categories


def parse_command(question: str) -> Command:
    """Traduit une question en :class:`Command`.

    Les outils sont essayes par ordre de specificite. La premiere expression
    qui correspond gagne. Aucune correspondance => :class:`CommandParseError`.
    """

    text = (question or "").strip()
    if not text:
        raise CommandParseError("Question vide.")

    plan_match = _PLAN_RE.match(text)
    if plan_match:
        stops = plan_match.group("stops")
        detour = plan_match.group("detour")
        return Command(
            tool=ToolName.PLAN,
            params={
                "origin": plan_match.group("origin").strip(),
                "destination": plan_match.group("destination").strip(),
                "categories": parse_categories(stops) if stops else [],
                "max_detour_minutes": int(detour) if detour else DEFAULT_MAX_DETOUR_MINUTES,
            },
        )

    route_match = _ROUTE_RE.match(text)
    if route_match:
        return Command(
            tool=ToolName.ROUTE,
            params={
                "origin": route_match.group("origin").strip(),
                "destination": route_match.group("destination").strip(),
            },
        )

    places_match = _PLACES_RE.match(text)
    if places_match:
        return Command(
            tool=ToolName.PLACES,
            params={
                "category": normalize_category(places_match.group("category")),
                "place": places_match.group("place").strip(),
            },
        )

    geocode_match = _GEOCODE_RE.match(text)
    if geocode_match:
        return Command(
            tool=ToolName.GEOCODE,
            params={"place": geocode_match.group("place").strip()},
        )

    raise CommandParseError(
        "Question non reconnue. Syntaxes supportees: "
        "'plan from <O> to <D> stops <c1,c2> detour <min>', "
        "'route from <O> to <D>', "
        "'places <categorie> near <lieu>', "
        "'geocode <lieu>'."
    )
