import { useEffect, useState } from "react";
import { getLeaderboard } from "../api.js";
import { socket } from "../socket.js";
import LeaderboardTable from "../components/LeaderboardTable.jsx";

export default function Leaderboard() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getLeaderboard()
      .then(setRows)
      .catch((err) => console.error("Failed to load leaderboard", err))
      .finally(() => setLoading(false));

    if (!socket.connected) socket.connect();
    socket.emit("join_leaderboard");

    const onUpdate = (data) => setRows(data);
    socket.on("leaderboard_update", onUpdate);

    return () => {
      socket.off("leaderboard_update", onUpdate);
    };
  }, []);

  return (
    <div className="max-w-4xl mx-auto px-5 py-12">
      <div className="mb-6">
        <span className="font-mono text-xs uppercase tracking-wider text-signal">// live ranking</span>
        <h1 className="font-display text-3xl font-semibold mt-2">Leaderboard</h1>
        <p className="font-body text-sm text-ash mt-2">
          Updates in real time as candidates submit. Ranked by score, then by time taken.
        </p>
      </div>
      {loading ? (
        <p className="font-mono text-sm text-ash">Loading…</p>
      ) : (
        <LeaderboardTable rows={rows} />
      )}
    </div>
  );
}
