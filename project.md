# AI Farm Market Intelligence Advisor

> SIH 2026 project baseline — MVP-first architecture and scope.

## 1. Project Overview

The **AI Farm Market Intelligence Advisor** helps farmers decide **where and when to sell their produce for the highest expected net return**, rather than simply showing the highest mandi price.

The system combines public mandi price data, location/distance, transport-cost estimation, recent price trends, and a simple storage/perishability rule. It converts fragmented market information into a clear, location-aware selling recommendation that can be delivered through a multilingual and voice-first interface.

### Core promise

> **Existing systems show farmers market prices. This system converts those prices into an estimated net-return comparison and a practical sell-now/wait recommendation.**

---

## 2. Problem

Farmers often sell produce at suboptimal prices because comparing nearby mandis is difficult. A mandi may display a higher price but still produce a lower farmer return after transport and other costs. Prices also change over time, while many farmers face barriers in interpreting raw market tables.

The project therefore focuses on the narrower and more defensible problem of converting market data into an actionable selling decision.

### Problem statement

> **Farmers lack a simple, location-aware way to know where, when, and how to sell their produce for maximum net return.**

---

## 3. Product Scope

### In scope for the MVP

1. Mandi price retrieval from Agmarknet-sourced public data through `data.gov.in` where available.
2. 7-day and 30-day transparent price-trend calculation.
3. Nearby mandi discovery for the selected commodity.
4. Distance calculation between farmer location and mandi.
5. Transport-cost estimation using a documented configurable freight assumption.
6. Net-return calculation.
7. Ranking of the top 3–5 mandi options.
8. Simple sell-now / wait recommendation based on recent price trend.
9. Crop perishability/storage-risk flag.
10. Plain-language explanation of why a recommendation was made.
11. Confidence label based on data freshness and completeness, not fabricated model probabilities.
12. Voice/multilingual interaction, using Sarvam AI (sarvamai SDK) for Phase 0. Bhashini remains a viable alternate behind the same `LanguagePort` for future phases.

### Explicitly out of MVP scope

The following are **not** part of the 12-hour university MVP and must not be allowed to consume MVP implementation time:

- Soil diagnosis or camera-based NPK estimation.
- Crop-rotation advisory.
- Yield prediction.
- Crop-disease computer vision.
- Live e-NAM selling/transaction execution.
- Live warehouse occupancy/availability.
- FPO management dashboard.
- Credit scoring or insurance underwriting.
- Export-demand intelligence.
- Complex ML price forecasting.
- Large agentic multi-agent systems.

These belong to later product phases only.

---

## 4. MVP User Journey

```text
Farmer
  |
  | Crop + quantity + location + language
  v
Market Data Engine
  |
  | Match commodity and recent prices
  v
Nearby Mandi Finder
  |
  | Select 3–5 relevant mandis
  v
Distance + Transport Engine
  |
  | Calculate estimated logistics cost
  v
Net Return Engine
  |
  | Gross revenue - transport - applicable storage cost
  v
Trend Engine
  |
  | 7-day + 30-day movement
  v
Decision Engine
  |
  | SELL NOW / WAIT + target mandi
  v
Explanation + Confidence
  |
  v
Voice / Multilingual Response
```

---

## 5. Core Product Logic

The MVP deliberately uses **simple, explainable calculations** rather than pretending to have sophisticated prediction models.

### 5.1 Gross revenue

```text
quantity_quintal = quantity_kg / 100

gross_revenue = modal_price_per_quintal * quantity_quintal
```

### 5.2 Transport cost

```text
transport_cost = distance_km * freight_rate_per_quintal_km * quantity_quintal
```

### 5.3 Net return

```text
net_return = gross_revenue - transport_cost - applicable_storage_cost
```

The exact storage-cost treatment depends on whether the decision is simply sell-now or whether a wait/storage scenario is being considered.

### 5.4 Trend

Use transparent historical comparison:

```text
trend_7d  = percentage change over the 7-day window
trend_30d = percentage change over the 30-day window
```

No ML model is required for the MVP trend signal.

### 5.5 Decision

The decision engine combines:

- highest estimated net return,
- recent price direction,
- data freshness,
- perishability/storage flag.

The recommendation must remain explainable and auditable.

---

## 6. Product Differentiation

The project does **not** claim that mandi-price data is unique. Government and private platforms already expose market prices and agricultural information.

The narrower differentiation is:

### Raw price → farmer economics → action

The MVP adds three practical layers around existing market data:

```text
1. Net return instead of raw price
2. Voice-first access instead of dashboard-only access
3. Explicit confidence + explanation instead of false certainty
```

The product is therefore an **interpretation and decision layer**, not another mandi-price database.

---

## 7. Data Strategy

The project follows a strict **real-first, mock-when-necessary** rule.

### Real / preferred sources

- `data.gov.in` / Agmarknet-sourced mandi price data.
- Official public mandi information where accessible.
- Sarvam AI for Phase 0 STT/TTS (sarvamai SDK, `saaras:v3` ASR, `bulbul:v3` TTS).
- Bhashini: viable alternate behind same `LanguagePort`, not Phase 0.
- Later: IMD weather data.
- Later: official warehouse/WDRA registry data.
- Later: e-NAM integration subject to access and platform requirements.

### Mock / controlled demo data

Mock data is acceptable when the live source is unavailable or unsuitable for a short hackathon demo, provided the UI clearly identifies simulated data.

Examples:

- Curated coordinates for a small demo set of mandis.
- Configurable freight assumptions.
- Crop perishability categories.
- Demo warehouse availability.
- Simulated e-NAM submission flow.

### Rule

Never present a mock value as a live government value.

Never fabricate ML confidence percentages.

---

## 8. Backend Responsibility

The backend owns all business logic and external data access.

The React frontend must not independently calculate core financial or recommendation logic.

### Backend responsibilities

```text
API validation
Authentication/authorization when introduced
CORS policy
Market data access
Data normalization
Mandi filtering
Distance calculation
Transport estimation
Net-return calculation
Trend calculation
Decision rules
Confidence calculation
Explanation generation
Sarvam AI integration (Phase 0 STT/TTS)
Logging/error handling
```

### Frontend responsibilities

```text
User input
Language/voice controls
Loading/error states
Mandi comparison UI
Recommendation UI
Charts/visualizations
Explanation presentation
Responsive/mobile-first interaction
```

---

## 9. Recommended System Boundary

The application boundary is deliberately narrow:

```text
                         EXTERNAL WORLD

     data.gov.in / Agmarknet ----┐
                                  |
     Sarvam AI (Phase 0) ---------|----> FastAPI Backend
                                  |
     IMD (future) ---------------|
                                  |
     WDRA (future) --------------|
                                  |
     e-NAM (future) -------------|

                         -----------------
                         | APPLICATION    |
                         | BOUNDARY       |
                         |               |
                         | FastAPI        |
                         | Business logic |
                         | Data adapters  |
                         | Decision rules |
                         -----------------
                                  |
                                  v
                              React App
```

Detailed module boundaries are defined separately in `architecture.md` and `boundary.md`.

---

## 10. Deployment Target

The planned production-oriented stack is:

```text
React / Next.js frontend
        |
        v
Vercel

FastAPI backend
        |
        v
AWS Lambda + API Gateway
```

The frontend communicates with the backend through HTTPS APIs. The backend is the only component responsible for protected API keys and government/public data integrations.

Deployment-specific details, environment variables, CORS configuration, Lambda packaging, and Vercel settings belong in `project-requirement.md` and `rules.md`.

---

## 11. Technology Principles

### Keep the MVP boring where boring is reliable

- Deterministic Python calculations over unnecessary ML.
- Small, testable service modules.
- External APIs behind adapters.
- Environment-driven configuration.
- No API secrets in React.
- No business rules duplicated between frontend and backend.
- No hard-coded production credentials.
- Every external dependency must have a clear fallback strategy for the hackathon demo.

### AI usage principle

LLM/AI should **not** be the source of truth for arithmetic.

Use deterministic backend logic for:

```text
prices
units
distance
transport
net return
trend
ranking
thresholds
confidence
```

Use AI primarily for:

```text
natural-language interaction
voice workflow
multilingual explanation
future intelligent orchestration
```

---

## 12. MVP Success Criteria

The MVP is considered successful if a judge can enter a farmer scenario and observe this complete working path:

```text
Input
  ↓
Real/controlled mandi data
  ↓
3–5 nearby mandi options
  ↓
Transport-adjusted net return
  ↓
Ranked recommendation
  ↓
7/30-day trend
  ↓
SELL NOW / WAIT signal
  ↓
Plain-language explanation
  ↓
Voice/multilingual response
```

### A successful demo must show

- A mandi with the highest raw price is **not necessarily** the best net-return option.
- Transport cost changes the ranking.
- Trend changes the sell/wait signal.
- The recommendation can be explained from visible inputs.
- Data freshness affects confidence.

---

## 13. Post-MVP Product Direction

The product should evolve by strengthening the same core decision loop before expanding into unrelated agriculture features.

```text
MVP
  ↓
Farmer/FPO validation
  ↓
Better freight + outcome feedback
  ↓
Weather + storage intelligence
  ↓
e-NAM action layer + multi-crop support
  ↓
FPO aggregation
  ↓
Soil/crop history + crop rotation
  ↓
Yield intelligence
  ↓
Finance/export/scale
```

The next phase must be **validation**, not feature accumulation.

The core metric is whether the recommendation leads to better actual selling outcomes.

---

## 14. Project Documentation Map

The project documentation is intentionally split into focused Markdown files:

```text
project.md
    ↓
Overall product definition and scope

architecture.md
    ↓
Backend module architecture

boundary.md
    ↓
System/module boundaries and contracts

rules.md
    ↓
Engineering rules, CORS, HTTP methods, validation, security

folder-structure.md
    ↓
Repository structure and responsibilities

project-diagram.md
    ↓
Full working/data-flow diagrams

project-picture.md
    ↓
High-level visual/project representation

project-requirement.md
    ↓
React + FastAPI + deployment requirements

decision.md
    ↓
Architecture/product decisions and rationale

phases.md
    ↓
12-hour MVP breakdown + post-MVP roadmap

api.md
    ↓
All backend API contracts and integration endpoints
```

---

## 15. Non-Negotiable Scope Rule

Until the MVP is stable, **do not add new product modules merely because they sound impressive**.

The current priority is:

> **Price → nearby mandi → transport → net return → trend → recommendation → explanation → voice.**

Everything else must either support this loop or wait for a later phase.

---

## 16. Current Build Status

### Current target

**University internal SIH selection MVP — approximately 12 hours of implementation time.**

### Immediate build order

```text
1. Data
2. Price filtering
3. Mandi selection
4. Distance
5. Net-return calculation
6. Trend
7. SELL/WAIT rules
8. Recommendation UI
9. Explanation/confidence
10. Voice/multilingual layer
11. Demo hardening
12. 15-minute presentation
```

This order is intentional: the core economic calculation must work even if the voice integration or any optional external service fails.
