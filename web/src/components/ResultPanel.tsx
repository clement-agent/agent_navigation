import { motion } from "framer-motion";
import {
  AlertTriangle,
  Clock,
  Compass,
  Flag,
  MapPin,
  Navigation,
  Route as RouteIcon,
  Ruler,
} from "lucide-react";
import type { AskResponse } from "../lib/types";
import {
  CATEGORY_META,
  categoryLabel,
  NUM,
  shortLabel,
  TOOL_META,
} from "../lib/meta";

function Stat({
  icon,
  label,
  value,
  accent = "brand",
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  accent?: "brand" | "accent" | "ember" | "emerald";
}) {
  const ring = {
    brand: "text-brand-300",
    accent: "text-accent-400",
    ember: "text-ember-400",
    emerald: "text-emerald-400",
  }[accent];
  return (
    <div className="stat-card">
      <div className={`mb-1 flex items-center gap-1.5 text-[11px] uppercase tracking-wider text-slate-400`}>
        <span className={ring}>{icon}</span>
        {label}
      </div>
      <div className="font-display text-xl font-semibold text-white">{value}</div>
    </div>
  );
}

function ToolBadge({ tool }: { tool: AskResponse["tool"] }) {
  const meta = TOOL_META[tool];
  return (
    <div className="inline-flex items-center gap-2 rounded-full border border-brand-400/30 bg-brand-400/10 px-3 py-1">
      <Compass className="h-3.5 w-3.5 text-brand-300" />
      <span className="text-xs font-semibold text-brand-200">{meta.label}</span>
      <span className="text-xs text-slate-400">· {meta.tagline}</span>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h3 className="mb-2 text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">
        {title}
      </h3>
      {children}
    </div>
  );
}

export default function ResultPanel({ data }: { data: AskResponse }) {
  return (
    <motion.div
      key={JSON.stringify(data.parameters) + data.tool}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="space-y-5"
    >
      <ToolBadge tool={data.tool} />

      {data.message && (
        <div className="flex items-start gap-2 rounded-2xl border border-amber-400/30 bg-amber-400/10 px-4 py-3 text-sm text-amber-200">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{data.message}</span>
        </div>
      )}

      {data.geocode && (
        <Section title="Localisation">
          <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
            <div className="flex items-center gap-2 text-white">
              <MapPin className="h-4 w-4 text-brand-300" />
              <span className="font-semibold">{data.geocode.label}</span>
            </div>
            <p className="mt-2 font-mono text-sm text-slate-400">
              {NUM(data.geocode.location.lat, 5)}, {NUM(data.geocode.location.lon, 5)}
            </p>
          </div>
        </Section>
      )}

      {data.route && (
        <>
          <div className="flex items-center gap-2 text-white">
            <span className="rounded-lg bg-emerald-400/15 px-2 py-1 text-xs font-semibold text-emerald-300">
              {shortLabel(data.route.origin.label)}
            </span>
            <Navigation className="h-4 w-4 text-slate-500" />
            <span className="rounded-lg bg-rose-400/15 px-2 py-1 text-xs font-semibold text-rose-300">
              {shortLabel(data.route.destination.label)}
            </span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Stat icon={<Ruler className="h-3.5 w-3.5" />} label="Distance" value={`${NUM(data.route.route.distance_km)} km`} />
            <Stat icon={<Clock className="h-3.5 w-3.5" />} label="Durée" value={`${NUM(data.route.route.duration_minutes)} min`} accent="accent" />
          </div>
        </>
      )}

      {data.places && (
        <Section title={`${categoryLabel(data.places.category)} · près de ${shortLabel(data.places.near.label)}`}>
          <ul className="space-y-2">
            {data.places.items.length === 0 && (
              <li className="text-sm text-slate-400">Aucun lieu trouvé à proximité.</li>
            )}
            {data.places.items.map((poi, i) => (
              <li
                key={i}
                className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5"
              >
                <span
                  className="grid h-8 w-8 place-items-center rounded-lg text-sm"
                  style={{ background: `${CATEGORY_META[data.places!.category].color}22` }}
                >
                  {CATEGORY_META[data.places!.category].emoji}
                </span>
                <span className="text-sm text-slate-100">{poi.name}</span>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {data.plan && (
        <>
          <div className="flex items-center gap-2 text-white">
            <span className="rounded-lg bg-emerald-400/15 px-2 py-1 text-xs font-semibold text-emerald-300">
              {shortLabel(data.plan.origin.label)}
            </span>
            <RouteIcon className="h-4 w-4 text-slate-500" />
            <span className="rounded-lg bg-rose-400/15 px-2 py-1 text-xs font-semibold text-rose-300">
              {shortLabel(data.plan.destination.label)}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Stat icon={<Ruler className="h-3.5 w-3.5" />} label="Direct" value={`${NUM(data.plan.base_route.distance_km)} km`} />
            <Stat icon={<Clock className="h-3.5 w-3.5" />} label="Direct" value={`${NUM(data.plan.base_route.duration_minutes)} min`} />
            {data.plan.detour_route && (
              <>
                <Stat icon={<Ruler className="h-3.5 w-3.5" />} label="Avec détour" value={`${NUM(data.plan.detour_route.distance_km)} km`} accent="accent" />
                <Stat icon={<Clock className="h-3.5 w-3.5" />} label="Avec détour" value={`${NUM(data.plan.detour_route.duration_minutes)} min`} accent="accent" />
              </>
            )}
          </div>

          <div className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm">
            <span className="text-slate-300">Détour total</span>
            <span className={data.plan.within_budget ? "font-semibold text-emerald-300" : "font-semibold text-amber-300"}>
              +{NUM(data.plan.total_detour_minutes)} min
              <span className="ml-1 text-slate-500">/ budget {NUM(data.plan.max_detour_minutes)} min</span>
            </span>
          </div>

          <Section title={`Arrêts sélectionnés (${data.plan.selected.length})`}>
            <ul className="space-y-2">
              {data.plan.selected.length === 0 && (
                <li className="text-sm text-slate-400">Aucun arrêt retenu dans le budget.</li>
              )}
              {data.plan.selected.map((c, i) => {
                const meta = CATEGORY_META[c.poi.category];
                return (
                  <li
                    key={i}
                    className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5"
                  >
                    <span
                      className="grid h-8 w-8 place-items-center rounded-lg text-sm"
                      style={{ background: `${meta.color}22` }}
                    >
                      {meta.emoji}
                    </span>
                    <div className="min-w-0 flex-1">
                      <div className="truncate text-sm text-slate-100">{c.poi.name}</div>
                      <div className="text-xs text-slate-500">{categoryLabel(c.poi.category)}</div>
                    </div>
                    <span className="flex items-center gap-1 whitespace-nowrap rounded-lg bg-accent-500/15 px-2 py-1 text-xs font-semibold text-accent-400">
                      <Flag className="h-3 w-3" />
                      +{NUM(c.detour_minutes)} min
                    </span>
                  </li>
                );
              })}
            </ul>
          </Section>
        </>
      )}
    </motion.div>
  );
}
