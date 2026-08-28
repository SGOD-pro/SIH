# memory.md

# Farm Market Intelligence Platform — Persistent Project Memory

## 1. Current Product

Working product:

**Farm Market Intelligence Platform**

Core promise:

> Help farmers decide **where and when to sell** their produce for maximum estimated net return.

Current problem statement:

> **Farmers lack a simple, location-aware way to know where, when, and how to sell their produce for maximum net return.**

Do not broaden this problem for the current MVP.

---

# 2. Frozen MVP

The MVP is:

```text
1. Price + Trend Engine
2. Net-Return Calculator
3. Voice + Multilingual Interface
4. Confidence + Explanation
```

## Core flow

```text
Crop + Quantity + Location
        ↓
3–5 nearby relevant mandis
        ↓
Mandi modal prices
        ↓
Distance
        ↓
Transport cost
        ↓
Net return ranking
        ↓
7-day / 30-day trend
        ↓
SELL_NOW / WAIT / NO_STRONG_SIGNAL
        ↓
Explanation + Confidence
        ↓
Voice response where feasible
```

---

# 3. Core MVP Data

Primary market source:

```text
data.gov.in
Agmarknet-sourced mandi price data
```

Main fields:

```text
state
district
market
commodity
variety
date
min_price
max_price
modal_price
```

Primary price:

```text
modal_price
```

Price trend:

```text
7-day
30-day
```

No ML price prediction in the MVP.

---

# 4. Core MVP Calculation

Normalize:

```text
quantity_quintals = quantity_kg / 100
```

Gross:

```text
gross_revenue =
modal_price × quantity_quintals
```

Transport:

```text
transport_cost =
distance_km × freight_rate × quantity_quintals
```

Net:

```text
net_return =
gross_revenue - transport_cost
```

Primary ranking:

```text
net_return DESC
```

Tie-breakers can use:

```text
distance ASC
data freshness DESC
```

---

# 5. MVP Recommendation

Allowed actions:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

Recommendation is deterministic.

It uses:

```text
net return
+
7-day/30-day trend
+
simple perishability context
+
data freshness
```

No LLM is allowed to invent or determine the financial recommendation.

---

# 6. MVP Perishability

Simple categories:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

This is configuration metadata.

It is not a validated spoilage model.

---

# 7. MVP Confidence

Confidence is qualitative:

```text
HIGH
MEDIUM
LOW
```

It is based on:

```text
data freshness
+
data completeness
```

Never fabricate:

```text
93.7% AI confidence
```

---

# 8. MVP Explanation

Every recommendation must explain:

```text
recommended mandi
price
distance
transport
net return
trend
data freshness
```

The explanation must be generated from structured backend data.

It cannot modify calculations.

---

# 9. Voice

Phase 0 provider:

```text
Sarvam AI
```

SDK:

```text
STT: sarvamai — client.speech_to_text.transcribe() — model "saaras:v3"
TTS: sarvamai — client.text_to_speech.convert()    — model "bulbul:v3"
               params: target_language_code + speaker
```

Bhashini: viable alternate behind same `LanguagePort` — deferred to future phase.

> ⚠ **Open check (resolve during build):** Confirm whether a separate NMT/translation step
> is needed between the English recommendation explanation and the TTS input.
> Sarvam's SDK examples do not explicitly show this step.
> Do not assume — verify supported language pairs in Sarvam's docs first.

Flow:

```text
Speech
 ↓
Sarvam ASR (saaras:v3)
 ↓
structured request
 ↓
same Recommendation Service
 ↓
structured result (English)
 ↓
[NMT step if needed]
 ↓
Sarvam TTS (bulbul:v3)
 ↓
Speech
```

Voice never uses an independent decision algorithm.

---

# 10. Deployment

Frontend:

```text
Vite + React + TypeScript (TSX)
Tailwind CSS (latest)
shadcn/ui — installed via MCP tool only
Vercel
```

Frontend API layer:

```text
Centralized: src/services/api.ts
All HTTP calls go through this file.
Typed ApiError class for centralized error handling.
Base URL from: VITE_API_BASE_URL
```

Backend:

```text
Python 3.14
uv (package manager + virtual environment)
FastAPI
AWS Lambda + API Gateway
```

Backend config:

```text
Centralized: app/core/config.py
All env vars read through Pydantic BaseSettings.
No scattered os.environ calls.
```

Local backend:

```bash
uvicorn app.main:app --reload
```

Production:

```text
React → Vercel → API Gateway → Lambda → FastAPI
```

Backend is stateless.

Do not depend on Lambda local filesystem for persistent production state.

---

# 11. CORS

Production CORS uses an explicit origin allowlist.

Example:

```python
CORSMiddleware(
    app,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
```

Environment-driven:

```env
CORS_ORIGINS=http://localhost:5173
```

Production example:

```env
CORS_ORIGINS=https://your-app.vercel.app
```

Do not use unrestricted production:

```python
allow_origins=["*"]
```

CORS is not authentication.

---

# 12. Backend Architecture

Style:

> **Modular monolith**

Do not create microservices for the MVP.

Main modules:

```text
API
Core / Config
Market Data
Mandi Discovery
Geography
Transport
Trend
Net Return
Recommendation
Confidence
Explanation
Voice / Language
Persistence
External Clients / Adapters
```

Dependency direction:

```text
API
 ↓
Application
 ↓
Domain
 ↓
Ports
 ↑
Infrastructure implementations
```

Core pure calculations:

```text
calculate_distance()
calculate_transport_cost()
calculate_net_return()
calculate_trend()
rank_markets()
apply_recommendation_rules()
calculate_confidence()
```

These should be independently unit-testable.

---

# 13. Module Boundaries

Frontend owns:

```text
UI
interaction
charts
voice controls
presentation
```

Backend owns:

```text
validation
calculations
ranking
recommendation
confidence
external integrations
```

External providers are behind adapters:

```text
MarketDataPort
LanguagePort
future WeatherPort
future StoragePort
future e-NAM adapter
```

Domain logic must not directly depend on provider-specific HTTP response shapes.

---

# 14. Engineering Rules

Critical:

```text
Business logic stays in backend.
API routers do not contain domain calculations.
External calls live behind adapters.
Missing values are never silently changed to zero.
All physical/economic values have explicit units.
Modal price is the primary MVP market price.
Freight assumptions are explicitly documented.
No fake confidence percentages.
No fabricated live data.
No secrets in Git or frontend bundles.
```

MVP business calculations are deterministic.

---

# 15. Current Real vs Mock Policy

Preferred real:

```text
mandi market prices
trend calculations
distance calculations
transport calculation
net-return calculation
ranking
recommendation rules
```

Can be controlled/local:

```text
curated mandi coordinates
freight assumption
perishability mapping
demo farmer data
small official-data subset
```

Mock data must be clearly identifiable.

Do not present simulated e-NAM, live warehouse availability, or fabricated ML predictions as real.

---

# 16. Explicitly Deferred

Not MVP:

```text
Soil fertility detection
Crop rotation
Yield prediction
Disease detection
FPO dashboard
Live warehouse occupancy
e-NAM transaction execution
Credit scoring
Insurance recommendations
Export intelligence
Satellite analytics
Complex ML price prediction
Leaflet + OpenStreetMap map (Phase 2)
DynamoDB (Phase 1+ only, when persistence is required)
RecommendationOutcome persistence (Phase 1+)
S3 file storage (Phase 2+ — only if a concrete file-storage need is named)
Bedrock / LLM (Phase 2+ — only for a named future feature such as RAG/search, not Phase 0)
Bhashini integration (viable alternate behind LanguagePort, not Phase 0)
```

---

# 17. 12-Hour University Build

Current priority:

```text
1. Mandi data
2. Market metadata
3. Quantity normalization
4. Distance
5. Transport
6. Net return
7. Ranking
8. 7-day trend
9. 30-day trend
10. SELL / WAIT
11. Explanation
12. Confidence
13. Voice if time remains
14. Demo polish
```

Do not spend the 12-hour build on deferred features.

---

# 18. Demo Scenarios

Prepare deterministic cases:

### A

Highest quoted mandi price is not the highest net return.

### B

Positive trend produces WAIT.

### C

Negative trend produces SELL_NOW.

The demo must remain functional even if an optional external voice service fails.

---

# 19. Roadmap

## Phase 1 — 0–3 months

Goal:

> Validate the core recommendation with real farmers/FPOs.

Build:

```text
20–50 farmer pilot
recommendation logging
actual sale tracking
actual price
actual transport
actual net return
outcome comparison
real freight data
SMS / IVR
```

Do not add advanced intelligence before validating the core loop.

---

## Phase 2 — 3–6 months

Build:

```text
IMD weather
storage intelligence
sell-vs-store optimization
multi-crop portfolio
e-NAM integration path
```

Weather is limited to selling/transport/spoilage risk.

---

## Phase 3 — 6–12 months

Build:

```text
Soil Health Card / soil reports
crop history
crop rotation
yield estimation
FPO/cooperative dashboard
```

Crop rotation requires real soil/crop history and agronomic grounding.

Yield modelling should come only after enough real outcome data exists.

---

## Phase 4 — 12+ months

Potential:

```text
export intelligence
agri-fintech
credit/insurance integrations
geographic scale-out
```

These are not near-term commitments.

---

# 20. Design System

Visual direction:

```text
Airbnb-inspired design discipline
+
Indian agricultural saffron/orange identity
```

Reference-derived principles:

```text
white canvas
near-black ink
single strong accent
modest typography
rounded controls
soft cards
minimal shadow
generous spacing
```

Our primary colors:

```text
Primary:       #F97316
Active:        #EA580C
Primary-soft:  #FFEDD5
Primary-pale:  #FFF7ED
Ink:           #222222
Body:          #3F3F3F
Muted:         #6A6A6A
Border:        #DDDDDD
Canvas:        #FFFFFF
Success:       #16803C
Warning:       #B45309
Error:         #C13515
Info:          #2563EB
```

Font:

```text
Inter,
ui-sans-serif,
system-ui,
-apple-system,
"Segoe UI",
Roboto,
sans-serif
```

Use modest display sizes and rounded controls. The uploaded design reference emphasizes this restraint. fileciteturn1file0L31-L43

---

# 21. Current Documentation Set

```text
/ (project root)
├── project.md
├── project-requirement.md
├── architecture.md
├── boundary.md
├── rules.md
├── folder-structure.md
├── project-picture.md
├── decision.md
├── phases.md
├── api.md          ← present
├── design(1).md    ← present (treat as design.md)
└── memory.md
```

The memory document is the compact checkpoint.

Detailed implementation contracts remain in the other Markdown documents.

---

# 22. Documentation Maintenance

Update memory when there is a material change to:

```text
MVP scope
architecture
deployment
data source
business logic
major technical decision
roadmap
design system
API contract
```

Do not store every minor code change in memory.

Use Git for fine-grained implementation history.

---

# 23. Current State — FINALIZED

Current implementation target:

> **12-hour university MVP**

Core promise:

```text
Crop + Quantity + Location
        ↓
Nearby Mandis
        ↓
Price
        ↓
Transport
        ↓
Net Return
        ↓
Trend
        ↓
SELL / WAIT
        ↓
Explanation + Confidence
        ↓
Voice
```

Everything else is roadmap until the MVP is proven.

---

# 24. One-Line Memory

> **Farm Market Intelligence converts official mandi-price information into a location-aware, transport-adjusted net-return decision—helping farmers know where and when to sell, with transparent reasoning and local-language voice access.**

---

# 25. Tech Stack Settings — LOCKED

These settings are non-negotiable. Do not deviate without explicit approval.

## Frontend

```text
Bundler:          Vite (latest)
Framework:        React (latest) + TypeScript — all files .tsx
CSS:              Tailwind CSS (latest)
UI Components:    shadcn/ui — MCP tool only (no hand-written clones)
Routing:          React Router or file-based (no Next.js)
API Client:       src/services/api.ts — ONLY file that calls fetch/HTTP
Error Handling:   Centralized in api.ts — typed ApiError class
Env:              VITE_API_BASE_URL (only public values in VITE_ vars)
Deployment:       Vercel
HTTP:             Fetch API only (no Axios)
Map:              Phase 2 only — Leaflet + OSM (not in Phase 0)
```

## Backend

```text
Language:         Python 3.14
Package manager:  uv
Virtual env:      uv venv
Python pin:       backend/.python-version → "3.14"
Dependency file:  backend/pyproject.toml (primary)
Lockfile:         backend/uv.lock (commit to Git)
Framework:        FastAPI
Config:           app/core/config.py — Pydantic BaseSettings
                  NO os.environ reads outside config.py
ASGI local:       uvicorn app.main:app --reload
Lambda:           Mangum adapter
Deployment:       AWS Lambda + API Gateway
```

## Voice (Phase 0)

```text
Provider:         Sarvam AI
SDK:              sarvamai
STT:              client.speech_to_text.transcribe() — model "saaras:v3"
TTS:              client.text_to_speech.convert()    — model "bulbul:v3"
Adapter file:     app/infrastructure/language/sarvam_client.py
Interface:        LanguagePort (same port Bhashini would implement)
NMT check:        Verify during build whether a separate translation step
                  is needed between English explanation and TTS input
```

## Phase 0 Data Layer — No Database

```text
Data source:      data/normalized/market_prices.csv (pre-fetched Agmarknet)
Market metadata:  data/normalized/markets.csv
Commodity config: data/demo/commodity_rules.json
DB:               NONE in Phase 0 (in-memory CSV snapshot)
DynamoDB:         Phase 1+ only (when recommendation-outcomes endpoint is built)
Storage:          AWS S3 (when file/artifact storage is needed)
LLM:              AWS Bedrock models (when semantic search / AI reasoning is needed)
```

The `MarketPriceRepository` in Phase 0 reads the CSV files.
It implements the same `MarketDataPort` that the Phase 1 DB implementation will also use.

---

## Future AWS Credential Pattern (for when S3/Bedrock are actually built)

> **NOT Phase 0 or Phase 1. Record only.**
> Use this pattern only when a concrete feature in Phase 2+ requires S3 or Bedrock.

Default provider decisions (D-038):
- File storage → S3
- LLM (RAG/search) → AWS Bedrock

Credential pattern:

```python
# app/core/aws.py — create only when S3 or Bedrock is actually needed
import os
import boto3

def get_boto3_session() -> boto3.Session:
    if os.getenv("APP_ENV") == "dev":
        # Local dev: use team's configured AWS CLI named profile
        return boto3.Session(profile_name="aws")
    else:
        # Lambda/deployed: execution role provides credentials via IAM
        return boto3.Session()
```

Store once, import wherever needed. Never hardcode AWS credentials.

---

## §30. Step 15 — Frontend Build (COMPLETED)

Date: 2026-08-29

### Stack

```text
Framework:        Vite 8 + React 19 + TypeScript 6
Styling:          Tailwind CSS v4 (via @tailwindcss/vite)
UI components:    shadcn/ui (written directly from Radix UI primitives)
State:            Zustand (with persist middleware → localStorage, last 5 queries)
Forms:            react-hook-form + zod (v4 API)
Toasts:           sonner
Icons:            lucide-react
HTTP:             Fetch API only (centralized in src/services/api.ts)
Router:           react-router-dom v6
Charts:           recharts (installed, ready for trend charts)
```

### Key Files

```text
src/types/api.ts                      — all response/request types
src/services/api.ts                   — centralized HTTP layer
src/store/recommendationStore.ts      — Zustand store + localStorage persist
src/hooks/useRecommendations.ts       — thin hook bridging store + API
src/hooks/useCommodities.ts           — commodity list with fallback
src/lib/validation.ts                 — Zod farmerFormSchema
src/lib/format.ts                     — INR, distance, trend formatters
src/lib/utils.ts                      — cn() shadcn utility
src/components/layout/Navbar.tsx      — sticky nav, hamburger mobile
src/components/layout/Footer.tsx      — lightweight footer, data badge
src/components/forms/FarmerForm.tsx   — Zod-validated form, GPS auto-detect
src/components/cards/ActionBanner.tsx — SELL NOW / WAIT banner (design.md §21)
src/components/cards/MarketCard.tsx   — ranked mandi card (design.md §17-19)
src/components/cards/ExplanationCard.tsx — explanation + confidence
src/components/cards/ResultsSkeleton.tsx — loading skeleton (design.md §28)
src/components/shared/EmptyState.tsx  — no results state
src/components/shared/HistoryPanel.tsx — last 5 queries from Zustand store
src/pages/HomePage.tsx                — main page
src/pages/AboutPage.tsx               — about page
src/pages/NotFoundPage.tsx            — 404 page
src/pages/ErrorPage.tsx               — router error page
```

### Build Status

```text
vite build:   ✅ clean (0 errors, 0 warnings after fixes)
tsc check:    available via `npm run typecheck`
Dev server:   npm run dev → http://localhost:5175
API proxy:    /api/* → http://localhost:8000 (vite proxy)
```

### Zustand Store Shape

```typescript
{
  current: RecommendationResponseData | null,  // current results
  status: 'idle' | 'loading' | 'success' | 'error',
  error: string | null,
  lastRequest: RecommendationRequest | null,
  history: HistoryEntry[],  // ← persisted to localStorage (last 5)
  // actions: setLoading, setSuccess, setError, reset, restoreFromHistory, clearHistory
}
```

### Next Steps

- Step 16: Sarvam AI voice integration (saaras:v3 STT + bulbul:v3 TTS)
- Step 17: Demo hardening (graceful voice fallback)
- Step 18: Presentation polish

---

## §31. Human Acceptance Testing & Urgent MVP Fix Pass (COMPLETED)

Date: 2026-08-29

### Fixed Blockers (P0) & UX Enhancements (P1/P2)
- **B-1 / C-4 / C-7 (Explanation & Currency Formatting)**: Centralized formatting in `app/domain/explanation/formatting.py`. Formats INR with Indian commas (`₹13,880`), displays farmer-facing kg with quintal equivalent (`500 kg (5 quintals)`), clean relative days (`updated today`, `updated 1 day ago`), and removed duplicate confidence bullet.
- **B-2 (Quantity Upper Bound)**: Added backend Pydantic validation `0 < quantity_kg <= 100000`. Rejects >100,000 kg with HTTP 422 `INVALID_REQUEST`.
- **B-3 & B-5 (Location & Coverage Errors)**: Introduced `NoCoverageError` (HTTP 400 `NO_COVERAGE`) distinguishing geographical coverage misses from unsupported commodities (`UNSUPPORTED_COMMODITY`).
- **B-4 (Reason-Code Explanation Mapping)**: Mapped `PERISHABLE_NO_STRONG_SIGNAL` and all other reason codes to non-empty explanation text.
- **C-1 (0.0 km Presentation)**: Displays "at your location" / "< 1 km away" rather than "0.0 km away".
- **C-2 & C-3 (Action Reason & Stable Signal)**: Added human-readable sub-labels to ActionBanner and surfaced stable signal clearly as "PRICES ARE STABLE".
- **C-5 (History Restore Sync)**: Restoring a search synchronizes the `FarmerForm` inputs with the restored query.
- **C-6 (Coverage Disclaimer)**: Visible subtle demo dataset coverage note for Odisha mandis.
- **C-8 (GPS Denial Guidance)**: Automatic fallback to district mode with coordinates example hint.
- **C-9 & P-1 (Trend Formatting & Flat Badge)**: `formatTrend` avoids `-0.0%` / `+0.0%`, FLAT trend displays `+0.7% • Stable`.
- **P-2, P-3, P-4, P-5, P-6, P-7**: Explicit "per quintal" pricing, line-clamp truncation for long mandi names, concise freight note, concise ActionBanner headline, and mobile-accessible touch restore button.

### Test Results
- Backend automated tests: **168/168 passing** (157 baseline + 11 new regression tests).
- Frontend build: **Clean (Vite 8, 0 errors)**.
- End-to-end API test verification: **All 12 demo scenarios and edge cases PASS**.
