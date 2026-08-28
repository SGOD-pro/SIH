# project-requirement.md

## 1. Purpose

This document defines the technical requirements for the current MVP of the Farm Market Intelligence platform.

The MVP is intentionally narrow:

1. Real mandi price and trend intelligence.
2. Transport-adjusted net-return comparison across nearby mandis.
3. Sell-now / wait recommendation based on transparent trend rules.
4. Voice and multilingual interaction.
5. Confidence and explanation based on data freshness and calculation inputs.

The MVP must be implementable quickly for the university SIH selection and must have a clean path to the later SIH-scale architecture.

---

# 2. Technology Stack

## Frontend

- React (latest)
- TypeScript (TSX)
- Vite (latest)
- React Router
- Fetch API (via the centralized `src/services/api.ts` client per rules.md §68)
- Tailwind CSS (latest)
- shadcn/ui (installed via MCP tool only)
- Recharts or another lightweight charting library

> **Phase 2 only — not MVP:** Leaflet + OpenStreetMap map visualization.
> The Phase 0 MVP uses ranked MarketCard / MarketTable lists.
> A map is a useful but non-essential enhancement added once the core decision flow is proven.

### Frontend responsibilities

- Farmer input form
- Crop and location selection
- Quantity input
- Mandi comparison table/cards
- Trend visualization
- Recommendation display
- Explanation and confidence display
- Voice interaction UI
- Loading/error/empty states

The frontend must not contain business rules for net-return calculations or recommendations. Those belong to the backend.

---

## Backend

- Python
- FastAPI
- Pydantic
- Uvicorn
- HTTPX
- Mangum (AWS Lambda adapter)
- Python standard math/geospatial utilities for Haversine calculations
- Phase 0 Data: In-memory / CSV snapshot data layer (`data/normalized/market_prices.csv`, `markets.csv`)
- Phase 1+ Database: Amazon DynamoDB (AWS-native NoSQL when persistence is required)
- Storage (if required): AWS S3
- LLM / AI (if required): AWS Bedrock models

### Backend responsibilities

- Input validation
- Mandi-price retrieval
- Data normalization
- Trend calculation
- Mandi filtering/ranking
- Distance calculation
- Transport-cost calculation
- Net-return calculation
- Sell/wait recommendation rules
- Confidence calculation
- Explanation generation from deterministic results
- External API integration
- CORS/security configuration
- API error handling
- Logging

---

# 3. Deployment Requirements

The target deployment architecture is:

```text
React Frontend
    |
    | HTTPS
    v
Vercel
    |
    | REST API
    v
FastAPI Backend
    |
    +--------------------+
    |                    |
    v                    v
AWS Lambda            External APIs
    |                 / Data Sources
    |
    v
Database
```

## Frontend deployment

Deploy the React application to Vercel.

Requirements:

- Production build must work with environment-based API URL.
- No hard-coded localhost URLs.
- Environment variables must be configured through Vercel.
- API calls must use HTTPS in production.

Example:

```env
VITE_API_BASE_URL=https://<backend-domain>
```

---

## Backend deployment

Deploy FastAPI using an AWS Lambda-compatible ASGI adapter/runtime.

The backend must also remain runnable locally using Uvicorn.

Local:

```bash
uvicorn app.main:app --reload
```

Production:

```text
Vercel React
     |
     v
API Gateway
     |
     v
AWS Lambda
     |
     v
FastAPI
```

The codebase must not depend on a long-running local server.

---

# 4. Runtime Requirements

## Python

Use Python 3.14 consistently across local development, CI/CD, and Lambda packaging.

Required:

```text
Python 3.14
```

Pin the version in:

```text
backend/.python-version
```

Content:

```text
3.14
```

## Node

Use a current LTS Node.js release.

Recommended:

```text
Node.js 22 LTS
```

## Package management

Frontend:

```text
npm
```

Backend:

```text
uv     — package manager and virtual environment manager
```

Usage:

```bash
uv venv          # create virtual environment
uv add fastapi   # add dependency (writes to pyproject.toml)
```

The authoritative dependency file is:

```text
backend/pyproject.toml
```

Commit `uv.lock` for reproducible builds.

Do not use `pip install` or maintain a hand-written `requirements.txt` as the primary dependency source.

---

# 5. MVP Functional Requirements

## FR-01: Farmer Input

The system shall accept:

- Crop/commodity
- Quantity
- Farmer location or district
- Language preference

Quantity must have an explicit unit.

Supported initial unit:

```text
kg
```

The backend normalizes quantities internally to:

```text
quintals
```

because mandi prices are commonly represented on a per-quintal basis.

---

## FR-02: Mandi Price Data

The application shall use an Agmarknet-sourced mandi price dataset from data.gov.in where available.

Required fields:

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

The backend shall normalize source-specific field names into an internal schema.

The frontend must never depend directly on the raw government API response format.

---

## FR-03: Historical Trend

The backend shall calculate:

```text
7-day trend
30-day trend
```

The MVP shall not use a machine-learning price prediction model.

The trend calculation must be transparent.

Example:

```text
trend_7d =
((current_or_recent_price - reference_7d_price)
 / reference_7d_price) * 100
```

The actual implementation may use a moving average or a clearly documented equivalent.

---

## FR-04: Nearby Mandi Discovery

The backend shall identify the nearest relevant mandis that trade the selected commodity.

MVP target:

```text
3–5 mandis
```

The query should prioritize:

1. Commodity match.
2. Geographic proximity.
3. Data freshness.
4. Availability of usable price data.

The application should not attempt to process every mandi in India during the first MVP.

---

## FR-05: Distance Calculation

Distance shall be calculated between:

```text
Farmer location
        +
Mandi coordinates
```

Use Haversine distance for straight-line geographic distance in the MVP.

The calculated value shall be represented in kilometers.

A routing API may be added later for road distance.

---

## FR-06: Transport Cost

Transport cost shall be calculated separately from mandi price.

MVP formula:

```text
transport_cost =
distance_km
× freight_rate
× quantity_quintals
```

The freight rate must be configurable.

Example configuration:

```env
DEFAULT_FREIGHT_RATE_PER_QUINTAL_KM=<documented-assumption>
```

The application must visibly identify this as an assumption unless the value comes from a verified live/partner source.

Do not present an assumed freight rate as an official government rate.

---

## FR-07: Net Return

The core differentiating calculation is:

```text
gross_revenue =
modal_price_per_quintal × quantity_quintals

net_return =
gross_revenue - transport_cost
```

For a wait/storage scenario, storage cost may additionally be subtracted:

```text
net_return_wait =
gross_revenue_after_wait
- transport_cost
- storage_cost
```

The MVP should keep storage/spoilage modeling simple.

---

## FR-08: Perishability

Each supported commodity shall have a simple classification:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

Example:

```text
Tomato -> PERISHABLE
Onion  -> SEMI_DURABLE
Wheat  -> DURABLE
```

The classification is a rule/configuration value, not an ML prediction.

---

## FR-09: Sell / Wait Recommendation

The recommendation engine shall use transparent rules.

Example configurable thresholds:

```text
positive trend
neutral trend
negative trend
```

Possible outputs:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

The recommendation shall also include the preferred mandi based on expected net return.

The system must never claim a guaranteed future price.

---

## FR-10: Market Ranking

Each mandi result should expose enough information for the farmer to understand the ranking.

Minimum result:

```json
{
  "market": "Example Mandi",
  "distance_km": 30.2,
  "modal_price": 2580,
  "gross_revenue": 12900,
  "transport_cost": 300,
  "net_return": 12600,
  "trend_7d": 6.2,
  "trend_30d": 11.4
}
```

The backend shall return markets sorted by estimated net return, highest first.

---

## FR-11: Explanation

Every recommendation must include a human-readable explanation.

Example:

```text
Mandi C is recommended because it has the highest estimated
net return among 4 nearby mandis after transport cost.
```

Explanation text should be generated from actual result fields.

Do not let a generative model invent numerical values.

---

## FR-12: Confidence

Confidence must describe data reliability, not an invented ML probability.

Example:

```text
HIGH
Market data updated today.

MEDIUM
Market data is 1–2 days old.

LOW
Market data is older or incomplete.
```

The confidence algorithm must be deterministic and documented.

---

## FR-13: Voice and Multilingual Interaction

The system should support a voice-first flow:

```text
Farmer speech
    ↓
Speech-to-text
    ↓
Query normalization
    ↓
Decision API
    ↓
Recommendation
    ↓
Translation / text-to-speech
    ↓
Spoken response
```

Sarvam AI is the Phase 0 voice/multilingual provider.

STT: `sarvamai` SDK, `client.speech_to_text.transcribe()`, model `"saaras:v3"`
TTS: `sarvamai` SDK, `client.text_to_speech.convert()`, model `"bulbul:v3"` with `target_language_code` and `speaker` params.

Bhashini remains a viable alternate behind the same `LanguagePort` for future phases.

The voice subsystem must be isolated from the business-calculation modules.

If Sarvam AI cannot be integrated during the university MVP, the core application must still work without voice.

> ⚠ **Open check:** Verify during the build whether a separate NMT step is needed between the English recommendation explanation and the TTS call. Do not assume — check Sarvam's docs for supported language pairs.

---

# 6. API Requirements

The initial API should remain small.

## Health

```http
GET /api/v1/health
```

Purpose:

- deployment health
- Lambda/API Gateway health checks
- frontend connectivity test

---

## Metadata

```http
GET /api/v1/commodities
GET /api/v1/markets
```

Optional filters should be supported later.

---

## Market Prices

```http
GET /api/v1/markets/prices
```

Typical query parameters:

```text
commodity
district
state
date
limit
```

---

## Recommendation

```http
POST /api/v1/recommendations
```

Example request:

```json
{
  "commodity": "Tomato",
  "quantity_kg": 500,
  "latitude": 20.2961,
  "longitude": 85.8245
}
```

Example response:

```json
{
  "recommendation": {
    "action": "WAIT",
    "market": "Example Mandi",
    "net_return": 12600,
    "confidence": "HIGH"
  },
  "markets": [],
  "explanation": "..."
}
```

---

# 7. Data Requirements

## Real Data

Priority order:

### Required

- Mandi price data from data.gov.in / Agmarknet source.

### Preferred

- Official mandi metadata/coordinates where available.

### Optional for later MVP enhancement

- IMD weather data.
- WDRA registered warehouse metadata.
- Sarvam AI APIs (Phase 0).
- Bhashini APIs (viable Phase 1+ alternate).

---

## Mock / locally controlled data

Acceptable for the university MVP:

- Curated mandi coordinates if official coordinates are unavailable.
- Commodity perishability classification.
- Freight-rate assumption.
- Small demo subset extracted from official price data.
- Controlled demo farmer profiles.

Mock values must be clearly marked in documentation and, where relevant, in the UI.

---

# 8. Data Layer Requirements

## Phase 0 — MVP (12-hour build): In-memory / CSV data layer

For the Phase 0 university MVP, **no database is required and none should be built**.

The data layer for Phase 0 is:

```text
data/normalized/market_prices.csv    ← pre-fetched Agmarknet snapshot
data/normalized/markets.csv          ← mandi metadata with coordinates
data/demo/commodity_rules.json        ← perishability + commodity config
```

The backend loads this snapshot into memory at startup (or reads it per-request from disk).

No database in Phase 0 (no DynamoDB, no PostgreSQL, no SQLite).

All Phase 0 modules depend on these normalized CSV files through a `MarketDataPort` interface so the provider can be swapped in Phase 1 without changing the domain logic.

The repository boundary still applies:

```text
Service
   ↓
MarketPriceRepository (reads CSV / in-memory cache)
   ↓
data/normalized/market_prices.csv
```

The CSV layer implements the same `MarketDataPort` that the Phase 1 DynamoDB implementation will also implement.

---

## Phase 1+ — Real database (add only when needed)

Introduce a real database **only when the first feature that actually needs persistence is built**: the recommendation-outcomes endpoint (`POST /api/v1/recommendation-outcomes`, api.md §24).

At that point, introduce:

```text
Database:       Amazon DynamoDB (AWS-native NoSQL)
Storage:        AWS S3 (for reports / file storage if required)
LLM:            AWS Bedrock models (if RAG / advanced reasoning required)
```

Recommended logical entities (Phase 1+):

```text
Market
MarketPrice
Commodity
Recommendation
RecommendationOutcome
```

Future entities (Phase 2+):

```text
WeatherObservation
Warehouse
StorageEstimate
FarmerCrop
FPO
FPOFarmer
Transaction
```

The Phase 1 database schema must not be designed during the Phase 0 build.

---

# 9. Environment Variables

Backend:

```env
APP_ENV=development
DATA_GOV_API_KEY=<api-key-if-required>
DATA_GOV_RESOURCE_ID=<resource-id>
SARVAM_API_KEY=<sarvam-ai-api-key>
DEFAULT_FREIGHT_RATE_PER_QUINTAL_KM=<documented-value>
FRONTEND_ORIGIN=http://localhost:5173
```

Production environment variables must be stored in the deployment platform's secret/environment-variable system.

Never commit:

```text
API keys
tokens
credentials
private keys
database passwords
```

---

# 10. CORS Requirements

The FastAPI API must use explicit origins.

Development example:

```text
http://localhost:5173
```

Production:

```text
https://<your-vercel-domain>
```

Do not use:

```text
allow_origins=["*"]
```

for the production configuration when credentials or authenticated requests are involved.

The configuration should come from environment variables.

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

The backend should explicitly handle CORS preflight requests.

CORS policy belongs in the backend infrastructure layer, not individual route handlers.

---

# 11. Validation Requirements

FastAPI/Pydantic must validate:

- quantity > 0
- valid commodity
- usable location
- latitude range
- longitude range
- supported action values
- valid dates
- non-negative price values
- non-negative transport/storage costs

Invalid input should produce appropriate HTTP 4xx responses.

Example:

```text
422 Unprocessable Entity
```

The frontend must display a readable validation message.

---

# 12. Error Handling

External data failures must not crash the complete application.

Examples:

```text
Government API unavailable
No market data
Market coordinates missing
Invalid farmer location
Sarvam AI unavailable
Database unavailable
```

Each should map to a controlled application error.

The recommendation endpoint should return a useful explanation such as:

```text
Market data is temporarily unavailable. Please try again.
```

Never expose stack traces, secrets, or internal exception details to the frontend.

---

# 13. Performance Requirements

For the university MVP:

- Normal API response should target < 2 seconds when data is local/cached.
- External API latency should be isolated from frontend rendering.
- Avoid repeated calls to the same government dataset.
- Cache or locally normalize frequently used data.
- Limit market candidates to the required nearby set.

For SIH-scale deployment:

- Introduce Redis/cache if needed.
- Use background data-refresh jobs.
- Precompute market indexes.
- Add database indexes for commodity, district, market and date.

---

# 14. Security Requirements

Minimum requirements:

- HTTPS in production.
- Secrets stored as environment variables.
- Explicit CORS.
- Input validation.
- Request size limits where appropriate.
- No arbitrary external URLs accepted from the frontend.
- No raw API credentials sent to the browser.
- No government API keys exposed in client-side JavaScript.
- Structured server-side logging.
- Basic abuse/rate protection at the API gateway/application layer.

---

# 15. Frontend Requirements

The MVP frontend should contain:

## Screen 1 — Farmer Input

Fields:

```text
Commodity
Quantity
Location
Language
```

Primary CTA:

```text
Find Best Selling Option
```

---

## Screen 2 — Market Comparison

Show:

```text
Market
Distance
Current Price
Transport Cost
Net Return
7-day Trend
30-day Trend
```

Sort by:

```text
Net Return DESC
```

---

## Screen 3 — Recommendation

Show clearly:

```text
SELL NOW / WAIT

Recommended Market

Expected Net Return

Why?

Data Freshness / Confidence
```

---

## Voice interaction

Provide a visible microphone action.

The voice interaction must return the same recommendation produced by the normal backend API.

Voice should never have a separate recommendation algorithm.

---

# 16. Testing Requirements

Minimum backend tests:

```text
test_quantity_conversion
test_haversine_distance
test_transport_cost
test_net_return
test_market_ranking
test_7_day_trend
test_30_day_trend
test_recommendation_rules
test_confidence
test_invalid_quantity
test_invalid_coordinates
```

Integration tests:

```text
POST /api/v1/recommendations
```

Test:

- valid request
- invalid request
- no matching mandi
- stale data
- external API failure

Frontend tests should at minimum cover:

- form validation
- successful recommendation rendering
- empty state
- API error state

---

# 17. Documentation Requirements

The project must maintain these Markdown documents:

```text
project.md
project-requirement.md
architecture.md
boundary.md
rules.md
folder-structure.md
decision.md
phases.md
api.md
```

Optional visual/design documentation:

```text
project-picture.md
working-diagram.md
```

Every architectural change that materially affects behavior must update the appropriate document and the project memory.

---

# 18. MVP Non-Requirements

The following are explicitly outside the current MVP:

```text
Soil fertility detection
Crop rotation
Yield prediction
Disease detection
FPO dashboard
e-NAM transaction execution
Live warehouse occupancy
Export intelligence
Credit scoring
Insurance recommendations
Satellite crop analytics
Complex ML price prediction
```

These belong to later phases and must not delay the MVP.

---

# 19. Deployment Acceptance Criteria

The MVP is considered deployable when:

1. React builds successfully.
2. Vercel serves the frontend over HTTPS.
3. FastAPI runs locally.
4. FastAPI is reachable through the production API endpoint.
5. Lambda/API Gateway returns successful health checks.
6. Production CORS allows only the required frontend origin(s).
7. The frontend can call the production backend.
8. No credentials are present in the frontend bundle.
9. A recommendation can be generated from a real or officially sourced mandi-price dataset.
10. The recommendation explains the net-return calculation.

---

# 20. Definition of Done for the 12-Hour University MVP

The MVP is done when this complete flow works:

```text
Farmer
  ↓
Select crop
  ↓
Enter quantity
  ↓
Select/enter location
  ↓
Backend retrieves mandi data
  ↓
Find 3–5 nearby matching mandis
  ↓
Calculate distance
  ↓
Calculate transport cost
  ↓
Calculate net return
  ↓
Calculate 7-day / 30-day trend
  ↓
Rank mandis
  ↓
SELL NOW / WAIT recommendation
  ↓
Explanation
  ↓
Confidence based on data freshness
  ↓
Voice response where available
```

The MVP should prioritize **correct calculations, traceable data, transparent rules, and a reliable demo** over the number of features.

---

# 21. Long-Term Compatibility

The MVP architecture must leave clean extension points for:

```text
Weather
Storage
e-NAM
SMS/IVR
FPO
Soil Health Card
Crop rotation
Yield modeling
Recommendation feedback
```

These future capabilities must be added as independent modules rather than rewriting the core net-return engine.

The central product loop remains:

```text
MARKET DATA
    ↓
NET RETURN
    ↓
SELLING DECISION
    ↓
ACTUAL OUTCOME
    ↓
FEEDBACK
```

That loop is the foundation of the final platform.
