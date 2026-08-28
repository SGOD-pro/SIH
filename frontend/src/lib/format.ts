// src/lib/format.ts
// Formatting helpers for currency, distances, percentages, dates

export function formatINR(amount: number): string {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatDistance(km: number): string {
  if (km < 0.05) return 'At your location';
  if (km < 1) return '< 1 km away';
  return `${km.toFixed(1)} km`;
}

export function formatTrend(pct: number | null): string {
  if (pct === null) return 'N/A';
  const rounded = Math.round(pct * 10) / 10;
  if (Math.abs(rounded) === 0) return '0.0%';
  const sign = pct > 0 ? '+' : '';
  return `${sign}${pct.toFixed(1)}%`;
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

export function formatDataAge(days: number | null): string {
  if (days === null) return 'No date';
  if (days === 0) return 'Today';
  if (days === 1) return '1d ago';
  return `${days}d ago`;
}

export function trendLabel(direction: string): string {
  switch (direction) {
    case 'UP': return 'Prices rising';
    case 'DOWN': return 'Prices falling';
    case 'FLAT': return 'Prices stable';
    default: return 'Insufficient data';
  }
}
