import type { POICategory, ToolName } from "./types";

export interface CategoryMeta {
  label: string;
  emoji: string;
  color: string; // hex pour marqueurs Leaflet
}

export const CATEGORY_META: Record<POICategory, CategoryMeta> = {
  gas_station: { label: "Station-service", emoji: "⛽", color: "#f97316" },
  restaurant: { label: "Restaurant", emoji: "🍽️", color: "#ef4444" },
  cafe: { label: "Café", emoji: "☕", color: "#d97706" },
  hotel: { label: "Hôtel", emoji: "🏨", color: "#a855f7" },
  parking: { label: "Parking", emoji: "🅿️", color: "#38bdf8" },
};

export function categoryLabel(cat: POICategory): string {
  return CATEGORY_META[cat]?.label ?? cat;
}

export interface ToolMeta {
  label: string;
  tagline: string;
}

export const TOOL_META: Record<ToolName, ToolMeta> = {
  plan: { label: "Plan", tagline: "Itinéraire + arrêts optimisés" },
  route: { label: "Itinéraire", tagline: "Trajet direct A → B" },
  places: { label: "Lieux", tagline: "Points d'intérêt à proximité" },
  geocode: { label: "Géocodage", tagline: "Localiser une adresse" },
};

export interface Example {
  tool: ToolName;
  label: string;
  query: string;
}

export const EXAMPLES: Example[] = [
  {
    tool: "plan",
    label: "Trajet + arrêts",
    query: "plan from Paris to Lyon stops gas_station, restaurant detour 20",
  },
  {
    tool: "route",
    label: "Itinéraire",
    query: "route from Lille to Strasbourg",
  },
  {
    tool: "places",
    label: "Lieux",
    query: "places restaurant near Dijon",
  },
  {
    tool: "geocode",
    label: "Géocodage",
    query: "geocode Bordeaux",
  },
];

export const NUM = (n: number, digits = 1): string =>
  Number.isFinite(n) ? Number(n).toFixed(digits) : "—";

/** Raccourcit un libellé Nominatim ("Paris, Île-de-France, France" -> "Paris"). */
export const shortLabel = (label: string): string =>
  label?.split(",")[0]?.trim() ?? label;
