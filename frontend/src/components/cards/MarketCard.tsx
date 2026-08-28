// src/components/cards/MarketCard.tsx
// Per-mandi card — design.md §17, C-1, C-9, P-2, P-3
import { Truck, TrendingUp, TrendingDown, Minus, Star, MapPin, Calendar, Info } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip';
import { formatINR, formatDistance, formatTrend, formatDate, formatDataAge } from '@/lib/format';
import type { MarketResult } from '@/types/api';

interface MarketCardProps {
  market: MarketResult;
  rank: number;
  isRecommended: boolean;
}

function TrendChip({ pct, direction, label }: { pct: number | null; direction: string; label: string }) {
  if (direction === 'INSUFFICIENT_DATA' || pct === null) {
    return <span className="text-xs text-[#929292] dark:text-neutral-500">Insufficient data</span>;
  }
  const isUp = direction === 'UP';
  const isDown = direction === 'DOWN';
  const isFlat = direction === 'FLAT';
  const Icon = isUp ? TrendingUp : isDown ? TrendingDown : Minus;
  const color = isUp ? '#16803C' : isDown ? '#C13515' : '#6A6A6A';
  const bg = isUp ? '#EAF7EE' : isDown ? '#FFF1ED' : '#F7F7F7';

  const text = isFlat ? `${formatTrend(pct)} • Stable` : formatTrend(pct);

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span
          className="inline-flex items-center gap-1 text-xs font-semibold px-2 py-0.5 rounded-full cursor-help"
          style={{ color, backgroundColor: bg }}
        >
          <Icon className="w-3 h-3" />
          {text}
        </span>
      </TooltipTrigger>
      <TooltipContent>
        <p className="text-xs">
          {label}: {isFlat ? 'Prices changed within ±2% (stable range)' : isUp ? 'Prices trending up' : 'Prices trending down'}
        </p>
      </TooltipContent>
    </Tooltip>
  );
}

export function MarketCard({ market, rank, isRecommended }: MarketCardProps) {
  return (
    <article
      id={`market-card-${market.market_id}`}
      className={`relative rounded-[14px] border p-5 transition-all duration-200 animate-fade-in ${
        isRecommended
          ? 'border-[#F97316] bg-[#FFF7ED] dark:bg-amber-950/25 dark:border-[#F97316]'
          : 'border-[#EBEBEB] dark:border-neutral-800 bg-white dark:bg-neutral-900 hover:border-[#DDDDDD] dark:hover:border-neutral-700 hover:shadow-sm'
      }`}
      style={{ animationDelay: `${rank * 60}ms` }}
    >
      {/* Rank + recommended badge */}
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-mono font-semibold text-[#929292] dark:text-neutral-500">
          {String(rank + 1).padStart(2, '0')}
        </span>
        <div className="flex items-center gap-2">
          {isRecommended && (
            <Badge className="bg-[#F97316] hover:bg-[#EA580C] text-white text-[11px] font-semibold gap-1 px-2.5 py-0.5 rounded-full shadow-xs">
              <Star className="w-3 h-3 fill-current" />
              BEST NET RETURN
            </Badge>
          )}
          <Badge
            variant="outline"
            className="text-[11px] text-[#6A6A6A] dark:text-neutral-400 border-[#EBEBEB] dark:border-neutral-700 bg-white dark:bg-neutral-800 rounded-full px-2 py-0.5 capitalize"
          >
            {market.perishability.toLowerCase().replace('_', '-')}
          </Badge>
        </div>
      </div>

      {/* Market name + location */}
      <div>
        <h3 className="font-semibold text-lg text-[#222222] dark:text-neutral-100 leading-snug">
          {market.market_name}
        </h3>
        <p className="text-xs text-[#6A6A6A] dark:text-neutral-400 flex items-center gap-1 mt-1">
          <MapPin className="w-3 h-3 text-[#929292] dark:text-neutral-500 flex-shrink-0" />
          <span>{market.district}, {market.state}</span>
          <span>·</span>
          <span>{formatDistance(market.distance_km)}</span>
        </p>
      </div>

      {/* Net return highlight */}
      <div className="mt-4 p-3 bg-white dark:bg-neutral-800/80 rounded-[8px] border border-[#EBEBEB] dark:border-neutral-700/60">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-[#6A6A6A] dark:text-neutral-400">
          Est. Net Return
        </p>
        <p className="text-2xl font-bold text-[#222222] dark:text-neutral-50 tracking-tight mt-0.5">
          {formatINR(market.net_return)}
        </p>
      </div>

      {/* Financial breakdown */}
      <div className="mt-3.5 grid grid-cols-3 gap-2 text-xs border-t border-[#EBEBEB] dark:border-neutral-800 pt-3">
        <div>
          <Tooltip>
            <TooltipTrigger asChild>
              <span className="text-[#6A6A6A] dark:text-neutral-400 font-medium cursor-help flex items-center gap-0.5">
                Price <Info className="w-2.5 h-2.5 text-[#929292]" />
              </span>
            </TooltipTrigger>
            <TooltipContent>
              <p className="text-xs">Modal price per quintal in this mandi</p>
            </TooltipContent>
          </Tooltip>
          <p className="font-semibold text-[#222222] dark:text-neutral-200 mt-0.5">
            {formatINR(market.modal_price_per_quintal)}
          </p>
          <p className="text-[10px] text-[#929292] dark:text-neutral-500">per quintal</p>
        </div>

        <div>
          <Tooltip>
            <TooltipTrigger asChild>
              <span className="text-[#6A6A6A] dark:text-neutral-400 font-medium cursor-help flex items-center gap-0.5">
                <Truck className="w-3 h-3 text-[#929292] inline" /> Transport
              </span>
            </TooltipTrigger>
            <TooltipContent>
              <p className="text-xs">
                {market.distance_km === 0
                  ? 'At your location — ₹0 transport cost'
                  : `₹2.0/q/km × ${market.distance_km} km × ${market.quantity_quintals} q`}
              </p>
            </TooltipContent>
          </Tooltip>
          <p className="font-semibold text-[#222222] dark:text-neutral-200 mt-0.5">
            {formatINR(market.transport_cost)}
          </p>
        </div>

        <div>
          <Tooltip>
            <TooltipTrigger asChild>
              <span className="text-[#6A6A6A] dark:text-neutral-400 font-medium cursor-help flex items-center gap-0.5">
                Gross Rev.
              </span>
            </TooltipTrigger>
            <TooltipContent>
              <p className="text-xs">
                {formatINR(market.modal_price_per_quintal)} × {market.quantity_quintals} quintals
              </p>
            </TooltipContent>
          </Tooltip>
          <p className="font-semibold text-[#222222] dark:text-neutral-200 mt-0.5">
            {formatINR(market.gross_revenue)}
          </p>
        </div>
      </div>

      {/* Trend indicators */}
      <div className="mt-3 pt-3 border-t border-[#EBEBEB] dark:border-neutral-800 flex items-center justify-between gap-2 flex-wrap">
        <div>
          <p className="text-[10px] text-[#929292] dark:text-neutral-500 mb-1">7-day trend</p>
          <TrendChip pct={market.trend_7d_percent} direction={market.trend_7d_direction} label="7-day" />
        </div>
        <div>
          <p className="text-[10px] text-[#929292] dark:text-neutral-500 mb-1">30-day trend</p>
          <TrendChip pct={market.trend_30d_percent} direction={market.trend_30d_direction} label="30-day" />
        </div>
      </div>

      {/* Data freshness */}
      <div className="mt-3 pt-2.5 border-t border-[#EBEBEB] dark:border-neutral-800 flex items-center justify-between text-[11px] text-[#6A6A6A] dark:text-neutral-400">
        <span className="flex items-center gap-1">
          <Calendar className="w-3 h-3 text-[#929292] dark:text-neutral-500" />
          Data: {formatDate(market.data_date)}
        </span>
        <span>{formatDataAge(market.data_age_days)}</span>
      </div>
    </article>
  );
}
