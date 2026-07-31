// Types miroir du contrat backend (app/schemas/navigation.py).
// Un seul des champs résultat est renseigné selon `tool`.

export type ToolName = "geocode" | "route" | "places" | "plan";

export type POICategory =
  | "gas_station"
  | "restaurant"
  | "cafe"
  | "hotel"
  | "parking";

export interface GeoPoint {
  lat: number;
  lon: number;
}

export interface RouteGeometry {
  points: GeoPoint[];
  distance_km: number;
  duration_minutes: number;
}

export interface POI {
  name: string;
  category: POICategory;
  location: GeoPoint;
}

export interface POICandidate {
  poi: POI;
  detour_minutes: number;
  detour_km: number;
}

export interface GeocodeResult {
  query: string;
  location: GeoPoint;
  label: string;
}

export interface RouteResult {
  origin: GeocodeResult;
  destination: GeocodeResult;
  route: RouteGeometry;
}

export interface PlacesResult {
  category: POICategory;
  near: GeocodeResult;
  items: POI[];
}

export interface PlanResult {
  origin: GeocodeResult;
  destination: GeocodeResult;
  base_route: RouteGeometry;
  detour_route: RouteGeometry | null;
  selected: POICandidate[];
  candidates: POICandidate[];
  max_detour_minutes: number;
  total_detour_minutes: number;
  within_budget: boolean;
}

export interface AskResponse {
  tool: ToolName;
  parameters: Record<string, unknown>;
  geocode?: GeocodeResult | null;
  route?: RouteResult | null;
  places?: PlacesResult | null;
  plan?: PlanResult | null;
  message?: string | null;
}
