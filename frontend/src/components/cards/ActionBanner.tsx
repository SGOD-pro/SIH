// src/components/cards/ActionBanner.tsx
// SELL NOW / WAIT / NO_STRONG_SIGNAL banner — design.md §21, C-2, C-3
import { CheckCircle2, AlertTriangle, MinusCircle } from 'lucide-react';

interface ActionBannerProps {
  action: 'SELL_NOW' | 'WAIT' | 'NO_STRONG_SIGNAL';
  marketName: string;
  netReturn: number;
  reason: string;
}

const CONFIG = {
  SELL_NOW: {
    icon: AlertTriangle,
    badgeClass: 'bg-[#C13515] text-white',
    containerClass: 'bg-[#FFF1ED] border-[#F5C6B5] dark:bg-rose-950/25 dark:border-rose-900/50',
    iconBoxClass: 'bg-[#C13515]/15 text-[#C13515] dark:text-rose-400',
    label: 'SELL NOW',
    subLabel: 'Prices are falling or the crop is perishable.',
    emoji: '🔴',
  },
  WAIT: {
    icon: CheckCircle2,
    badgeClass: 'bg-[#16803C] text-white',
    containerClass: 'bg-[#EAF7EE] border-[#A7DEB9] dark:bg-emerald-950/25 dark:border-emerald-900/50',
    iconBoxClass: 'bg-[#16803C]/15 text-[#16803C] dark:text-emerald-400',
    label: 'WAIT',
    subLabel: 'Prices are trending upward over the recent period.',
    emoji: '🟢',
  },
  NO_STRONG_SIGNAL: {
    icon: MinusCircle,
    badgeClass: 'bg-[#B45309] text-white',
    containerClass: 'bg-[#FFF7E6] border-[#FDD9A0] dark:bg-amber-950/25 dark:border-amber-900/50',
    iconBoxClass: 'bg-[#B45309]/15 text-[#B45309] dark:text-amber-400',
    label: 'PRICES ARE STABLE',
    subLabel: 'Prices are stable. Consider your spoilage timeline.',
    emoji: '🟡',
  },
};

export function ActionBanner({ action, marketName, netReturn, reason }: ActionBannerProps) {
  const cfg = CONFIG[action];
  const Icon = cfg.icon;
  const formattedReturn = new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(netReturn);

  // Extract first sentence if reason is long
  const shortReason = reason.includes('.') ? reason.split('.')[0] + '.' : reason;

  return (
    <div
      className={`rounded-[14px] border p-5 md:p-6 animate-slide-up transition-colors duration-200 ${cfg.containerClass}`}
      id="action-banner"
      role="status"
      aria-live="polite"
    >
      <div className="flex items-start gap-4">
        <div
          className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${cfg.iconBoxClass}`}
        >
          <Icon className="w-6 h-6" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span
              className={`text-[11px] font-bold tracking-widest uppercase px-2.5 py-0.5 rounded-full ${cfg.badgeClass}`}
            >
              {cfg.emoji} {cfg.label}
            </span>
          </div>
          <p className="mt-2 text-foreground text-base font-semibold">
            Recommended: <span className="text-primary">{marketName}</span>
          </p>
          <p className="text-sm text-foreground/80 mt-0.5">{shortReason || cfg.subLabel}</p>
        </div>
        <div className="text-right flex-shrink-0 hidden sm:block">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">Est. Net Return</p>
          <p className="text-2xl font-bold text-foreground mt-0.5">{formattedReturn}</p>
        </div>
      </div>
      {/* Mobile net return */}
      <div className="sm:hidden mt-3 pt-3 border-t border-border">
        <p className="text-xs text-muted-foreground">Estimated Net Return</p>
        <p className="text-xl font-bold text-foreground">{formattedReturn}</p>
      </div>
    </div>
  );
}
