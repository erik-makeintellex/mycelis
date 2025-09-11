/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // MYCELIS Design System - MakeIntellex Brand
        'navy-deep': '#0B1426',
        'navy-medium': '#1A2B47',
        'blue-electric': '#00BFFF',
        'blue-nexus': '#00A3FF',
        'text-primary': '#FFFFFF',
        'text-secondary': '#8FA8CC',
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Consolas', 'Monaco', 'monospace'],
      },
      backgroundImage: {
        'gradient-main': 'linear-gradient(135deg, #0B1426 0%, #2D4A6B 100%)',
      },
      animation: {
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
      },
      keyframes: {
        'pulse-glow': {
          '0%, 100%': {
            boxShadow: '0 0 10px rgba(0, 191, 255, 0.3)',
          },
          '50%': {
            boxShadow: '0 0 20px rgba(0, 191, 255, 0.6), 0 0 30px rgba(0, 191, 255, 0.3)',
          },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
  ],
}