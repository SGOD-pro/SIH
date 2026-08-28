// src/components/layout/Navbar.tsx
import { Sprout, Menu } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { ThemeToggle } from '@/components/shared/ThemeToggle';

const navLinks = [
  { to: '/', label: 'Market Intelligence' },
  { to: '/about', label: 'About' },
  { to: '/how-it-works', label: 'How It Works' },
];

export function Navbar() {
  const { pathname } = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-white dark:bg-[#0F1218] border-b border-[#EBEBEB] dark:border-neutral-800 transition-colors duration-200">
      <nav className="max-w-6xl mx-auto px-4 md:px-6 h-[72px] flex items-center justify-between">
        {/* Brand */}
        <Link to="/" className="flex items-center gap-2 group">
          <div className="w-9 h-9 rounded-[10px] bg-[#F97316] flex items-center justify-center shadow-sm group-hover:bg-[#EA580C] transition-colors">
            <Sprout className="w-5 h-5 text-white" />
          </div>
          <span className="font-semibold text-[#222222] dark:text-white text-[17px] tracking-tight">
            Amulya<span className="text-[#F97316]">.ai</span>
          </span>
        </Link>

        {/* Desktop nav + Theme Switcher */}
        <div className="hidden md:flex items-center gap-6">
          <ul className="flex items-center gap-6">
            {navLinks.map(({ to, label }) => (
              <li key={to}>
                <Link
                  to={to}
                  className={`text-sm font-medium transition-colors hover:text-[#F97316] ${
                    pathname === to
                      ? 'text-[#F97316]'
                      : 'text-[#3F3F3F] dark:text-neutral-300 dark:hover:text-white'
                  }`}
                >
                  {label}
                </Link>
              </li>
            ))}
          </ul>

          <div className="h-4 w-px bg-[#EBEBEB] dark:bg-neutral-800" />
          <ThemeToggle />
        </div>

        {/* Mobile controls */}
        <div className="flex items-center gap-2 md:hidden">
          <ThemeToggle />
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setMobileOpen(o => !o)}
            aria-label="Toggle menu"
            className="text-[#222222] dark:text-white"
          >
            <Menu className="w-5 h-5" />
          </Button>
        </div>
      </nav>

      {/* Mobile dropdown */}
      {mobileOpen && (
        <div className="md:hidden bg-white dark:bg-[#0F1218] border-t border-[#EBEBEB] dark:border-neutral-800 animate-fade-in">
          {navLinks.map(({ to, label }) => (
            <Link
              key={to}
              to={to}
              className="block px-4 py-3 text-sm font-medium text-[#3F3F3F] dark:text-neutral-200 hover:bg-[#FFF7ED] dark:hover:bg-neutral-800 hover:text-[#F97316] transition-colors"
              onClick={() => setMobileOpen(false)}
            >
              {label}
            </Link>
          ))}
        </div>
      )}
    </header>
  );
}
