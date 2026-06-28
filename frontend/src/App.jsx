import { Routes, Route, Link, useLocation } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import Interview from "./pages/Interview.jsx";
import Leaderboard from "./pages/Leaderboard.jsx";

function NavBar() {
  const { pathname } = useLocation();
  const linkCls = (active) =>
    `font-mono text-xs uppercase tracking-wider px-3 py-1.5 rounded transition ${
      active ? "text-signal bg-signal/10 border border-signal/30" : "text-ash hover:text-[#E7E9F0]"
    }`;

  return (
    <header className="border-b border-line bg-surface/60">
      <div className="max-w-6xl mx-auto px-5 py-3 flex items-center justify-between">
        <Link to="/" className="font-display text-lg font-semibold tracking-tight">
          Interview<span className="text-signal">.</span>ai
        </Link>
        <nav className="flex gap-2">
          <Link to="/" className={linkCls(pathname === "/")}>
            New interview
          </Link>
          <Link to="/leaderboard" className={linkCls(pathname === "/leaderboard")}>
            Leaderboard
          </Link>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="min-h-full flex flex-col">
      <NavBar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/interview/:sessionId" element={<Interview />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
        </Routes>
      </main>
    </div>
  );
}
