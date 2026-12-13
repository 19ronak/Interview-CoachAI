import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: { extend: { colors: { ink: "#0b1020", panel: "#111827", violet: { 400: "#a78bfa", 500: "#8b5cf6", 600: "#7c3aed" } }, fontFamily: { sans: ["DM Sans", "sans-serif"], display: ["Manrope", "sans-serif"] }, boxShadow: { glow: "0 12px 38px rgba(124,58,237,.2)" } } },
  plugins: []
};
export default config;
