// src/components/cards/ResultsSkeleton.tsx
// Loading skeleton for the results section — design.md §28
import { Skeleton } from '@/components/ui/skeleton';

export function ResultsSkeleton() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true" aria-label="Loading results…">
      {/* Action banner skeleton */}
      <div className="rounded-[14px] border border-[#EBEBEB] p-5 md:p-6">
        <div className="flex items-center gap-4">
          <Skeleton className="w-12 h-12 rounded-xl" />
          <div className="flex-1 space-y-2">
            <Skeleton className="h-5 w-24 rounded-full" />
            <Skeleton className="h-4 w-48" />
            <Skeleton className="h-4 w-36" />
          </div>
          <Skeleton className="h-8 w-24 hidden sm:block" />
        </div>
      </div>

      {/* Market cards skeleton */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {[0, 1, 2].map(i => (
          <div key={i} className="rounded-[14px] border border-[#EBEBEB] p-5 space-y-4">
            <div className="flex justify-between">
              <Skeleton className="h-3 w-6" />
              <Skeleton className="h-5 w-28 rounded-full" />
            </div>
            <Skeleton className="h-5 w-32" />
            <Skeleton className="h-4 w-40" />
            <div className="p-4 bg-[#F7F7F7] rounded-[10px] space-y-2">
              <Skeleton className="h-3 w-24" />
              <Skeleton className="h-8 w-28" />
            </div>
            <div className="grid grid-cols-3 gap-3">
              {[0, 1, 2].map(j => (
                <div key={j} className="space-y-1.5">
                  <Skeleton className="h-3 w-12" />
                  <Skeleton className="h-5 w-16" />
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Explanation skeleton */}
      <div className="rounded-[14px] border border-[#EBEBEB] bg-white p-5 md:p-6 space-y-3">
        <Skeleton className="h-5 w-44" />
        {[0, 1, 2, 3].map(i => (
          <div key={i} className="flex items-start gap-2.5">
            <Skeleton className="w-4 h-4 rounded-full flex-shrink-0 mt-0.5" />
            <Skeleton className={`h-4 ${i % 2 === 0 ? 'w-3/4' : 'w-2/3'}`} />
          </div>
        ))}
      </div>
    </div>
  );
}
