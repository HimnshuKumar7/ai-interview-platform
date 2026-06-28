/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#12141C",
        surface: "#1B1E2A",
        raised: "#232838",
        line: "#2E3344",
        ash: "#8C92A8",
        signal: "#5EEAD4",
        warn: "#F5A35C",
        danger: "#F2667B",
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
    },
  },
  plugins: [],
};
