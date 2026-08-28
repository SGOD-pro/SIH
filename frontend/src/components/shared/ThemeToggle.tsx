// src/components/shared/ThemeToggle.tsx
// Theme switch button with smooth icon transition

import { Moon, Sun } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useThemeStore } from '@/store/themeStore';

export function ThemeToggle() {
  const { theme, toggleTheme } = useThemeStore();

  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggleTheme}
      className="w-9 h-9 rounded-[10px] text-[#6A6A6A] hover:text-[#222222] dark:text-neutral-300 dark:hover:text-white hover:bg-[#F7F7F7] dark:hover:bg-neutral-800 transition-colors"
      aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
      id="theme-toggle-btn"
    >
      {theme === 'light' ? (
        <Moon className="w-[18px] h-[18px] transition-transform duration-300 rotate-0" />
      ) : (
        <Sun className="w-[18px] h-[18px] text-[#F97316] transition-transform duration-300 rotate-90" />
      )}
    </Button>
  );
}
