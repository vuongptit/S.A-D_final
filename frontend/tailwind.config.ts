import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#FACC15",
        secondary: "#111827",
        surface: "#FFFFFF",
        text: "#111827",
        success: "#16A34A",
        warning: "#D97706",
        danger: "#DC2626",
        neutral: {
          50: "#F9FAFB",
          100: "#F3F4F6",
          200: "#E5E7EB",
          300: "#D1D5DB",
          500: "#6B7280",
          600: "#4B5563",
          700: "#374151",
          800: "#1F2937",
        },
      },
      fontFamily: {
        sans: ["Inter", "Be Vietnam Pro", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["Inter", "Be Vietnam Pro", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["IBM Plex Mono", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 12px 30px rgba(15, 23, 42, 0.08)",
        soft: "0 10px 24px rgba(15, 23, 42, 0.12)",
      },
    },
  },
  plugins: [],
} satisfies Config;
