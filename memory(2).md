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

Preferred:

```text
Bhashini
```

Flow:

```text
Speech
 ↓
ASR
 ↓
structured request
 ↓
same Recommendation Service
 ↓
structured result
 ↓
Translation / TTS
 ↓
Speech
```

Voice never uses an independent decision algorithm.

---

# 10. Deployment

Frontend:

```text
React + TypeScript
Vercel
```

Backend:

```text
FastAPI + Python
AWS Lambda
API Gateway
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
docs/
├── project.md
├── project-requirement.md
├── architecture.md
├── boundary.md
├── rules.md
├── folder-structure.md
├── project-picture.md
├── decision.md
├── phases.md
├── api.md
├── design.md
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
