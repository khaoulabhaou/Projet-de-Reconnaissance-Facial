/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: "#101828",
        ink: "#172554",
        electric: "#3b82f6",
        violet: "#8b5cf6",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 24px 70px -32px rgba(23, 37, 84, 0.28)",
      },
    },
  },
  plugins: [],
};
