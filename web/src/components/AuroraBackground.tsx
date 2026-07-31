export default function AuroraBackground() {
  return (
    <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute inset-0 bg-ink-950" />
      <div className="absolute -left-1/4 -top-1/3 h-[70vh] w-[70vh] animate-aurora-1 rounded-full bg-brand-500/25 blur-[120px]" />
      <div className="absolute -right-1/4 top-1/4 h-[65vh] w-[65vh] animate-aurora-2 rounded-full bg-accent-500/25 blur-[130px]" />
      <div className="absolute bottom-[-20%] left-1/3 h-[55vh] w-[55vh] animate-aurora-1 rounded-full bg-ember-500/15 blur-[120px]" />
      {/* Grille subtile */}
      <div
        className="absolute inset-0 opacity-[0.15]"
        style={{
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.06) 1px, transparent 1px)",
          backgroundSize: "48px 48px",
          maskImage:
            "radial-gradient(ellipse at 50% 0%, black 0%, transparent 75%)",
          WebkitMaskImage:
            "radial-gradient(ellipse at 50% 0%, black 0%, transparent 75%)",
        }}
      />
    </div>
  );
}
