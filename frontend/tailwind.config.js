/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                'dark': {
                    900: '#0a0e17',
                    800: '#0f1520',
                    700: '#151c2b',
                    600: '#1b2436',
                    500: '#232e42',
                },
                'neon': {
                    green: '#00ff88',
                    red: '#ff3366',
                    blue: '#00ccff',
                    yellow: '#ffcc00',
                    purple: '#aa55ff',
                },
                'glass': {
                    light: 'rgba(255, 255, 255, 0.05)',
                    medium: 'rgba(255, 255, 255, 0.08)',
                    heavy: 'rgba(255, 255, 255, 0.12)',
                }
            },
            fontFamily: {
                'mono': ['JetBrains Mono', 'Fira Code', 'monospace'],
                'sans': ['Inter', 'system-ui', 'sans-serif'],
            },
            boxShadow: {
                'neon-green': '0 0 20px rgba(0, 255, 136, 0.3)',
                'neon-red': '0 0 20px rgba(255, 51, 102, 0.3)',
                'neon-blue': '0 0 20px rgba(0, 204, 255, 0.3)',
                'glass': '0 8px 32px rgba(0, 0, 0, 0.3)',
            },
            animation: {
                'pulse-green': 'pulse-green 2s ease-in-out infinite',
                'pulse-red': 'pulse-red 2s ease-in-out infinite',
                'glow': 'glow 2s ease-in-out infinite alternate',
                'slide-up': 'slide-up 0.5s ease-out',
                'fade-in': 'fade-in 0.3s ease-out',
            },
            keyframes: {
                'pulse-green': {
                    '0%, 100%': { boxShadow: '0 0 5px rgba(0,255,136,0.2)' },
                    '50%': { boxShadow: '0 0 20px rgba(0,255,136,0.5)' },
                },
                'pulse-red': {
                    '0%, 100%': { boxShadow: '0 0 5px rgba(255,51,102,0.2)' },
                    '50%': { boxShadow: '0 0 20px rgba(255,51,102,0.5)' },
                },
                'glow': {
                    '0%': { opacity: '0.5' },
                    '100%': { opacity: '1' },
                },
                'slide-up': {
                    '0%': { transform: 'translateY(20px)', opacity: '0' },
                    '100%': { transform: 'translateY(0)', opacity: '1' },
                },
                'fade-in': {
                    '0%': { opacity: '0' },
                    '100%': { opacity: '1' },
                },
            },
        },
    },
    plugins: [],
}
