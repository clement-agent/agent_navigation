import { motion } from "framer-motion";
import { CornerDownLeft, Loader2, Sparkles } from "lucide-react";
import { EXAMPLES } from "../lib/meta";

interface Props {
  value: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  loading: boolean;
}

export default function CommandBar({ value, onChange, onSubmit, loading }: Props) {
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      onSubmit();
    }
  };

  return (
    <div className="glass-strong rounded-3xl p-5 shadow-card sm:p-6">
      <div className="mb-3 flex items-center gap-2 text-brand-300">
        <Sparkles className="h-4 w-4" />
        <span className="text-xs font-semibold uppercase tracking-[0.2em]">
          Console de navigation
        </span>
      </div>

      <div className="group relative rounded-2xl border border-white/10 bg-ink-950/60 focus-within:border-brand-400/60 focus-within:shadow-glow transition-all">
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={3}
          spellCheck={false}
          placeholder="plan from Paris to Lyon stops gas_station, restaurant detour 20"
          className="w-full resize-none rounded-2xl bg-transparent px-4 py-3.5 font-mono text-[15px] leading-relaxed text-slate-100 placeholder:text-slate-500 focus:outline-none"
        />
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex.query}
            type="button"
            onClick={() => onChange(ex.query)}
            className="chip"
          >
            {ex.label}
          </button>
        ))}
      </div>

      <div className="mt-5 flex items-center justify-between gap-3">
        <p className="hidden text-xs text-slate-500 sm:block">
          Astuce :{" "}
          <kbd className="rounded border border-white/10 bg-white/5 px-1.5 py-0.5 font-mono text-[11px]">
            ⌘ / Ctrl
          </kbd>{" "}
          +{" "}
          <kbd className="rounded border border-white/10 bg-white/5 px-1.5 py-0.5 font-mono text-[11px]">
            Enter
          </kbd>
        </p>
        <motion.button
          type="button"
          whileTap={{ scale: 0.97 }}
          onClick={onSubmit}
          disabled={loading || !value.trim()}
          className="btn-primary ml-auto"
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Analyse…
            </>
          ) : (
            <>
              Lancer
              <CornerDownLeft className="h-4 w-4" />
            </>
          )}
        </motion.button>
      </div>
    </div>
  );
}
