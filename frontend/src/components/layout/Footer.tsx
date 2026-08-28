// src/components/layout/Footer.tsx
import { Separator } from '@/components/ui/separator';

export function Footer() {
  return (
    <footer className="bg-background border-t border-border mt-24 transition-colors duration-200">
      <div className="max-w-6xl mx-auto px-4 md:px-6">
        <div className="py-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground">
            © 2026 Amulya · SIH 2026 · All prices are indicative estimates
          </p>
          <div className="flex items-center gap-1 px-3 py-1 bg-muted rounded-full border border-border">
            <span className="text-[11px] font-semibold text-muted-foreground uppercase tracking-wider">
              DATA.GOV.IN · AGMARKNET
            </span>
          </div>
          <nav className="flex gap-5">
            {['About', 'How It Works', 'Data Sources', 'Privacy'].map(label => (
              <a key={label} href="#" className="text-sm text-muted-foreground hover:text-primary transition-colors">
                {label}
              </a>
            ))}
          </nav>
        </div>
      </div>
    </footer>
  );
}
