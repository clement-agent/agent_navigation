import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertCircle, ChevronDown, Github, Radar, Waypoints } from "lucide-react";
import AuroraBackground from "./components/AuroraBackground";
import CommandBar from "./components/CommandBar";
import MapCanvas from "./components/MapCanvas";
import ResultPanel from "./components/ResultPanel";
import { ApiError, ask } from "./lib/api";
import type { AskResponse } from "./lib/types";

const DEFAULT_QUERY =
  "plan from Paris to Lyon stops gas_station, restaurant detour 20";

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center rounded-3xl border border-dashed border-white/10 bg-white/[0.02] px-6 py-12 text-center">
      <div className="mb-4 grid h-14 w-14 place-items-center rounded-2xl bg-brand-500/10 text-brand-300">
        <Radar className="h-7 w-7" />
      </div>
      <h3 className="font-display text-lg font-semibold text-white">
        Prêt à explorer
      </h3>
      <p className="mt-1 max-w-xs text-sm text-slate-400">
        Décrivez un trajet ou choisissez un exemple. L'itinéraire et les arrêts
        s'affichent instantanément sur la carte.
      </p>
    </div>
  );
}

function ErrorState({ message }: { message: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex items-start gap-3 rounded-2xl border border-rose-400/30 bg-rose-500/10 px-4 py-3.5 text-sm text-rose-200"
    >
      <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" />
      <div>
        <p className="font-semibold text-rose-100">Impossible d'aboutir</p>
        <p className="mt-0.5 text-rose-200/90">{message}</p>
      </div>
    </motion.div>
  );
}

function LoadingSkeleton() {
  return (
    <div className="space-y-3">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className="relative h-16 overflow-hidden rounded-2xl border border-white/10 bg-white/[0.03]"
        >
          <div className="absolute inset-0 -translate-x-full animate-shimmer bg-gradient-to-r from-transparent via-white/[0.06] to-transparent" />
        </div>
      ))}
    </div>
  );
}

export default function App() {
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [data, setData] = useState<AskResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [showRaw, setShowRaw] = useState(false);

  const handleSubmit = async () => {
    const q = query.trim();
    if (!q || loading) return;
    setLoading(true);
    setError(null);
    try {
      const result = await ask(q);
      setData(result);
    } catch (err) {
      const msg =
        err instanceof ApiError ? err.message : "Une erreur inattendue est survenue.";
      setError(msg);
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen">
      <AuroraBackground />

      {/* Header */}
      <header className="mx-auto flex max-w-[1400px] items-center justify-between px-5 py-5 sm:px-8">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 shadow-glow">
            <Waypoints className="h-5 w-5 text-white" />
          </div>
          <div>
            <p className="font-display text-lg font-semibold leading-none tracking-tight text-white">
              AI Navigation
            </p>
            <p className="text-xs text-slate-400">Assistant d'itinéraires · V0</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className="hidden rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-300 sm:inline">
            Regex engine · sans LLM
          </span>
          <a
            href="https://www.openstreetmap.org"
            target="_blank"
            rel="noreferrer"
            className="grid h-9 w-9 place-items-center rounded-lg border border-white/10 bg-white/5 text-slate-300 transition-colors hover:text-white"
            aria-label="OpenStreetMap"
          >
            <Github className="h-4 w-4" />
          </a>
        </div>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-[1400px] px-5 pb-2 pt-4 sm:px-8">
        <motion.h1
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="max-w-3xl font-display text-4xl font-bold leading-[1.05] tracking-tight sm:text-5xl"
        >
          Pilotez vos trajets{" "}
          <span className="gradient-text">d'un simple mot</span>.
        </motion.h1>
        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.08 }}
          className="mt-3 max-w-2xl text-[15px] leading-relaxed text-slate-400"
        >
          Itinéraires et arrêts optimisés sur une carte immersive, propulsés par
          les données ouvertes d'OpenStreetMap. Décrivez votre besoin, la carte
          fait le reste.
        </motion.p>
      </section>

      {/* Main grid */}
      <main className="mx-auto grid max-w-[1400px] gap-5 px-5 pb-10 pt-6 sm:px-8 lg:grid-cols-[minmax(0,440px)_1fr]">
        {/* Left column */}
        <div className="flex flex-col gap-5">
          <CommandBar
            value={query}
            onChange={setQuery}
            onSubmit={handleSubmit}
            loading={loading}
          />

          <div className="glass-strong min-h-[220px] rounded-3xl p-5 shadow-card sm:p-6">
            <AnimatePresence mode="wait">
              {loading ? (
                <motion.div key="loading" exit={{ opacity: 0 }}>
                  <LoadingSkeleton />
                </motion.div>
              ) : error ? (
                <ErrorState key="error" message={error} />
              ) : data ? (
                <ResultPanel key="result" data={data} />
              ) : (
                <motion.div key="empty" exit={{ opacity: 0 }}>
                  <EmptyState />
                </motion.div>
              )}
            </AnimatePresence>

            {data && !loading && (
              <div className="mt-5 border-t border-white/10 pt-4">
                <button
                  onClick={() => setShowRaw((s) => !s)}
                  className="flex w-full items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-400 transition-colors hover:text-slate-200"
                >
                  Réponse JSON brute
                  <ChevronDown
                    className={`h-4 w-4 transition-transform ${showRaw ? "rotate-180" : ""}`}
                  />
                </button>
                <AnimatePresence>
                  {showRaw && (
                    <motion.pre
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="mt-3 max-h-72 overflow-auto rounded-xl bg-black/40 p-3 font-mono text-[11px] leading-relaxed text-slate-300"
                    >
                      {JSON.stringify(data, null, 2)}
                    </motion.pre>
                  )}
                </AnimatePresence>
              </div>
            )}
          </div>
        </div>

        {/* Map column */}
        <div className="relative min-h-[420px] overflow-hidden rounded-3xl border border-white/10 shadow-card lg:min-h-[640px]">
          <MapCanvas data={data} />
          {/* Légende flottante */}
          <div className="pointer-events-none absolute bottom-4 left-4 z-[500] flex flex-col gap-1.5 rounded-2xl border border-white/10 bg-ink-950/70 px-3.5 py-2.5 text-xs backdrop-blur-xl">
            <div className="flex items-center gap-2 text-slate-300">
              <span className="h-1 w-6 rounded-full bg-brand-400" /> Itinéraire direct
            </div>
            <div className="flex items-center gap-2 text-slate-300">
              <span className="h-1 w-6 rounded-full bg-accent-400" /> Avec détour
            </div>
          </div>
        </div>
      </main>

      <footer className="mx-auto max-w-[1400px] px-5 pb-8 text-center text-xs text-slate-500 sm:px-8">
        Données ©{" "}
        <a href="https://www.openstreetmap.org/copyright" className="underline hover:text-slate-300">
          OpenStreetMap
        </a>{" "}
        · Itinéraires OSRM · POI Overpass · Tuiles CARTO
      </footer>
    </div>
  );
}
