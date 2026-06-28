import { io } from "socket.io-client";
import { BACKEND_URL } from "./api.js";

// A single shared socket instance for the whole app. We connect lazily
// (autoConnect: false) so pages opt in to connecting only when they need
// live updates (interview room or leaderboard room).
export const socket = io(BACKEND_URL, {
  path: "/socket.io",
  transports: ["websocket", "polling"],
  autoConnect: false,
});
