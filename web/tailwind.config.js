/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["'Space Grotesk'", "Inter", "sans-serif"],
      },
      colors: {
        ink: {
          950: "#070b14",
          900: "#0b1120",
          800: "#111a2e",
          700: "#1b2740",
        },
        brand: {
          300: "#7dd3fc",
          400: "#38bdf8",
          500: "#0ea5e9",
          600: "#0284c7",
        },
        accent: {
          400: "#c084fc",
          500: "#a855f7",
        },
        ember: {
          400: "#fb923c",
          500: "#f97316",
        },
      },
      boxShadow: {
        glow: "0 0 40px -8px rgba(56, 189, 248, 0.55)",
        "glow-accent": "0 0 40px -8px rgba(168, 85, 247, 0.5)",
        card: "0 24px 70px -24px rgba(2, 8, 23, 0.85)",
      },
      keyframes: {
        "aurora-1": {
          "0%, 100%": { transform: "translate3d(-6%, -4%, 0) scale(1)" },
          "50%": { transform: "translate3d(8%, 6%, 0) scale(1.15)" },
        },
        "aurora-2": {
          "0%, 100%": { transform: "translate3d(6%, 4%, 0) scale(1.1)" },
          "50%": { transform: "translate3d(-8%, -6%, 0) scale(1)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-8px)" },
        },
        shimmer: {
          "100%": { transform: "translateX(100%)" },
        },
      },
      animation: {
        "aurora-1": "aurora-1 18s ease-in-out infinite",
        "aurora-2": "aurora-2 22s ease-in-out infinite",
        float: "float 6s ease-in-out infinite",
        shimmer: "shimmer 1.6s infinite",
      },
    },
  },
  plugins: [],
};
