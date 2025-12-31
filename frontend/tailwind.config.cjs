/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        /* ========================================
           HomeView AI - Unified 4-Color System
           ======================================== */

        // COLOR 1: Primary Orange - Brand & CTAs
        primary: {
          50: "#FFF4F0",
          100: "#FFE4DB",
          200: "#FFC4B0",
          300: "#FF9E7C",
          400: "#FF7A4D",
          500: "#F85A2E",  // Main brand color
          600: "#E04418",  // Hover state
          700: "#B83510",  // Active state
          800: "#8F2A0D",
          900: "#6B1F0A",
        },

        // COLOR 2: Dark Slate - Text & Dark Backgrounds
        slate: {
          50: '#F8FAFC',
          100: '#F1F5F9',
          200: '#E2E8F0',
          300: '#CBD5E1',
          400: '#94A3B8',
          500: '#64748B',  // Secondary text
          600: '#475569',
          700: '#334155',  // Body text
          800: '#1E293B',  // Dark backgrounds
          900: '#0F172A',  // Darkest / Headings
        },

        // COLOR 3: Neutral Gray - Subtle Elements
        gray: {
          50: '#F9FAFB',
          100: '#F3F4F6',
          200: '#E5E7EB',
          300: '#D1D5DB',
          400: '#9CA3AF',
          500: '#6B7280',
          600: '#4B5563',
          700: '#374151',
          800: '#1F2937',
          900: '#111827',
        },

        // COLOR 4: Success Green - Positive States
        success: {
          50: '#ECFDF5',
          100: '#D1FAE5',
          200: '#A7F3D0',
          300: '#6EE7B7',
          400: '#34D399',
          500: '#10B981',  // Main success color
          600: '#059669',
          700: '#047857',
          800: '#065F46',
          900: '#064E3B',
        },

        // COLOR 5: Warm Beige/Cream - Background & Warmth
        cream: {
          50: '#FDFCFB',   // Lightest cream
          100: '#F8F6F3',  // Very light cream
          200: '#F0EDE8',  // Light cream
          300: '#E8E3D8',  // Main background color (from image)
          400: '#DDD7C8',  // Medium cream
          500: '#CFC7B3',  // Darker cream
          600: '#B8AD95',  // Warm tan
          700: '#9A8F78',  // Deep tan
          800: '#7A6F5C',  // Brown tan
          900: '#5C5345',  // Dark brown
        },

        // Deprecated - mapped to our 4-color system
        secondary: {
          50: '#ECFDF5',
          100: '#D1FAE5',
          200: '#A7F3D0',
          300: '#6EE7B7',
          400: '#34D399',
          500: '#10B981',  // Maps to success green
          600: '#059669',
          700: '#047857',
          800: '#065F46',
          900: '#064E3B',
        },
        accent: {
          50: '#F8FAFC',
          100: '#F1F5F9',
          200: '#E2E8F0',
          300: '#CBD5E1',
          400: '#94A3B8',
          500: '#64748B',  // Maps to slate
          600: '#475569',
          700: '#334155',
          800: '#1E293B',
          900: '#0F172A',
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        heading: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"], // Modern, professional headings
        display: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"], // For hero text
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
