const DIFFICULTY_STYLES = {
  easy: "text-signal border-signal/40 bg-signal/10",
  medium: "text-warn border-warn/40 bg-warn/10",
  hard: "text-danger border-danger/40 bg-danger/10",
};

export function DifficultyBadge({ difficulty }) {
  const key = (difficulty || "").toLowerCase();
  const cls = DIFFICULTY_STYLES[key] || "text-ash border-line bg-raised";
  return (
    <span
      className={`font-mono text-[11px] uppercase tracking-wider px-2 py-0.5 rounded border ${cls}`}
    >
      {difficulty || "unknown"}
    </span>
  );
}

export function Badge({ children, tone = "default" }) {
  const tones = {
    default: "text-ash border-line bg-raised",
    signal: "text-signal border-signal/40 bg-signal/10",
    warn: "text-warn border-warn/40 bg-warn/10",
  };
  return (
    <span
      className={`font-mono text-[11px] uppercase tracking-wider px-2 py-0.5 rounded border ${tones[tone] || tones.default}`}
    >
      {children}
    </span>
  );
}
