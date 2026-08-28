// src/pages/HomePage.tsx
import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { BarChart3, Shield, Zap } from 'lucide-react';
import { Separator } from '@/components/ui/separator';
import { FarmerForm } from '@/components/forms/FarmerForm';
import { ActionBanner } from '@/components/cards/ActionBanner';
import { MarketCard } from '@/components/cards/MarketCard';
import { ExplanationCard } from '@/components/cards/ExplanationCard';
import { ResultsSkeleton } from '@/components/cards/ResultsSkeleton';
import { EmptyState } from '@/components/shared/EmptyState';
import { HistoryPanel } from '@/components/shared/HistoryPanel';
import { useRecommendations } from '@/hooks/useRecommendations';
import type { RecommendationRequest } from '@/types/api';
import type { HistoryEntry } from '@/store/recommendationStore';

const VALUE_PROPS = [
  {
    icon: BarChart3,
    title: 'Net Return, Not Just Price',
    body: 'We subtract transport costs from every mandi so you compare what you actually earn.',
  },
  {
    icon: Zap,
    title: 'Sell Now or Wait?',
    body: 'Price trend signals tell you whether to move your crop today or hold for a better price.',
  },
  {
    icon: Shield,
    title: 'Honest Confidence',
    body: 'Every recommendation shows data age and confidence level — no fake AI percentages.',
  },
];

export function HomePage() {
  const { data, status, error, fetch, reset } = useRecommendations();
  const [activeRequest, setActiveRequest] = useState<RecommendationRequest | null>(null);

  const isLoading = status === 'loading';
  const hasResults = status === 'success' && data !== null;
  const hasError = status === 'error';

  useEffect(() => {
    if (hasError && error) {
      toast.error(error, { description: 'Check your input and try again.' });
    }
  }, [hasError, error]);

  const handleSubmit = async (req: RecommendationRequest) => {
    setActiveRequest(req);
    await fetch(req);
    requestAnimationFrame(() => {
      document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  };

  const handleRestore = (entry: HistoryEntry) => {
    setActiveRequest(entry.request);
    requestAnimationFrame(() => {
      document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  };

  const handleReset = () => {
    setActiveRequest(null);
    reset();
  };

  return (
    <main className="bg-background text-foreground transition-colors duration-200">
      {/* ── Hero ── */}
      <section className="bg-background pt-12 pb-10 md:pt-16 md:pb-14 transition-colors duration-200">
        <div className="max-w-6xl mx-auto px-4 md:px-6">
          <div className="max-w-2xl mb-8 md:mb-10">
            <h1 className="text-[28px] md:text-[32px] font-bold text-foreground leading-tight">
              Where should you sell today?
            </h1>
            <p className="mt-3 text-lg text-muted-foreground leading-relaxed">
              Compare nearby mandis by your expected net return —{' '}
              <span className="text-foreground font-medium">not just price</span>.
              Transport costs included.
            </p>
          </div>

          {/* Form */}
          <FarmerForm onSubmit={handleSubmit} isLoading={isLoading} activeRequest={activeRequest} />

          {/* History */}
          <HistoryPanel onRestore={handleRestore} />
        </div>
      </section>

      {/* ── Value props (idle only) ── */}
      {status === 'idle' && (
        <section className="py-12 bg-muted/40 transition-colors duration-200">
          <div className="max-w-6xl mx-auto px-4 md:px-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {VALUE_PROPS.map(({ icon: Icon, title, body }) => (
                <div
                  key={title}
                  className="bg-card rounded-[14px] border border-border p-5 hover:border-primary transition-colors duration-200"
                >
                  <div className="w-9 h-9 rounded-[8px] bg-secondary flex items-center justify-center mb-3">
                    <Icon className="w-5 h-5 text-secondary-foreground" />
                  </div>
                  <h3 className="font-semibold text-foreground text-base">{title}</h3>
                  <p className="text-sm text-muted-foreground mt-1.5 leading-relaxed">{body}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ── Results ── */}
      {(isLoading || hasResults || hasError) && (
        <section id="results-section" className="py-12">
          <div className="max-w-6xl mx-auto px-4 md:px-6">

            {/* Loading skeleton */}
            {isLoading && <ResultsSkeleton />}

            {/* Error state */}
            {hasError && (
              <div className="rounded-[14px] border border-destructive/30 bg-destructive/10 p-5 animate-fade-in">
                <p className="font-semibold text-destructive text-sm">
                  We couldn&apos;t load market prices right now
                </p>
                <p className="text-sm text-muted-foreground mt-1">{error}</p>
                <button
                  onClick={handleReset}
                  className="mt-3 text-sm font-medium text-primary hover:underline"
                >
                  Try another search
                </button>
              </div>
            )}

            {/* Success results */}
            {hasResults && data && (
              <div className="space-y-8 animate-slide-up">
                {/* Query breadcrumb */}
                <div className="flex items-center gap-2 flex-wrap text-sm text-muted-foreground">
                  <span className="font-medium text-foreground">{data.query.commodity}</span>
                  <span>·</span>
                  <span>
                    {data.query.quantity_kg} kg ({data.query.quantity_quintals} q)
                  </span>
                  {data.query.location && (
                    <>
                      <span>·</span>
                      <span>
                        {data.query.location.latitude.toFixed(3)},&nbsp;
                        {data.query.location.longitude.toFixed(3)}
                      </span>
                    </>
                  )}
                  {data.query.district && (
                    <>
                      <span>·</span>
                      <span>{data.query.district}</span>
                    </>
                  )}
                  <button
                    onClick={handleReset}
                    className="ml-2 text-primary font-medium hover:underline transition-colors"
                  >
                    New search
                  </button>
                </div>

                {/* SELL NOW / WAIT / PRICES ARE STABLE banner */}
                <ActionBanner
                  action={data.recommendation.action}
                  marketName={data.recommendation.market_name}
                  netReturn={data.recommendation.net_return}
                  reason={data.explanation}
                />

                {/* Ranked market cards */}
                {data.markets.length === 0 ? (
                  <EmptyState onReset={handleReset} />
                ) : (
                  <div>
                    <h2 className="text-base font-semibold text-foreground mb-4">
                      Nearby Mandis — Ranked by Net Return
                    </h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {data.markets.map((m, i) => (
                        <MarketCard
                          key={m.market_id}
                          market={m}
                          rank={i + 1}
                          isRecommended={m.market_id === data.recommendation.market_id}
                        />
                      ))}
                    </div>
                  </div>
                )}

                <Separator className="bg-border" />

                {/* Explanation + confidence */}
                <ExplanationCard
                  explanation={data.explanation}
                  confidence={data.confidence}
                  freightNote={data.freight_rate_note}
                />
              </div>
            )}
          </div>
        </section>
      )}
    </main>
  );
}
