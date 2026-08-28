// src/pages/ErrorPage.tsx
import { useRouteError, Link, isRouteErrorResponse } from 'react-router-dom';
import { AlertTriangle, ArrowLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';

export function ErrorPage() {
  const error = useRouteError();
  const message = isRouteErrorResponse(error)
    ? error.statusText
    : error instanceof Error
    ? error.message
    : 'An unexpected error occurred.';

  return (
    <main className="min-h-[60vh] flex flex-col items-center justify-center py-20 text-center animate-fade-in">
      <div className="w-16 h-16 rounded-full bg-[#FFF1ED] flex items-center justify-center mb-6">
        <AlertTriangle className="w-8 h-8 text-[#C13515]" />
      </div>
      <h1 className="text-2xl font-bold text-[#222222]">Something went wrong</h1>
      <p className="text-[#6A6A6A] mt-2 max-w-sm text-sm">
        We couldn&apos;t load this page. Your saved data may still be available.
      </p>
      <p className="mt-3 text-xs text-[#929292] font-mono bg-[#F7F7F7] px-3 py-1.5 rounded-[6px] max-w-md truncate">
        {message}
      </p>
      <Button asChild className="mt-8 bg-[#F97316] hover:bg-[#EA580C] text-white rounded-[8px]">
        <Link to="/">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Home
        </Link>
      </Button>
    </main>
  );
}
