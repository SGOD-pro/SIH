// src/store/themeStore.ts
// Theme management with document.startViewTransition circular reveal effect

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

type Theme = 'light' | 'dark';

interface ThemeState {
  theme: Theme;
  toggleTheme: () => void;
  setTheme: (theme: Theme) => void;
}

const applyThemeToDOM = (theme: Theme) => {
  const root = document.documentElement;
  if (theme === 'dark') {
    root.classList.add('dark');
  } else {
    root.classList.remove('dark');
  }
};

export const useThemeStore = create<ThemeState>()(
  persist(
    (set, get) => ({
      theme: 'light',

      toggleTheme: () => {
        const nextTheme = get().theme === 'light' ? 'dark' : 'light';
        const switchTheme = () => {
          applyThemeToDOM(nextTheme);
          set({ theme: nextTheme });
        };

        // User directive: View Transition with fallback
        if (!document.startViewTransition) {
          switchTheme();
        } else {
          document.startViewTransition(switchTheme);
        }
      },

      setTheme: (theme: Theme) => {
        const switchTheme = () => {
          applyThemeToDOM(theme);
          set({ theme });
        };

        if (!document.startViewTransition) {
          switchTheme();
        } else {
          document.startViewTransition(switchTheme);
        }
      },
    }),
    {
      name: 'amulya-theme',
      onRehydrateStorage: () => state => {
        if (state) {
          applyThemeToDOM(state.theme);
        }
      },
    },
  ),
);
