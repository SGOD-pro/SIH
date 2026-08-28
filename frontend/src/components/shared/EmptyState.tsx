// src/components/shared/EmptyState.tsx
import { Search } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface EmptyStateProps {
  onReset?: () => void;
  message?: string;
}

export function EmptyState({ onReset, message }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center animate-fade-in">
      <div className="w-16 h-16 rounded-full bg-[#F7F7F7] flex items-center justify-center mb-5">
        <Search className="w-7 h-7 text-[#929292]" />
      </div>
      <h3 className="text-lg font-semibold text-[#222222]">No nearby mandi data found</h3>
      <p className="text-sm text-[#6A6A6A] mt-2 max-w-sm">
        {message ?? 'Try a broader location or another commodity.'}
      </p>
      {onReset && (
        <Button
          onClick={onReset}
          className="mt-6 bg-[#F97316] hover:bg-[#EA580C] text-white rounded-[8px]"
        >
          Try Another Search
        </Button>
      )}
    </div>
  );
}
