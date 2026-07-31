import L from "leaflet";

/** Marqueur "pin" premium en divIcon, coloré selon le contexte. */
export function pinIcon(color: string, emoji: string): L.DivIcon {
  return L.divIcon({
    className: "",
    html: `<div class="marker-pin" style="background:${color}"><span style="font-size:14px;line-height:1">${emoji}</span></div>`,
    iconSize: [34, 34],
    iconAnchor: [17, 34],
    popupAnchor: [0, -32],
  });
}

/** Petit repère circulaire (départ / arrivée). */
export function endpointIcon(color: string, glyph: string): L.DivIcon {
  return L.divIcon({
    className: "",
    html: `<div style="display:grid;place-items:center;width:30px;height:30px;border-radius:9999px;background:${color};border:2px solid rgba(255,255,255,0.9);box-shadow:0 8px 20px -6px rgba(0,0,0,0.7);color:#fff;font-weight:700;font-size:13px">${glyph}</div>`,
    iconSize: [30, 30],
    iconAnchor: [15, 15],
    popupAnchor: [0, -18],
  });
}
