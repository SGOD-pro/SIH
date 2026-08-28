// src/pages/AboutPage.tsx
import { Sprout, Database, Code2, Users } from 'lucide-react';

export function AboutPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 md:px-6 py-12 animate-fade-in">
      <h1 className="text-2xl font-bold text-[#222222] mb-2">About MandiIntel</h1>
      <p className="text-[#6A6A6A] mb-8">
        Farm Market Intelligence Platform — built for SIH 2026.
      </p>

      <div className="space-y-6">
        {[
          {
            icon: Sprout,
            title: 'Our Mission',
            body: 'Help farmers in Odisha and across India make data-driven decisions about when and where to sell their produce — using net return, not just quoted price.',
          },
          {
            icon: Database,
            title: 'Data Source',
            body: 'Market price data is sourced from data.gov.in / Agmarknet (Government of India). Prices are in INR per quintal.',
          },
          {
            icon: Code2,
            title: 'How It Works',
            body: 'The platform ranks nearby mandis by estimated net return after transport costs. Price trends determine whether to sell now or wait. Confidence is based on data freshness.',
          },
          {
            icon: Users,
            title: 'Team',
            body: 'Developed by a university team for Smart India Hackathon 2026. Phase 0 uses pre-fetched Agmarknet snapshot data. Live API integration is planned for Phase 1.',
          },
        ].map(({ icon: Icon, title, body }) => (
          <div key={title} className="flex gap-4 p-5 rounded-[14px] border border-[#EBEBEB] bg-white">
            <div className="w-9 h-9 rounded-[8px] bg-[#FFEDD5] flex items-center justify-center flex-shrink-0">
              <Icon className="w-5 h-5 text-[#F97316]" />
            </div>
            <div>
              <h3 className="font-semibold text-[#222222]">{title}</h3>
              <p className="text-sm text-[#6A6A6A] mt-1 leading-relaxed">{body}</p>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
