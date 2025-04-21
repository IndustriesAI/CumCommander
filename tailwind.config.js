/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        'dark-bg': '#121212',
        'dark-card': '#1e1e1e',
        'dark-border': '#2c2c2c',
        'dark-text': '#e0e0e0',
        'dark-text-secondary': '#a0a0a0',
      },
    },
  },
  plugins: [],
};