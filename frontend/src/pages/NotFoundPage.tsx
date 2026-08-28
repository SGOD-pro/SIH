// src/pages/NotFoundPage.tsx
import { Link } from 'react-router-dom';
import { Sprout, ArrowLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';

export function NotFoundPage() {
  return (
    <main className="min-h-[60vh] flex flex-col items-center justify-center py-20 text-center animate-fade-in">
      <div className="w-16 h-16 rounded-full bg-[#FFEDD5] flex items-center justify-center mb-6">
        <Sprout className="w-8 h-8 text-[#F97316]" />
      </div>
      <p className="text-[11px] font-bold tracking-widest uppercase text-[#929292] mb-3">404</p>
      <h1 className="text-2xl font-bold text-[#222222]">Page not found</h1>
      <p className="text-[#6A6A6A] mt-2 max-w-sm">
        This field is empty. The page you&apos;re looking for doesn&apos;t exist.
      </p>
      <Button asChild className="mt-8 bg-[#F97316] hover:bg-[#EA580C] text-white rounded-[8px]">
        <Link to="/">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Market Intelligence
        </Link>
      </Button>
    </main>
  );
}
