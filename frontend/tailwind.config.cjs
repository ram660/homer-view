/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // HomerView.AI Brand Colors (from logo gradient)
        brand: {
          cyan: '#00D4FF',
          blue: '#0099FF',
          purple: '#9D4EDD',
          magenta: '#FF006E',
          coral: '#FF7C43',
        },
        // Using Slate for neutral grays (unchanged)
        slate: {
          50: '#F8FAFC',
          100: '#F1F5F9',
          200: '#E2E8F0',
          300: '#CBD5E1',
          400: '#94A3B8',
          500: '#64748B',
          600: '#475569',
          700: '#334155',
          800: '#1E293B',
          900: '#0F172A',
          950: '#020617',
        },
        // Primary: Electric Blue (from logo)
        primary: {
          50: "#E6F7FF",
          100: "#CCEFFF",
          200: "#99DFFF",
          300: "#66CFFF",
          400: "#33BFFF",
          500: "#0099FF", // Brand Blue
          600: "#0080DD",
          700: "#0066BB",
          800: "#004D99",
          900: "#003377",
        },
        // Secondary: Purple (from logo)
        secondary: {
          50: "#F5EBFF",
          100: "#EBD7FF",
          200: "#D7AFFF",
          300: "#C387FF",
          400: "#AF5FFF",
          500: "#9D4EDD", // Brand Purple
          600: "#8B3BCF",
          700: "#7928C1",
          800: "#6720A3",
          900: "#551885",
        },
        // Accent: Coral Orange (from logo)
        accent: {
          50: "#FFF3ED",
          100: "#FFE7DB",
          200: "#FFCFB7",
          300: "#FFB793",
          400: "#FF9F6F",
          500: "#FF7C43", // Brand Coral
          600: "#FF6621",
          700: "#F05000",
          800: "#CC4400",
          900: "#A83800",
        },
        success: {
          50: '#ECFDF5',
          100: "#D1FAE5",
          500: "#10B981",
          600: "#059669",
          700: '#047857',
        },
        warning: {
          50: '#FFFBEB',
          100: "#FEF3C7",
          500: "#F59E0B",
          600: "#D97706",
          700: '#B45309',
        },
        danger: {
          50: '#FEF2F2',
          100: '#FEE2E2',
          500: "#EF4444",
          600: "#DC2626",
          700: '#B91C1C',
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      boxShadow: {
        'soft': "0 2px 10px rgba(0, 0, 0, 0.03), 0 10px 25px rgba(0, 0, 0, 0.04)",
        'medium': "0 4px 20px rgba(0, 0, 0, 0.08)",
        'card': "0 0 0 1px rgba(0,0,0,0.03), 0 2px 8px rgba(0,0,0,0.04)",
      },
      height: {
        'screen-minus-header': 'calc(100vh - 64px)',
      },
      animation: {
        "slide-in": "slideIn 0.3s ease-out",
        "fade-in": "fadeIn 0.2s ease-in",
      },
      keyframes: {
        slideIn: {
          "0%": { transform: "translateY(-10px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
      },
    },
  },
  plugins: [],
};
