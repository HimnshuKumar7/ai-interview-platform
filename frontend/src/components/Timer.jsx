function formatParts(totalSeconds) {
  const safe = Math.max(0, totalSeconds || 0);
  const mm = Math.floor(safe / 60);
  const ss = safe % 60;
  const mmStr = String(Math.min(mm, 99)).padStart(2, "0");
  const ssStr = String(ss).padStart(2, "0");
  return [...mmStr, ...ssStr]; // ["0","5",  "3","2"]
}

function Flap({ char, urgent, critical }) {
  const tone = critical ? "border-danger/50 text-danger" : urgent ? "border-warn/50 text-warn" : "border-line text-[#E7E9F0]";
  return (
    <span
      key={char}
      className={`flap-digit relative inline-flex items-center justify-center w-[1.5em] h-[1.6em] rounded-md bg-raised border ${tone} font-mono text-2xl font-medium`}
    >
      {char}
      <span className="absolute left-0 right-0 top-1/2 h-px bg-ink/60" />
    </span>
  );
}

export default function Timer({ remainingSeconds, totalSeconds }) {
  const parts = formatParts(remainingSeconds);
  const urgent = totalSeconds ? remainingSeconds <= 120 : false;
  const critical = totalSeconds ? remainingSeconds <= 30 : false;

  return (
    <div className="flex items-center gap-2" role="timer" aria-live="polite">
      <div className="flex gap-1">
        <Flap char={parts[0]} urgent={urgent} critical={critical} />
        <Flap char={parts[1]} urgent={urgent} critical={critical} />
      </div>
      <span className={`font-mono text-xl ${critical ? "text-danger" : urgent ? "text-warn" : "text-ash"}`}>:</span>
      <div className="flex gap-1">
        <Flap char={parts[2]} urgent={urgent} critical={critical} />
        <Flap char={parts[3]} urgent={urgent} critical={critical} />
      </div>
    </div>
  );
}
