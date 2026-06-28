import axios from "axios";

export const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: `${BACKEND_URL}/api`,
});

export const createCandidate = (name, email) =>
  api.post("/candidates", { name, email }).then((res) => res.data);

export const createSession = ({ candidateId, topic, difficulty, durationMinutes, language }) =>
  api
    .post("/sessions", {
      candidate_id: candidateId,
      topic,
      difficulty,
      duration_minutes: durationMinutes,
      language,
    })
    .then((res) => res.data);

export const getSession = (sessionId) =>
  api.get(`/sessions/${sessionId}`).then((res) => res.data);

export const getLeaderboard = (limit = 20) =>
  api.get("/leaderboard", { params: { limit } }).then((res) => res.data);

export default api;
