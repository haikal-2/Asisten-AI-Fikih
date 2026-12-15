/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
        body: ['Inter', '"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
        arabic: ['Amiri', 'serif'],
      },
      colors: {
        canvas: '#080B10',
        rail: '#0A0E14',
        surface: '#0B0F15',
        accent: '#22A7E0',
      },
    },
  },
  plugins: [],
};
