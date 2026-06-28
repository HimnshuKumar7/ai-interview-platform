import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createCandidate, createSession } from "../api.js";

const TOPICS = ["random", "arrays", "strings", "hash maps", "trees", "graphs", "dynamic programming", "two pointers"];
const DIFFICULTIES = ["easy", "medium", "hard"];
const DURATIONS = [15, 30, 45, 60];

export default function Landing() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: "",
    email: "",
    topic: "random",
    difficulty: "medium",
    durationMinutes: 30,
    language: "python",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const update = (key) => (e) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name.trim() || !form.email.trim()) {
      setError("Name and email are required.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const candidate = await createCandidate(form.name.trim(), form.email.trim());
      const session = await createSession({
        candidateId: candidate.id,
        topic: form.topic,
        difficulty: form.difficulty,
        durationMinutes: Number(form.durationMinutes),
        language: form.language,
      });
      navigate(`/interview/${session.session_id}`);
    } catch (err) {
      console.error(err);
      setError(
        err?.response?.data?.detail
          ? String(err.response.data.detail)
          : "Couldn't start the interview. Check that the backend is running and reachable."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto px-5 py-16">
      <div className="mb-8">
        <span className="font-mono text-xs uppercase tracking-wider text-signal">// new session</span>
        <h1 className="font-display text-3xl font-semibold mt-2">Start a timed coding interview</h1>
        <p className="font-body text-sm text-ash mt-2">
          An AI interviewer will generate a question, watch your code live, and offer hints if you ask.
          The clock starts the moment you begin.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5 border border-line rounded-lg bg-surface p-6">
        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Name</span>
            <input
              value={form.name}
              onChange={update("name")}
              placeholder="Ada Lovelace"
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-signal"
            />
          </label>
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Email</span>
            <input
              type="email"
              value={form.email}
              onChange={update("email")}
              placeholder="ada@example.com"
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-signal"
            />
          </label>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Topic</span>
            <select
              value={form.topic}
              onChange={update("topic")}
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm capitalize focus:outline-none focus:ring-1 focus:ring-signal"
            >
              {TOPICS.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Difficulty</span>
            <select
              value={form.difficulty}
              onChange={update("difficulty")}
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm capitalize focus:outline-none focus:ring-1 focus:ring-signal"
            >
              {DIFFICULTIES.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Duration</span>
            <select
              value={form.durationMinutes}
              onChange={update("durationMinutes")}
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-signal"
            >
              {DURATIONS.map((d) => (
                <option key={d} value={d}>
                  {d} min
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="font-mono text-xs uppercase tracking-wider text-ash">Language</span>
            <select
              value={form.language}
              onChange={update("language")}
              className="mt-1 w-full bg-raised border border-line rounded px-3 py-2 text-sm capitalize focus:outline-none focus:ring-1 focus:ring-signal"
            >
              <option value="python">Python</option>
              <option value="javascript">JavaScript</option>
            </select>
          </label>
        </div>

        {error && <p className="text-sm text-danger font-mono">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full font-mono text-sm uppercase tracking-wider px-4 py-3 rounded bg-signal/15 border border-signal/40 text-signal hover:bg-signal/25 disabled:opacity-50 disabled:cursor-not-allowed transition"
        >
          {loading ? "Generating your question…" : "Start interview"}
        </button>
      </form>
    </div>
  );
}
