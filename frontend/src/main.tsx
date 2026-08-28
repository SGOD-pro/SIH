import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

// Initialize theme from localStorage before render
const savedTheme = localStorage.getItem('amulya-theme');
if (savedTheme) {
  try {
    const parsed = JSON.parse(savedTheme);
    if (parsed.state?.theme === 'dark') {
      document.documentElement.classList.add('dark');
    }
  } catch (e) {
    console.error('Failed to parse saved theme', e);
  }
}

// Global switchTheme utility with View Transition API support
export function switchTheme() {
  const isDark = document.documentElement.classList.contains('dark');
  if (isDark) {
    document.documentElement.classList.remove('dark');
  } else {
    document.documentElement.classList.add('dark');
  }
}

// User specification: View Transition handler
(window as any).switchThemeWithTransition = () => {
  if (!document.startViewTransition) {
    switchTheme();
  } else {
    document.startViewTransition(switchTheme);
  }
};

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
