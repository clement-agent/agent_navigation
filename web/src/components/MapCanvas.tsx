import { useEffect, useMemo } from "react";
import {
  MapContainer,
  Marker,
  Polyline,
  Popup,
  TileLayer,
  useMap,
} from "react-leaflet";
import L from "leaflet";
import type { AskResponse, GeoPoint } from "../lib/types";
import { CATEGORY_META, categoryLabel, NUM } from "../lib/meta";
import { endpointIcon, pinIcon } from "../lib/mapIcons";

const FRANCE_CENTER: [number, number] = [46.6, 2.5];
const toLatLng = (p: GeoPoint): [number, number] => [p.lat, p.lon];

/** Recentre la carte en douceur sur l'ensemble des géométries affichées. */
function FitBounds({ data }: { data: AskResponse | null }) {
  const map = useMap();

  const bounds = useMemo(() => {
    if (!data) return null;
    const pts: [number, number][] = [];
    const push = (p?: GeoPoint | null) => p && pts.push(toLatLng(p));

    if (data.geocode) push(data.geocode.location);
    if (data.route) {
      push(data.route.origin.location);
      push(data.route.destination.location);
      data.route.route.points.forEach(push);
    }
    if (data.places) {
      push(data.places.near.location);
      data.places.items.forEach((i) => push(i.location));
    }
    if (data.plan) {
      push(data.plan.origin.location);
      push(data.plan.destination.location);
      data.plan.base_route.points.forEach(push);
      data.plan.detour_route?.points.forEach(push);
      data.plan.selected.forEach((c) => push(c.poi.location));
    }
    return pts.length ? L.latLngBounds(pts) : null;
  }, [data]);

  useEffect(() => {
    if (!bounds) return;
    if (bounds.getNorthEast().equals(bounds.getSouthWest())) {
      map.flyTo(bounds.getCenter(), 12, { duration: 1.1 });
    } else {
      map.flyToBounds(bounds, { padding: [60, 60], duration: 1.1 });
    }
  }, [bounds, map]);

  return null;
}

function RouteLine({
  points,
  color,
  glow,
  flow = false,
}: {
  points: GeoPoint[];
  color: string;
  glow: string;
  flow?: boolean;
}) {
  if (points.length < 2) return null;
  const latlngs = points.map(toLatLng);
  return (
    <>
      {/* halo */}
      <Polyline positions={latlngs} pathOptions={{ color: glow, weight: 12, opacity: 0.18 }} />
      <Polyline positions={latlngs} pathOptions={{ color, weight: 4.5, opacity: 0.95 }} />
      {flow && (
        <Polyline
          positions={latlngs}
          pathOptions={{ color: "#ffffff", weight: 2, opacity: 0.9, className: "route-flow" }}
        />
      )}
    </>
  );
}

function ResultLayers({ data }: { data: AskResponse }) {
  if (data.geocode) {
    const g = data.geocode;
    return (
      <Marker position={toLatLng(g.location)} icon={endpointIcon("#38bdf8", "◎")}>
        <Popup>
          <strong>{g.label}</strong>
          <br />
          {NUM(g.location.lat, 4)}, {NUM(g.location.lon, 4)}
        </Popup>
      </Marker>
    );
  }

  if (data.route) {
    const r = data.route;
    return (
      <>
        <RouteLine points={r.route.points} color="#38bdf8" glow="#38bdf8" flow />
        <Marker position={toLatLng(r.origin.location)} icon={endpointIcon("#22c55e", "A")}>
          <Popup>Départ · {r.origin.label}</Popup>
        </Marker>
        <Marker position={toLatLng(r.destination.location)} icon={endpointIcon("#f43f5e", "B")}>
          <Popup>Arrivée · {r.destination.label}</Popup>
        </Marker>
      </>
    );
  }

  if (data.places) {
    const p = data.places;
    const meta = CATEGORY_META[p.category];
    return (
      <>
        <Marker position={toLatLng(p.near.location)} icon={endpointIcon("#38bdf8", "◎")}>
          <Popup>Centre · {p.near.label}</Popup>
        </Marker>
        {p.items.map((poi, i) => (
          <Marker key={i} position={toLatLng(poi.location)} icon={pinIcon(meta.color, meta.emoji)}>
            <Popup>
              <strong>{poi.name}</strong>
              <br />
              {categoryLabel(poi.category)}
            </Popup>
          </Marker>
        ))}
      </>
    );
  }

  if (data.plan) {
    const plan = data.plan;
    return (
      <>
        <RouteLine points={plan.base_route.points} color="#38bdf8" glow="#38bdf8" flow={!plan.detour_route} />
        {plan.detour_route && (
          <RouteLine points={plan.detour_route.points} color="#c084fc" glow="#a855f7" flow />
        )}
        <Marker position={toLatLng(plan.origin.location)} icon={endpointIcon("#22c55e", "A")}>
          <Popup>Départ · {plan.origin.label}</Popup>
        </Marker>
        <Marker position={toLatLng(plan.destination.location)} icon={endpointIcon("#f43f5e", "B")}>
          <Popup>Arrivée · {plan.destination.label}</Popup>
        </Marker>
        {plan.selected.map((c, i) => {
          const meta = CATEGORY_META[c.poi.category];
          return (
            <Marker key={i} position={toLatLng(c.poi.location)} icon={pinIcon(meta.color, meta.emoji)}>
              <Popup>
                <strong>{c.poi.name}</strong>
                <br />
                {categoryLabel(c.poi.category)} · +{NUM(c.detour_minutes)} min
              </Popup>
            </Marker>
          );
        })}
      </>
    );
  }

  return null;
}

export default function MapCanvas({ data }: { data: AskResponse | null }) {
  return (
    <MapContainer
      center={FRANCE_CENTER}
      zoom={6}
      zoomControl={true}
      className="h-full w-full"
      preferCanvas
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/">CARTO</a>'
        maxZoom={20}
        subdomains="abcd"
      />
      {data && <ResultLayers data={data} />}
      <FitBounds data={data} />
    </MapContainer>
  );
}
