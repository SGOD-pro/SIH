// src/components/shared/HistoryPanel.tsx
// Shows the last 5 queries from zustand persisted store — P-7, C-5
import { Clock, RotateCcw, Trash2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useRecommendations } from '@/hooks/useRecommendations';
import type { HistoryEntry } from '@/store/recommendationStore';
import { formatINR } from '@/lib/format';

interface HistoryPanelProps {
  onRestore: (entry: HistoryEntry) => void;
}

function relTime(ts: number): string {
  const diff = Date.now() - ts;
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export function HistoryPanel({ onRestore }: HistoryPanelProps) {
  const { history, restoreFromHistory, clearHistory } = useRecommendations();

  if (history.length === 0) return null;

  const handleRestore = (entry: HistoryEntry) => {
    restoreFromHistory(entry);
    onRestore(entry);
  };

  return (
    <div className="mt-4 rounded-[14px] border border-border bg-card overflow-hidden transition-colors duration-200" id="history-panel">
      <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-muted/40">
        <div className="flex items-center gap-2 text-sm font-medium text-foreground">
          <Clock className="w-4 h-4 text-muted-foreground" />
          Recent Searches
        </div>
        <button
          onClick={clearHistory}
          className="text-xs text-muted-foreground hover:text-destructive flex items-center gap-1 transition-colors"
          aria-label="Clear history"
        >
          <Trash2 className="w-3 h-3" />
          Clear
        </button>
      </div>
      <ul className="divide-y divide-border">
        {history.map(entry => (
          <li
            key={entry.id}
            className="flex items-center justify-between px-4 py-3 hover:bg-muted/60 transition-colors group"
          >
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium text-foreground truncate">
                {entry.request.commodity} · {entry.request.quantity_kg} kg
              </p>
              <p className="text-xs text-muted-foreground mt-0.5 truncate">
                Best: {entry.response.recommendation.market_name} ·{' '}
                {formatINR(entry.response.recommendation.net_return)} · {relTime(entry.timestamp)}
              </p>
            </div>
            {/* P-7: Always visible on mobile touchscreens, subtle on desktop hover */}
            <Button
              variant="ghost"
              size="sm"
              className="ml-3 flex-shrink-0 opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity text-primary hover:text-primary hover:bg-accent"
              onClick={() => handleRestore(entry)}
              aria-label="Restore this search"
            >
              <RotateCcw className="w-3.5 h-3.5 mr-1.5" />
              Restore
            </Button>
          </li>
        ))}
      </ul>
    </div>
  );
}
