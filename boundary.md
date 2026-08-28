# boundary.md

# Farm Market Intelligence Platform — Module & System Boundaries

## 1. Purpose

This document defines what each module owns, what it may depend on, and what it must not access.

The objective is to prevent business logic, external integrations, HTTP concerns, database concerns, and UI logic from becoming coupled.

Core rule:

```text
Presentation
    ↓
Application
    ↓
Domain
    ↓
Ports / Infrastructure
```

Dependencies should move in a controlled direction.

---

# 2. High-Level Boundary

```text
┌──────────────────────────────────────────────┐
│                 React Frontend               │
│                                              │
│ UI / Voice UI / Charts / Forms               │
└──────────────────────┬───────────────────────┘
                       │ HTTPS / JSON
                       ▼
┌──────────────────────────────────────────────┐
│                  API Layer                   │
│                                              │
│ Routers / Validation / HTTP responses        │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│              Application Layer               │
│                                              │
│ Recommendation orchestration                 │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│                  Domain                      │
│                                              │
│ Distance / Transport / Net Return / Trend   │
│ Recommendation / Confidence / Rules          │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│         Ports + Infrastructure               │
│                                              │
│ DB / data.gov.in / Sarvam AI (Phase 0) / future IMD │
└──────────────────────────────────────────────┘
```

---

# 3. Frontend Boundary

## Owns

- Page layout.
- Form input.
- Client-side presentation validation.
- Loading states.
- Error states.
- Table/card rendering.
- Chart rendering.
- Voice controls.
- Language selection.
- Accessibility.
- API response display.

## Must not own

```text
❌ authoritative net-return calculation
❌ authoritative transport calculation
❌ market ranking logic
❌ trend thresholds
❌ SELL/WAIT business rules
❌ confidence calculation
❌ external government API credentials
```

The frontend may format:

```text
₹12,600
```

but the backend decides the numeric value.

---

# 4. API Router Boundary

## Owns

- HTTP route definitions.
- HTTP request parsing.
- Pydantic request models.
- HTTP status mapping.
- Response serialization.
- Route-level dependency injection.

## Must not own

```text
❌ direct SQL queries
❌ raw data.gov.in calls
❌ Haversine implementation
❌ transport formulas
❌ trend algorithm
❌ recommendation decisions
```

Correct:

```text
Router
 ↓
Service
```

Incorrect:

```text
Router
 ↓
HTTPX + SQL + recommendation formula
```

---

# 5. Application Service Boundary

## Owns

Use-case orchestration.

Example:

```text
RecommendationService
```

It coordinates:

```text
market data
+
mandi discovery
+
distance
+
transport
+
net return
+
trend
+
recommendation
+
confidence
+
explanation
```

It decides the sequence in which domain capabilities are used.

## Must not own

Complex implementation details belonging to individual domain modules.

For example, it should call:

```text
TransportService
```

rather than reimplementing the freight formula.

---

# 6. Market Data Boundary

## Owns

- External market-data retrieval.
- Source normalization.
- Market-price validation.
- Market-price caching.
- Source metadata.
- Data freshness metadata.

## Can depend on

```text
MarketDataPort
DataGov client
Mock client
Repository
```

## Must not depend on

```text
Recommendation rules
Frontend
Voice
UI formatting
```

The market module provides data.

It does not decide what the farmer should do.

---

# 7. Mandi Discovery Boundary

## Owns

- Finding markets matching a commodity.
- Candidate filtering.
- Selecting nearby markets.
- Applying result limits.

## Can depend on

```text
MarketRepository
Market metadata
Geography service
```

## Must not own

```text
transport prices
net-return calculations
SELL/WAIT decisions
voice
```

---

# 8. Geography Boundary

## Owns

Pure geographic calculations.

Primary MVP:

```text
Haversine distance
```

Input:

```text
latitude/longitude
```

Output:

```text
distance_km
```

## Must not know

```text
crop
price
freight
recommendation
farmer finances
```

The geography module should be reusable for future:

```text
warehouse distance
buyer distance
FPO logistics
```

---

# 9. Transport Boundary

## Owns

Converting:

```text
distance
+
quantity
+
freight rate
```

into:

```text
transport cost
```

## Formula

```text
transport_cost =
distance_km
× freight_rate
× quantity_quintals
```

## Must not own

```text
price trend
market recommendation
voice
```

---

# 10. Net Return Boundary

## Owns

Economic calculation for the MVP.

```text
gross revenue
-
transport
-
documented applicable costs
=
net return
```

## Must receive

```text
normalized quantity
modal price
transport cost
```

## Must not call

```text
external HTTP services
```

Calculation logic should be deterministic and testable without network access.

---

# 11. Trend Boundary

## Owns

```text
7-day trend
30-day trend
```

## Input

Historical market prices.

## Output

```text
trend_7d_percent
trend_30d_percent
trend_direction
```

## Must not own

```text
SELL/WAIT business decision
```

It provides a signal to the recommendation layer.

---

# 12. Perishability Boundary

## Owns

Commodity classification:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

## Must not claim

```text
exact spoilage probability
exact shelf life
scientifically validated decay curve
```

unless a validated model and supporting data are later introduced.

---

# 13. Recommendation Boundary

## Owns

Combining:

```text
net return
trend
perishability
data quality
```

into:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

## Must not own

Raw market API calls.

It should receive normalized information from other modules.

---

# 14. Confidence Boundary

## Owns

Recommendation confidence based on:

```text
data freshness
data completeness
```

## Output

```text
HIGH
MEDIUM
LOW
```

The confidence module does not estimate model probability during the MVP.

---

# 15. Explanation Boundary

## Owns

Turning structured calculation results into readable reasoning.

Input:

```text
market
price
distance
transport
net return
trend
data freshness
```

Output:

```text
human-readable explanation
```

## Must not alter calculations.

The explanation layer cannot change:

```text
net_return
recommendation
price
distance
trend
```

---

# 16. Voice Boundary

## Owns

```text
speech
ASR
language detection/translation
TTS
```

## Must not own

```text
net-return logic
trend logic
market ranking
recommendation logic
```

Voice is an alternate presentation/input channel.

---

# 17. External Provider Boundary

External systems include:

```text
data.gov.in
Sarvam AI  ← Phase 0 STT/TTS provider (implements LanguagePort)
Bhashini   ← viable alternate, same LanguagePort — not Phase 0
IMD — future
WDRA — future
e-NAM — future
```

Each provider must be accessed through an adapter/client.

```text
Domain
   ↓
Port / Interface
   ↓
Provider Adapter
   ↓
External API
```

Never make domain code depend directly on a provider SDK or HTTP response shape.

---

# 18. Database Boundary

Repositories own persistent data access (CSV in Phase 0; DynamoDB in Phase 1+).

Services should not contain repeated raw database calls throughout business logic.

Preferred:

```text
Service
 ↓
Repository (implements Port)
 ↓
Data Store (CSV / DynamoDB)
```

Not:

```text
Service
 ↓
direct database SDK calls
```

---

# 19. Mock Provider Boundary

Mocks are providers, not business logic.

Correct:

```text
MarketDataPort
 ├── RealMarketDataClient
 └── MockMarketDataClient
```

Incorrect:

```text
if demo:
    hard-code fake values
```

inside the recommendation engine.

---

# 20. Configuration Boundary

Configuration owns:

```text
environment variables
API URLs
API credentials
CORS origins
freight assumptions
trend thresholds
confidence thresholds
```

Business modules read validated configuration.

Do not scatter environment-variable reads across the codebase.

---

# 21. Security Boundary

Security/infrastructure owns:

```text
CORS
request limits
authentication later
rate limiting later
secret management
```

Business modules should not implement HTTP-origin checks.

---

# 22. CORS Boundary

CORS belongs to FastAPI application middleware.

It should not be duplicated inside each router.

Expected:

```text
Browser
 ↓
CORS middleware
 ↓
Router
```

Allowed methods initially:

```text
GET
POST
OPTIONS
```

Production origins must come from configuration.

---

# 23. Logging Boundary

Infrastructure/logging may observe:

```text
request ID
route
latency
status
provider failures
```

It must not leak:

```text
API keys
authorization headers
passwords
private credentials
unnecessary personal farmer data
```

---

# 24. Data Ownership

### Market Data module owns

```text
normalized market price records
source metadata
retrieval metadata
```

### Recommendation module owns

```text
recommendation result
decision context
```

### Future Outcome module owns

```text
actual farmer action
actual sale result
```

Do not make the market data module own farmer behavior.

---

# 25. Cross-Module Dependency Rules

Allowed:

```text
Recommendation
  → Net Return
  → Trend
  → Perishability
  → Confidence
  → Explanation

Net Return
  → Transport

Transport
  → Geography

Mandi Discovery
  → Geography
  → Market Data
```

Not allowed:

```text
Geography → Recommendation
Trend → Database directly
Explanation → External market API
Frontend → Database
Domain → FastAPI request objects
```

---

# 26. Dependency Direction

The intended dependency direction is:

```text
API
 ↓
Application
 ↓
Domain
 ↓
Ports
 ↓
Infrastructure
```

Infrastructure may implement ports.

Domain must not import infrastructure implementations.

---

# 27. Data Transformation Boundary

External data:

```text
provider-specific JSON
```

must be transformed into:

```text
internal normalized model
```

before it reaches domain logic.

Example:

```text
data.gov.in JSON
      ↓
DataGov Adapter
      ↓
MarketPrice
      ↓
Trend / Net Return
```

---

# 28. API Response Boundary

The API response should expose domain results in a frontend-safe schema.

Do not return database ORM objects directly.

Use response schemas.

---

# 29. Future Weather Boundary

Weather will eventually be an input to:

```text
sell timing
transport risk
spoilage risk
```

It should not rewrite the market-price service.

Future:

```text
WeatherPort
 ↓
Weather Adapter
 ↓
Weather Service
 ↓
Recommendation Service
```

---

# 30. Future Storage Boundary

Storage should become its own module.

```text
StoragePort
 ↓
Warehouse Adapter
 ↓
Storage Service
 ↓
Decision Engine
```

It should own:

```text
warehouse data
availability
storage cost
capacity
```

It must not own mandi prices.

---

# 31. Future Soil Boundary

Soil belongs to the future farm-cycle domain.

It may eventually expose:

```text
soil report
soil history
soil indicators
```

It must remain separate from:

```text
market price
transport
mandi ranking
```

---

# 32. Future Crop Rotation Boundary

Crop rotation should depend on:

```text
crop history
soil history
agronomic rules
water availability
market outlook
```

It should be a separate future service.

Do not add crop-rotation decisions into the current recommendation rules.

---

# 33. Future FPO Boundary

FPO functionality owns:

```text
members
aggregate quantities
collective supply
bulk-selling plans
```

It can consume recommendations from the core platform.

The core mandi calculation must not depend on FPO existence.

---

# 34. Future e-NAM Boundary

e-NAM is an external transaction boundary.

```text
Decision Engine
 ↓
e-NAM Adapter
 ↓
Authorized integration
```

Never place e-NAM-specific business logic inside the generic market-price module.

---

# 35. Frontend/Backend Contract Boundary

Frontend receives:

```text
structured JSON
```

Frontend does not receive:

```text
database credentials
external API credentials
raw provider secrets
```

Backend receives:

```text
validated farmer input
```

Backend should not depend on:

```text
React component names
CSS classes
screen-specific behavior
```

---

# 36. Deployment Boundary

Vercel owns:

```text
React build
static assets
frontend runtime
```

AWS owns:

```text
API Gateway
Lambda
backend runtime
```

Database/external providers own persistent/external data.

No component should assume deployment-local filesystem persistence.

---

# 37. Final Boundary Test

A module boundary is considered healthy if:

```text
The module can be unit-tested
without starting React,
without calling a real external API,
and without requiring another unrelated business module.
```

The most important pure functions:

```text
calculate_distance()
calculate_transport_cost()
calculate_net_return()
calculate_trend()
rank_markets()
apply_recommendation_rules()
calculate_confidence()
```

should be independently testable.
