# AI Coding Interview Platform

A timed, AI-run coding interview: the backend generates a question, the
candidate writes code in a live editor, an AI interviewer gives hints and
chats on request, a server-authoritative timer counts down over WebSockets,
and a leaderboard updates in real time as people submit.

```
┌─────────────────────────┐        WebSocket (Socket.IO)        ┌──────────────────────────┐
│        Frontend         │ ───────────────────────────────────▶│         Backend          │
│ React + Vite + Monaco   │  timer_update / chat_message /       │ FastAPI + python-socketio │
│  (Vercel)                │  code_sync / review_result /         │  (Render)                 │
│                          │◀─────────────────────────────────── │                            │
└───────────┬──────────────┘        REST (axios)                └────────────┬───────────────┘
            │  /api/candidates, /api/sessions, /api/leaderboard               │
            └─────────────────────────────────────────────────────────────────┘
                                                                                │
                                                                     ┌──────────▼──────────┐
                                                                     │      PostgreSQL      │
                                                                     │ candidates, questions,│
                                                                     │ sessions, chat_messages│
                                                                     └──────────────────────┘
                                                                                │
                                                                     ┌──────────▼──────────┐
                                                                     │      Groq LLM        │
                                                                     │ generate_question /   │
                                                                     │ review_code / get_hint│
                                                                     └──────────────────────┘
```

## Features

- **AI interviewer** – generates a fresh coding question (title, description,
  examples, constraints, starter code, test cases) per session via the Groq API.
- **Live code editor** – Monaco editor (the engine behind VS Code), Python/JavaScript.
- **Hints + chat** – ask the AI interviewer questions mid-interview; it nudges
  rather than hands over the solution. Hints escalate across 3 levels.
- **Live timer** – server-authoritative countdown broadcast every second over
  WebSockets; auto-submits whatever code exists when time runs out.
- **Live leaderboard** – broadcasts to everyone watching the instant someone submits.
- **Offline-safe** – every LLM call has a deterministic fallback, so the whole
  app (timer, sockets, DB, leaderboard) is demoable with zero API key configured.

## Project layout

```
backend/    FastAPI + python-socketio + SQLAlchemy (PostgreSQL) + Groq
frontend/   React + Vite + Tailwind + Monaco + socket.io-client
```

## 1. Local setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then fill in DATABASE_URL / GROQ_API_KEY
```

You need a local PostgreSQL database. Easiest option, Docker:

```bash
docker run --name interview-db -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=interview_db -p 5432:5432 -d postgres:16
```

Then matching `.env`:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/interview_db
FRONTEND_URL=http://localhost:5173
GROQ_API_KEY=          # leave blank to run in offline fallback mode
GROQ_MODEL=llama-3.3-70b-versatile
```

Run it (tables are created automatically on first boot):

```bash
uvicorn app.main:app --reload --port 8000
```

Check `http://localhost:8000/health` → `{"status": "ok"}`.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # VITE_BACKEND_URL=http://localhost:8000
npm run dev
```

Open `http://localhost:5173`.

## 2. Getting a Groq API key (optional but recommended)

Without `GROQ_API_KEY`, the app still runs end-to-end (verified — see below)
using built-in fallback questions/reviews/hints, so you can develop and demo
the whole flow for free. For real AI-generated questions and feedback:

1. Create a key at [console.groq.com/keys](https://console.groq.com/keys).
2. Set `GROQ_API_KEY` in the backend `.env` (and on Render in production).

## 3. How the real-time pieces fit together

All WebSocket logic lives in `backend/app/sockets.py`, using a `socketio.AsyncServer`
mounted alongside the FastAPI app in `backend/app/main.py` (`uvicorn app.main:app`
serves both REST and Socket.IO on one port).

| Client emits      | Server responds with                                  |
|--------------------|---------------------------------------------------------|
| `join_interview`   | `joined` (question, remaining time, chat history, code) |
| `code_change`      | `code_sync` (broadcast to other tabs watching the room) |
| `request_hint`     | `chat_message` (type: `hint`)                            |
| `chat_message`     | `chat_message` (type: `chat`, from the AI)                |
| `submit_code`      | `review_result`, then `leaderboard_update` to everyone   |
| *(server timer loop)* | `timer_update` every second; `time_up` + auto-submit at zero |
| `join_leaderboard` | `leaderboard_update`                                     |

The timer is **server-authoritative**: it's computed from `started_at` +
`duration_seconds` stored in Postgres, not from the client's clock, so a
refresh or a slow connection can't extend a candidate's time.

## 4. Deployment

### Backend → Render

1. Push this repo to GitHub.
2. In Render: **New → Blueprint**, point it at the repo (it will read
   `backend/render.yaml` and provision a free Postgres instance automatically).
   Or manually: **New → Web Service**, root directory `backend`,
   build command `pip install -r requirements.txt`,
   start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Set environment variables on the service: `FRONTEND_URL` (your Vercel URL,
   set after step 2 below — comma-separate multiple origins), `GROQ_API_KEY`,
   `GROQ_MODEL`. `DATABASE_URL` is wired automatically if you used the Blueprint.
4. Note the deployed URL, e.g. `https://ai-interview-backend.onrender.com`.

### Frontend → Vercel

1. Import the repo in Vercel, set **Root Directory** to `frontend`.
2. Framework preset: Vite. Build command `npm run build`, output `dist`
   (Vercel detects these automatically).
3. Add environment variable `VITE_BACKEND_URL` = your Render URL from above.
4. Deploy. Then go back to Render and set `FRONTEND_URL` to this Vercel URL,
   so CORS and Socket.IO's `cors_allowed_origins` allow it.

`frontend/vercel.json` already adds the SPA rewrite needed so refreshing
`/interview/123` or `/leaderboard` doesn't 404.

## 5. Verified before delivery

This isn't just generated and handed over — it was actually run:

- Backend: installed in a clean venv, imported cleanly, and exercised through
  a real Socket.IO client — `join_interview` → `code_change` → `request_hint`
  → `chat_message` → timer ticking down → automatic `time_up` submission →
  `review_result` → `leaderboard_update`, all observed end-to-end against a
  live `uvicorn` process.
- Frontend: `npm install` + `npm run build` both succeed with no errors;
  confirmed `VITE_BACKEND_URL` is correctly baked into the production bundle.

What wasn't tested here (no browser/Postgres available in this environment):
visually checking the rendered UI in a real browser, and a real Postgres
instance instead of SQLite. The logic and schema are identical either way,
but it's worth a quick click-through after your first deploy.

## 6. Extending it

- **Scaling beyond one Render instance**: the timer tasks and code cache in
  `sockets.py` are in-process. For multiple instances, swap in Socket.IO's
  Redis manager (`client_manager=socketio.AsyncRedisManager(...)`) so rooms
  and broadcasts work across processes.
- **More languages**: extend `starter_code` in `llm_service.py`'s prompts and
  the `LANGUAGES` list in `frontend/src/components/CodeEditor.jsx`.
- **Actual code execution**: `review_code` currently asks the LLM to reason
  about correctness rather than running code in a sandbox. For real test
  execution, you'd add a sandboxed runner (e.g. Judge0, or a containerized
  worker) and feed its pass/fail results into the review prompt.
