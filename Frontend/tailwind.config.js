/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#1565C0",
          secondary: "#42A5F5",
          accent: "#00BFA5",
        },
        surface: {
          bg: "#F5F7FB",
          card: "#FFFFFF",
        },
        ink: {
          DEFAULT: "#1E293B",
          muted: "#64748B",
        },
        line: "#E2E8F0",
      },
      fontFamily: {
        sans: ["Poppins", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      borderRadius: {
        card: "16px",
      },
      boxShadow: {
        soft: "0 2px 8px rgba(21, 101, 192, 0.06), 0 8px 24px rgba(21, 101, 192, 0.06)",
        softHover: "0 4px 14px rgba(21, 101, 192, 0.10), 0 12px 32px rgba(21, 101, 192, 0.08)",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-10px)" },
        },
        pulseDot: {
          "0%, 100%": { opacity: 1, transform: "scale(1)" },
          "50%": { opacity: 0.5, transform: "scale(0.85)" },
        },
        drawLine: {
          "0%": { strokeDashoffset: 300 },
          "100%": { strokeDashoffset: 0 },
        },
        fadeUp: {
          "0%": { opacity: 0, transform: "translateY(8px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
      },
      animation: {
        float: "float 5s ease-in-out infinite",
        pulseDot: "pulseDot 2s ease-in-out infinite",
        drawLine: "drawLine 2.4s ease-out forwards",
        fadeUp: "fadeUp 0.5s ease-out forwards",
      },
    },
  },
  plugins: [],
};
