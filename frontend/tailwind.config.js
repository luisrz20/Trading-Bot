/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        mono: ["'JetBrains Mono'", "ui-monospace", "monospace"],
        sans: ["'DM Sans'", "system-ui", "sans-serif"],
      },
      colors: {
        // Terminal dark palette
        bg: {
          base:    "#0a0b0d",
          surface: "#111318",
          card:    "#161a22",
          hover:   "#1c2130",
          border:  "#232a38",
        },
        text: {
          primary:   "#e8eaf0",
          secondary: "#7a8499",
          muted:     "#3d4558",
        },
        accent: {
          green:      "#00d47e",
          "green-dim": "#00d47e33",
          red:        "#ff4d6a",
          "red-dim":  "#ff4d6a33",
          blue:       "#4d9fff",
          "blue-dim": "#4d9fff22",
          amber:      "#ffb347",
        },
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "fade-in":    "fadeIn 0.3s ease-out",
        "slide-up":   "slideUp 0.3s ease-out",
      },
      keyframes: {
        fadeIn:  { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        slideUp: { "0%": { opacity: "0", transform: "translateY(8px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
      },
    },
  },
  plugins: [],
};
