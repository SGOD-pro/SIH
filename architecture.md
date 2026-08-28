# architecture.md

# Farm Market Intelligence Platform — Backend Architecture

## 1. Architecture Goal

The MVP is a modular, API-first system.

The architecture is designed around one core decision flow:

```text
Farmer Input
    ↓
Market Data
    ↓
Nearby Mandi Discovery
    ↓
Distance + Transport Cost
    ↓
Net Return Calculation
    ↓
7-Day / 30-Day Trend
    ↓
Sell / Wait Recommendation
    ↓
Explanation + Confidence
    ↓
Voice / Multilingual Response
```

The backend owns all business logic.

The React frontend is responsible for presentation, user interaction, and calling the backend APIs.

---

## 1.1 Technology Stack

### Frontend

```text
Runtime:       Node.js (latest LTS)
Bundler:       Vite (latest)
Framework:     React (latest) + TypeScript (TSX)
Styling:       Tailwind CSS (latest)
UI Components: shadcn/ui — installed via MCP tool only
Deployment:    Vercel
API Layer:     src/services/api.ts (centralized — all HTTP calls go here)
Error Handling: Centralized in api.ts via typed ApiError class
Env:           VITE_API_BASE_URL (public, non-secret only)
```

### Backend

```text
Language:      Python 3.14
Tooling:       uv (package manager + virtual environment)
Framework:     FastAPI
ASGI server:   Uvicorn (local) / Mangum (Lambda)
Validation:    Pydantic v2 + pydantic-settings
Config:        app/core/config.py (centralized — single Settings class)
Deployment:    AWS Lambda + API Gateway
Local run:     uvicorn app.main:app --reload
```

---

# 2. High-Level System Architecture

```text
                         ┌───────────────────────┐
                         │       FARMER          │
                         │  Web / Voice Client   │
                         └───────────┬───────────┘
                                     │
                                     │ HTTPS
                                     ▼
                         ┌───────────────────────┐
                         │       VERCEL          │
                         │   React + TypeScript   │
                         └───────────┬───────────┘
                                     │
                                     │ REST / JSON
                                     ▼
                         ┌───────────────────────┐
                         │ API GATEWAY / HTTPS   │
                         └───────────┬───────────┘
                                     │
                                     ▼
                    ┌─────────────────────────────────┐
                    │          AWS LAMBDA             │
                    │      FastAPI ASGI Application   │
                    └────────────────┬────────────────┘
                                     │
               ┌─────────────────────┼─────────────────────┐
               │                     │                     │
               ▼                     ▼                     ▼
      ┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
      │ Market Data     │   │ Decision Engine │   │ Voice Service   │
      │ Module          │   │ Module          │   │ Module          │
      └────────┬────────┘   └────────┬────────┘   └────────┬────────┘
               │                     │                     │
               │                     │                     │
               ▼                     ▼                     ▼
      data.gov.in /           Price / Distance /       Sarvam AI (Phase 0)
      Agmarknet               Transport / Trend
                              / Recommendation
               │                     │
               └──────────────┬──────┘
                              ▼
                    ┌────────────────────┐
                    │ Persistence /      │
                    │ Cache / Local Data │
                    └────────────────────┘
```

---

# 3. Architectural Style

The backend uses a **modular monolith** for the MVP.

This is intentional.

Do not split the MVP into microservices.

## Why modular monolith?

- Faster development.
- Easier local debugging.
- Easier Lambda deployment.
- Lower operational complexity.
- Clear module boundaries.
- Simple path to extract services later if scale requires it.

The internal modules should behave like independent components even though they are deployed as one FastAPI application.

---

# 4. Backend Module Map

```text
FastAPI Application
│
├── API Layer
│
├── Core / Configuration
│
├── Market Data Module
│
├── Mandi Discovery Module
│
├── Geography Module
│
├── Transport Module
│
├── Trend Module
│
├── Net Return Module
│
├── Recommendation Module
│
├── Confidence Module
│
├── Explanation Module
│
├── Voice / Language Module
│
├── Data / Persistence Module
│
└── Infrastructure / External Clients
```

---

# 5. API Layer

## Responsibility

The API layer exposes HTTP endpoints and translates HTTP requests into application-service calls.

It should handle:

- Request parsing.
- Pydantic validation.
- Authentication/authorization when introduced later.
- HTTP status codes.
- Response serialization.
- CORS integration.
- API versioning.

It must **not** contain complex business calculations.

### Example

```text
POST /api/v1/recommendations
        ↓
Recommendation Router
        ↓
Recommendation Service
        ↓
Market Service
        ↓
Net Return Service
        ↓
Trend Service
        ↓
Recommendation Result
```

---

# 6. Core / Configuration Module

## Responsibility

Centralized application configuration.

Examples:

```text
environment
database URL
API keys
allowed CORS origins
freight-rate assumption
trend thresholds
data freshness thresholds
external service URLs
```

Use environment variables rather than hard-coding secrets or environment-specific values.

Example:

```text
DEFAULT_FREIGHT_RATE_PER_QUINTAL_KM
TREND_UP_THRESHOLD
TREND_DOWN_THRESHOLD
HIGH_CONFIDENCE_MAX_AGE_HOURS
MEDIUM_CONFIDENCE_MAX_AGE_HOURS
```

---

# 7. Market Data Module

## Responsibility

Fetch, normalize, validate, cache, and expose mandi price data.

### External source

Primary source:

```text
data.gov.in
    ↓
Agmarknet-sourced mandi prices
```

### Internal responsibilities

```text
External API / Dataset
        ↓
Raw response
        ↓
Source adapter
        ↓
Normalization
        ↓
Validation
        ↓
Internal MarketPrice model
```

The rest of the system must depend on the **internal normalized schema**, not the government API response format.

### Suggested internal model

```text
MarketPrice
-----------
market_id
commodity
variety
date
min_price
max_price
modal_price
source
source_updated_at
```

---

# 8. Mandi Discovery Module

## Responsibility

Find relevant mandis for the farmer's commodity.

Input:

```text
commodity
farmer location
desired result count
```

Output:

```text
3–5 nearest matching mandis
```

### Processing

```text
All known mandis
      ↓
Commodity filter
      ↓
Location filter / candidate selection
      ↓
Distance calculation
      ↓
Sort by distance
      ↓
Select top N
```

The MVP should keep this bounded.

Do not query thousands of records repeatedly for every frontend request if the data can be indexed or cached.

---

# 9. Geography Module

## Responsibility

Geographic calculations independent of business decisions.

Primary MVP operation:

```text
Haversine distance
```

Input:

```text
latitude_1
longitude_1
latitude_2
longitude_2
```

Output:

```text
distance_km
```

This module should not know anything about:

- prices
- freight
- recommendations
- trends

That keeps it reusable.

---

# 10. Transport Module

## Responsibility

Convert geographic distance and quantity into estimated transport cost.

MVP formula:

```text
transport_cost =
distance_km
× freight_rate_per_quintal_km
× quantity_quintals
```

The freight rate must be configurable.

The transport module must return both:

```text
transport_cost
freight_rate_used
```

so the explanation layer can state the assumption.

Example:

```json
{
  "distance_km": 31.2,
  "quantity_quintals": 5,
  "freight_rate": 2.0,
  "transport_cost": 312.0
}
```

---

# 11. Trend Module

## Responsibility

Calculate transparent recent price movement.

MVP metrics:

```text
7-day trend
30-day trend
```

No machine learning is required.

A simple implementation may use:

```text
current/recent average
vs.
historical window average
```

Example:

```text
7-day trend:
+6.2%

30-day trend:
+11.4%
```

The trend module receives market price history and returns normalized trend information.

---

# 12. Net Return Module

## Responsibility

Calculate how much money the farmer is expected to retain after transport.

### Core formula

```text
quantity_quintals = quantity_kg / 100

gross_revenue =
modal_price × quantity_quintals

transport_cost =
distance × freight_rate × quantity_quintals

net_return =
gross_revenue - transport_cost
```

For a future storage scenario, storage cost can be included:

```text
net_return_wait =
future_expected_revenue
- transport_cost
- storage_cost
```

The MVP does not require a complex spoilage-decay model.

---

# 13. Perishability Module

## Responsibility

Provide a simple crop-category classification.

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

This should be configuration/rule based.

Example:

```text
Tomato  → PERISHABLE
Onion   → SEMI_DURABLE
Wheat   → DURABLE
Rice    → DURABLE
```

This module should not pretend to mathematically predict spoilage.

Its purpose in the MVP is to inform the recommendation and explanation layer.

---

# 14. Recommendation Module

## Responsibility

Combine:

```text
Net return
+
7-day trend
+
30-day trend
+
perishability
+
data freshness
```

into:

```text
recommended_mandi
recommended_action
```

Possible actions:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

### Example decision flow

```text
                 Net Return Ranking
                         │
                         ▼
                Best Mandi identified
                         │
                         ▼
                 Analyze trend
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
       Rising          Neutral        Falling
          │              │              │
        WAIT       NO_STRONG_SIGNAL   SELL_NOW
```

The exact thresholds are configuration values.

They must be documented as heuristic rules until validated with real farmer outcomes.

---

# 15. Confidence Module

## Responsibility

Determine reliability of the recommendation using data quality/freshness.

The MVP should not output fabricated probability such as:

```text
93.72% confidence
```

Instead use a qualitative level:

```text
HIGH
MEDIUM
LOW
```

Example rule:

```text
data age <= threshold_1
    → HIGH

data age <= threshold_2
    → MEDIUM

otherwise
    → LOW
```

The module should also report the reason:

```text
"Market data updated today."
```

---

# 16. Explanation Module

## Responsibility

Translate deterministic calculations into farmer-readable reasoning.

Example input:

```text
recommended market = Mandi C
best net return = ₹12,600
distance = 30 km
trend_7d = +6.2%
data freshness = today
```

Output:

```text
Mandi C is recommended because it provides the highest
estimated net return among the nearby markets after transport cost.
Prices have increased 6.2% over the last 7 days.
```

The explanation must derive its numbers from structured backend data.

If an LLM is used later for language polishing, it must receive the structured result and must not be allowed to invent calculations.

---

# 17. Voice / Language Module

## Responsibility

Provide the communication layer between natural-language speech and the existing recommendation API.

Architecture:

```text
Speech
  ↓
ASR
  ↓
Text
  ↓
Intent / Parameter Extraction
  ↓
Recommendation Service
  ↓
Structured Result
  ↓
Translation
  ↓
TTS
  ↓
Speech
```

Preferred service:

```text
Sarvam AI (sarvamai SDK)
  STT: client.speech_to_text.transcribe() — model "saaras:v3"
  TTS: client.text_to_speech.convert()    — model "bulbul:v3"
```

Bhashini: viable alternate behind same `LanguagePort` — not Phase 0.

### Critical boundary

Voice must **not** have a second business-logic path.

Bad:

```text
Voice query
    ↓
LLM
    ↓
LLM guesses recommendation
```

Correct:

```text
Voice
 ↓
Structured request
 ↓
Same Recommendation Service
 ↓
Structured result
 ↓
Voice response
```

This guarantees that dashboard and voice recommendations use the same calculation engine.

---

# 18. Persistence / Data Layer

## Phase 0 — MVP: CSV / In-Memory Data Layer

No database for Phase 0. The backend loads a pre-fetched Agmarknet snapshot from:

```text
data/normalized/market_prices.csv   ← mandi price history
data/normalized/markets.csv         ← mandi coordinates + metadata
data/demo/commodity_rules.json      ← perishability + commodity config
```

The repository boundary is still applied so the provider is swappable:

```text
Service
   ↓
MarketPriceRepository (CSV implementation)
   ↓
data/normalized/market_prices.csv
```

No database in Phase 0 (no DynamoDB, no PostgreSQL, no SQLite).

Relevant entities for Phase 0:

```text
Commodity         ← from commodity_rules.json
Market            ← from markets.csv
MarketPrice       ← from market_prices.csv
```

`Recommendation` is a computed result returned in the API response — it does not need to be persisted in Phase 0.

---

## Phase 1+ — Real Database (add with recommendation-outcomes)

Introduce a database only when building the recommendation-outcomes endpoint — the first feature that actually requires persistence (`POST /api/v1/recommendation-outcomes`, api.md §24).

At that point introduce AWS-native persistence:

```text
Database:       Amazon DynamoDB (AWS-native NoSQL)
Storage:        AWS S3 (for artifacts / file storage)
LLM / AI:       AWS Bedrock models (for semantic search / AI explanations)
```

### Repository pattern (Phase 1+)

```text
Service
   ↓
Repository (DynamoDB client / boto3)
   ↓
DynamoDB / S3
```

Services must not write raw data queries throughout business logic.

Example:

```text
MarketService
      ↓
MarketPriceRepository
      ↓
DynamoDB
```

---

# 19. External Integration Boundary

Every external service must have an adapter/client layer.

```text
Application
    │
    ├── MarketDataClient
    │       ↓
    │    data.gov.in
    │
    ├── WeatherClient
    │       ↓
    │      IMD
    │
    └── SarvamClient          ← Phase 0 voice provider (implements LanguagePort)
            ↓
         Sarvam AI
    (BhashiniClient ← implements same LanguagePort, viable Phase 1+ alternate)
```

Never scatter external HTTP calls across route handlers.

This makes it possible to replace:

```text
real API
```

with:

```text
mock provider
```

without changing the recommendation engine.

---

# 20. Real vs Mock Provider Architecture

The MVP should support interchangeable providers.

```text
                    ┌─────────────────┐
                    │ MarketDataPort  │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                             ▼
      ┌────────────────┐           ┌────────────────┐
      │ RealDataSource │           │ MockDataSource │
      └────────────────┘           └────────────────┘
              │                             │
              ▼                             ▼
        data.gov.in                     local JSON/DB
```

This means the application can run with real data in production and controlled demo data when an external service is unavailable.

---

# 21. Complete Recommendation Data Flow

```text
             FARMER REQUEST
                    │
                    ▼
             API Validation
                    │
                    ▼
          Recommendation Service
                    │
       ┌────────────┼──────────────┐
       │            │              │
       ▼            ▼              ▼
 Market Service  Geo Service   Input Context
       │            │
       ▼            ▼
 Market Prices   Distances
       │            │
       └──────┬─────┘
              ▼
       Transport Service
              │
              ▼
       Net Return Service
              │
              ▼
          Trend Service
              │
              ▼
      Perishability Rules
              │
              ▼
     Recommendation Engine
              │
        ┌─────┴─────┐
        ▼           ▼
 Confidence     Explanation
        │           │
        └─────┬─────┘
              ▼
        API Response
              │
              ▼
        React Frontend
```

---

# 22. Full End-to-End Project Diagram

```text
┌──────────────────────────────────────────────────────────────────┐
│                           FARMER                                 │
│                                                                  │
│  Crop + Quantity + Location + Language                           │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                         HTTPS / JSON / Voice
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                         REACT APP                                │
│                           Vercel                                 │
│                                                                  │
│  Input → Market Comparison → Recommendation → Voice             │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                        FASTAPI API                               │
│                       AWS Lambda                                 │
│                                                                  │
│  API Router                                                     │
│      │                                                           │
│      └── Recommendation Service                                  │
│              │                                                   │
│              ├── Market Data Service                             │
│              ├── Mandi Discovery                                 │
│              ├── Geography                                       │
│              ├── Transport                                       │
│              ├── Net Return                                      │
│              ├── Trend                                           │
│              ├── Perishability Rules                             │
│              ├── Confidence                                      │
│              └── Explanation                                     │
│                                                                  │
│      └── Voice / Language Service                                │
└───────────────┬───────────────────────┬──────────────────────────┘
                │                       │
                ▼                       ▼
┌───────────────────────────┐  ┌──────────────────────────────┐
│ DATA / PERSISTENCE        │  │ EXTERNAL GOVERNMENT SERVICES │
│                           │  │                              │
│ DynamoDB / S3 (Phase 1+)  │  │ data.gov.in / Agmarknet      │
│ In-memory CSV (Phase 0)   │  │ Sarvam AI (Phase 0 STT/TTS)  │
│ Market metadata           │  │ IMD — later phase            │
└───────────────────────────┘  └──────────────────────────────┘
```

---

# 23. Request Lifecycle

For:

```text
POST /api/v1/recommendations
```

the lifecycle is:

```text
1. Receive HTTP request
       ↓
2. Validate Pydantic request
       ↓
3. Resolve farmer location
       ↓
4. Load commodity/market data
       ↓
5. Find nearby matching mandis
       ↓
6. Calculate distance
       ↓
7. Calculate transport cost
       ↓
8. Calculate gross revenue
       ↓
9. Calculate net return
       ↓
10. Calculate price trends
       ↓
11. Apply recommendation rules
       ↓
12. Calculate confidence
       ↓
13. Generate explanation
       ↓
14. Return structured response
```

The frontend does not perform steps 6–13.

---

# 24. Response Contract

The recommendation response should be structured so all UI surfaces can consume it.

Example:

```json
{
  "query": {
    "commodity": "Tomato",
    "quantity_kg": 500,
    "location": {
      "latitude": 20.2961,
      "longitude": 85.8245
    }
  },
  "recommendation": {
    "action": "WAIT",
    "market_id": "market-003",
    "market_name": "Example Mandi",
    "net_return": 12600
  },
  "markets": [
    {
      "market_name": "Example Mandi",
      "distance_km": 30.2,
      "modal_price_per_quintal": 2580,
      "gross_revenue": 12900,
      "transport_cost": 300,
      "net_return": 12600,
      "trend_7d": 6.2,
      "trend_30d": 11.4
    }
  ],
  "confidence": {
    "level": "HIGH",
    "reason": "Market data updated today."
  },
  "explanation": "Example Mandi provides the highest estimated net return..."
}
```

---

# 25. Lambda Architecture Boundary

The FastAPI application should remain stateless.

```text
AWS Lambda
   │
   ├── no local persistent state
   ├── no assumption of long-running process
   └── request → process → response
```

Persistent information belongs in:

```text
DynamoDB
S3
Cache / ElastiCache
External APIs
```

depending on the requirement.

For the MVP, avoid storing critical data only in the Lambda filesystem.

---

# 26. Caching Strategy

Mandi data can be expensive or slow to retrieve repeatedly.

Recommended:

```text
External API
     ↓
Cache / normalized storage
     ↓
Recommendation requests
```

Cache candidates:

- Market metadata.
- Today's mandi prices.
- Recent historical prices.
- Commodity metadata.

Do not cache data indefinitely.

Cache expiry must reflect the source's update frequency.

---

# 27. Scalability Path

The MVP starts as:

```text
Vercel
   ↓
API Gateway
   ↓
Lambda + FastAPI
   ↓
Database
```

At higher traffic:

```text
                    ┌── Redis / Cache
                    │
Vercel → API Gateway → Lambda
                    │
                    ├── DynamoDB (Phase 1+)
                    │
                    ├── Market data ingestion
                    │
                    └── External APIs
```

The recommendation engine remains independent of deployment topology.

---

# 28. Future Extension Points

The following modules are intentionally designed as future additions:

```text
Weather Service
Storage Service
Warehouse Service
e-NAM Integration
SMS / IVR Service
FPO Service
Soil Service
Crop Rotation Service
Yield Prediction Service
Outcome / Feedback Service
```

They should plug into the decision layer rather than rewrite it.

Future architecture:

```text
                 Decision Context
                       ↑
       ┌───────────────┼────────────────┐
       │               │                │
     Market         Weather           Soil
       │               │                │
     Storage         Crop           Crop History
       │               │                │
       └───────────────┼────────────────┘
                       ↓
                Decision Engine
                       ↓
               Recommendation
```

---

# 29. Architecture Principles

## Principle 1 — Business logic stays in backend

Frontend:

```text
display
interaction
formatting
```

Backend:

```text
calculation
validation
decision
data integration
```

---

## Principle 2 — External APIs are adapters

Never make the core domain depend directly on:

```text
data.gov.in response shape
Bhashini response shape
IMD response shape
```

Normalize them at the boundary.

---

## Principle 3 — Deterministic calculations first

For the MVP:

```text
price
+
distance
+
transport
+
trend
=
recommendation
```

AI is not responsible for arithmetic.

---

## Principle 4 — Explain every important result

Every recommendation must be reproducible from backend inputs.

A judge should be able to ask:

> "Why did you recommend this mandi?"

and the system should answer using actual data.

---

## Principle 5 — Mockable integrations

Any external integration that may be unavailable during a demo must have a provider boundary.

```text
Interface
   ├── Real provider
   └── Mock provider
```

Never hard-wire a mock into core business logic.

---

## Principle 6 — MVP before microservices

Do not introduce:

```text
Kafka
Kubernetes
service mesh
multiple independently deployed services
```

unless actual scale requirements justify them.

The modular monolith is the correct starting architecture.

---

# 30. Final Architectural Boundary

The core product boundary is:

```text
                    ┌───────────────────────────┐
                    │        PRESENT MVP        │
                    │                           │
                    │ Market prices             │
                    │ Trends                    │
                    │ Nearby mandis             │
                    │ Distance                  │
                    │ Transport                 │
                    │ Net return                │
                    │ Sell / Wait               │
                    │ Explanation               │
                    │ Confidence                │
                    │ Voice interface           │
                    └─────────────┬─────────────┘
                                  │
                             Extension
                             interfaces
                                  │
              ┌───────────────────┼───────────────────┐
              ▼                   ▼                   ▼
          Weather              Storage             e-NAM
              │                   │                   │
              ├──────────────┬────┴──────────────┬────┤
                             ▼                   ▼
                           Soil            FPO / Finance
                             │
                             ▼
                        Farm Cycle
```

The **MVP core must remain stable** while future data sources and capabilities are attached through explicit modules.

---

# 31. Architecture Definition of Done

The architecture is considered correctly implemented when:

- FastAPI exposes versioned API routes.
- Routers contain no complex business calculations.
- Services own business logic.
- External systems are accessed through clients/adapters.
- Market data is normalized before reaching domain logic.
- Distance calculation is isolated.
- Transport calculation is isolated.
- Net-return calculation is deterministic.
- Trend calculation is deterministic.
- Recommendation rules are configurable.
- Confidence is based on data freshness.
- Explanation is generated from structured results.
- Voice uses the same recommendation service as the web UI.
- Real and mock data providers can be swapped.
- Frontend does not contain core financial/business calculations.
- The backend can run locally and in AWS Lambda.
- Production CORS configuration is environment-driven.
