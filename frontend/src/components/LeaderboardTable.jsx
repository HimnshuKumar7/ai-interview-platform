import { DifficultyBadge } from "./Badge.jsx";

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

const RANK_TONE = {
  1: "text-warn",
  2: "text-[#C9CEDB]",
  3: "text-[#B08968]",
};

export default function LeaderboardTable({ rows }) {
  if (!rows || rows.length === 0) {
    return (
      <div className="border border-line rounded-lg bg-surface px-5 py-10 text-center">
        <p className="font-mono text-sm text-ash">No completed interviews yet — be the first on the board.</p>
      </div>
    );
  }

  return (
    <div className="border border-line rounded-lg bg-surface overflow-hidden">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-line text-left">
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash w-12">#</th>
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash">Candidate</th>
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash">Topic</th>
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash">Difficulty</th>
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash">Time</th>
            <th className="px-4 py-3 font-mono text-xs uppercase tracking-wider text-ash text-right">Score</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={`${row.rank}-${row.candidate_name}`} className="border-b border-line/60 last:border-0">
              <td className={`px-4 py-3 font-mono font-semibold ${RANK_TONE[row.rank] || "text-ash"}`}>
                {String(row.rank).padStart(2, "0")}
              </td>
              <td className="px-4 py-3 font-body">
                {row.candidate_name}
                {row.auto_submitted && (
                  <span className="ml-2 font-mono text-[10px] uppercase text-danger/80">timed out</span>
                )}
              </td>
              <td className="px-4 py-3 font-mono text-xs text-ash">{row.topic || "—"}</td>
              <td className="px-4 py-3">
                <DifficultyBadge difficulty={row.difficulty} />
              </td>
              <td className="px-4 py-3 font-mono text-xs text-ash">{formatTime(row.time_taken_seconds)}</td>
              <td className="px-4 py-3 font-mono text-right text-lg text-signal">{row.score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
