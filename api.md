# api.md

# Farm Market Intelligence Platform — API Contract

## 1. API Overview

Base path:

```text
/api/v1
```

Transport:

```text
HTTPS
```

Format:

```text
JSON
```

Backend:

```text
FastAPI
```

Deployment target:

```text
AWS Lambda + API Gateway
```

Frontend:

```text
React + TypeScript on Vercel
```

---

# 2. API Design Principles

The API must be:

- Versioned.
- JSON-based.
- Explicitly validated.
- Deterministic for business calculations.
- Safe for browser access.
- Independent of the frontend implementation.
- Friendly to real and mock data providers.

Core principle:

```text
Frontend
   ↓
API
   ↓
Application Services
   ↓
Domain / Business Logic
```

The frontend must never call `data.gov.in`, Sarvam AI, Bhashini, IMD, or future external services directly when the integration contains secrets, normalization logic, or business rules.

---

# 3. API Base URL

## Local

```text
http://localhost:8000/api/v1
```

## Production

```text
https://<api-domain>/api/v1
```

The frontend obtains the production API URL from:

```env
VITE_API_BASE_URL
```

Never hard-code the production API URL inside application components.

---

# 4. Common Headers

For JSON requests:

```http
Content-Type: application/json
```

For authenticated future endpoints:

```http
Authorization: Bearer <token>
```

The MVP may not require user authentication.

---

# 5. CORS Contract

Allowed origins are environment-driven.

Development:

```env
CORS_ORIGINS=http://localhost:5173
```

Production:

```env
CORS_ORIGINS=https://<vercel-domain>
```

Allowed methods for the MVP:

```text
GET
POST
OPTIONS
```

Allowed headers:

```text
Content-Type
Authorization
```

FastAPI should use:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
```

Do not configure:

```python
allow_origins=["*"]
```

for the production credentialed/protected configuration.

`OPTIONS` is required so browser CORS preflight requests can succeed.

---

# 6. Standard Error Format

Prefer a consistent error structure:

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Quantity must be greater than zero.",
    "details": null
  }
}
```

Do not expose:

```text
stack traces
database errors
API keys
internal exception messages
provider credentials
```

---

# 7. GET /health

## Purpose

Health check for local development, API Gateway, monitoring, and deployment validation.

### Request

```http
GET /api/v1/health
```

### Response

```json
{
  "status": "ok",
  "service": "farm-market-intelligence",
  "version": "v1"
}
```

### HTTP status

```text
200 OK
```

---

# 8. GET /commodities

## Purpose

Return supported commodities.

### Request

```http
GET /api/v1/commodities
```

### Response

```json
{
  "data": [
    {
      "id": "tomato",
      "name": "Tomato",
      "perishability": "PERISHABLE"
    },
    {
      "id": "onion",
      "name": "Onion",
      "perishability": "SEMI_DURABLE"
    }
  ]
}
```

### Notes

The MVP commodity list may initially be limited to commodities for which the selected market dataset has reliable data.

---

# 9. GET /markets

## Purpose

Return market metadata required for mandi discovery.

### Request

```http
GET /api/v1/markets
```

Optional query parameters:

```text
state
district
commodity
limit
```

### Example

```http
GET /api/v1/markets?district=Khordha&commodity=Tomato&limit=10
```

### Response

```json
{
  "data": [
    {
      "id": "market-001",
      "name": "Example Mandi",
      "state": "Odisha",
      "district": "Khordha",
      "latitude": 20.1,
      "longitude": 85.8
    }
  ]
}
```

---

# 10. GET /markets/prices

## Purpose

Return normalized mandi prices.

### Request

```http
GET /api/v1/markets/prices
```

### Query parameters

```text
commodity
state
district
market
start_date
end_date
limit
```

### Example

```http
GET /api/v1/markets/prices?commodity=Tomato&district=Khordha&limit=50
```

### Response

```json
{
  "data": [
    {
      "market_id": "market-001",
      "market_name": "Example Mandi",
      "commodity": "Tomato",
      "variety": "Local",
      "date": "2026-08-28",
      "min_price": 2200,
      "max_price": 2700,
      "modal_price": 2500,
      "source": "data.gov.in / Agmarknet",
      "retrieved_at": "2026-08-28T18:30:00Z"
    }
  ]
}
```

Prices are represented in INR per quintal.

---

# 11. POST /recommendations

## Purpose

This is the primary MVP endpoint.

It calculates:

```text
nearby markets
+
distance
+
transport cost
+
gross revenue
+
net return
+
7-day trend
+
30-day trend
+
SELL / WAIT
+
confidence
+
explanation
```

### Request

```http
POST /api/v1/recommendations
```

### Request body

```json
{
  "commodity": "Tomato",
  "quantity_kg": 500,
  "location": {
    "latitude": 20.2961,
    "longitude": 85.8245
  },
  "max_markets": 5
}
```

### Optional location form

The final frontend may provide a district instead of coordinates:

```json
{
  "commodity": "Tomato",
  "quantity_kg": 500,
  "district": "Khordha",
  "max_markets": 5
}
```

The backend must normalize the location representation before running the decision engine.

---

# 12. Recommendation Request Validation

Required:

```text
commodity
quantity_kg
location or district
```

Validation:

```text
quantity_kg > 0
latitude ∈ [-90, 90]
longitude ∈ [-180, 180]
max_markets between 3 and 5
commodity must be supported
```

Do not accept:

```text
negative quantity
NaN
Infinity
empty commodity
invalid coordinates
```

---

# 13. Recommendation Response

Example:

```json
{
  "data": {
    "query": {
      "commodity": "Tomato",
      "quantity_kg": 500,
      "quantity_quintals": 5,
      "location": {
        "latitude": 20.2961,
        "longitude": 85.8245
      }
    },
    "recommendation": {
      "action": "WAIT",
      "market_id": "market-003",
      "market_name": "Example Mandi",
      "net_return": 12600,
      "reason": "Highest estimated net return among 4 nearby markets with a positive 7-day price trend."
    },
    "markets": [
      {
        "market_id": "market-003",
        "market_name": "Example Mandi",
        "distance_km": 30.2,
        "modal_price_per_quintal": 2580,
        "quantity_quintals": 5,
        "gross_revenue": 12900,
        "transport_cost": 300,
        "net_return": 12600,
        "trend_7d_percent": 6.2,
        "trend_30d_percent": 11.4,
        "perishability": "PERISHABLE",
        "data_date": "2026-08-28"
      }
    ],
    "confidence": {
      "level": "HIGH",
      "reason": "Market data is current for the selected date."
    },
    "explanation": "Example Mandi is recommended because it provides the highest estimated net return after transport cost. Prices are up 6.2% over the last 7 days."
  }
}
```

---

# 14. Recommendation Response Rules

The response must contain:

```text
recommended action
recommended market
net return
market comparison
trend
confidence
explanation
```

The backend should expose sufficient calculation detail for the frontend to make the recommendation auditable.

---

# 15. SELL / WAIT Action Contract

Allowed enum:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

No arbitrary strings.

### Example

```json
{
  "action": "SELL_NOW"
}
```

---

# 16. Market Result Contract

Minimum market result:

```json
{
  "market_id": "market-001",
  "market_name": "Example Mandi",
  "distance_km": 25.4,
  "modal_price_per_quintal": 2500,
  "gross_revenue": 12500,
  "transport_cost": 254,
  "net_return": 12246,
  "trend_7d_percent": -4.1,
  "trend_30d_percent": -5.2
}
```

All monetary amounts are INR.

---

# 17. Trend Contract

The API should expose:

```text
trend_7d_percent
trend_30d_percent
```

Example:

```json
{
  "trend_7d_percent": 6.2,
  "trend_30d_percent": 11.4
}
```

If insufficient historical data exists:

```json
{
  "trend_30d_percent": null
}
```

with an appropriate data-quality explanation.

---

# 18. Confidence Contract

Example:

```json
{
  "level": "MEDIUM",
  "reason": "The latest available market data is two days old."
}
```

Allowed levels:

```text
HIGH
MEDIUM
LOW
```

Do not return arbitrary probability percentages during the MVP.

---

# 19. Explanation Contract

The explanation must be derived from structured calculations.

It should answer:

```text
Why this mandi?
Why sell/wait?
What data was used?
How fresh is the data?
```

Avoid generic AI prose.

Example:

```text
Mandi C is recommended because it provides the highest
estimated net return among 4 nearby markets after
transport cost. The 7-day price trend is +6.2%.
```

---

# 20. Voice Endpoint Strategy

Voice must not introduce a second recommendation algorithm.

Preferred architecture:

```text
Voice input
    ↓
Sarvam AI ASR (saaras:v3)
    ↓
structured text (English)
    ↓
POST /api/v1/recommendations
    ↓
recommendation result (English explanation)
    ↓
[NMT step if needed — verify during build]
    ↓
Sarvam AI TTS (bulbul:v3)
```

> ⚠ **Open check:** Sarvam's SDK examples do not show a translation step.
> Before wiring this flow, confirm whether `saaras:v3` outputs English or source-language text,
> and whether `bulbul:v3` accepts English input or requires pre-translated target-language text.
> Do not assume end-to-end language handling — verify against Sarvam's docs.

A dedicated voice endpoint may be introduced later if required:

```http
POST /api/v1/voice/query
```

but it should internally call the same recommendation service.

---

# 21. POST /voice/query — Future Contract

Not required for the earliest MVP if voice can be implemented client-side/backend-service-side without it.

Proposed request:

```json
{
  "language": "or",
  "text": "ଆଜି ଟମାଟୋ କେଉଁ ମଣ୍ଡିରେ ବିକ୍ରି କଲେ ଅଧିକ ଲାଭ ହେବ?"
}
```

The service extracts:

```text
commodity
quantity
location
```

when available.

If required data is missing, it should ask for the missing field rather than guessing.

---

# 22. Future Weather Endpoints

Not part of the current MVP.

Potential:

```http
GET /api/v1/weather
```

Future purpose:

```text
sell timing
transport risk
spoilage risk
```

Weather must remain an input to the selling decision rather than becoming a standalone unrelated weather product.

---

# 23. Future Storage Endpoints

Not part of the current MVP.

Potential:

```http
GET /api/v1/storage/nearby
POST /api/v1/storage/compare
```

Future inputs:

```text
warehouse location
registered capacity
availability
storage type
distance
storage cost
```

The system must distinguish:

```text
registered capacity
```

from:

```text
currently available capacity
```

---

# 24. Future Outcome Endpoint

Required later for validation.

Potential:

```http
POST /api/v1/recommendation-outcomes
```

Request:

```json
{
  "recommendation_id": "rec-123",
  "actual_market_id": "market-004",
  "actual_quantity_kg": 500,
  "actual_price_per_quintal": 2600,
  "actual_transport_cost": 320,
  "actual_net_return": 12680
}
```

Purpose:

```text
recommendation
→ actual farmer decision
→ actual sale
→ outcome dataset
```

This should not be implemented until the real-world pilot.

---

# 25. Future FPO Endpoints

Later:

```http
GET /api/v1/fpo/{fpo_id}/overview
GET /api/v1/fpo/{fpo_id}/supply
POST /api/v1/fpo/{fpo_id}/market-plan
```

These belong to the later FPO phase.

---

# 26. Future e-NAM Integration

e-NAM transaction APIs or approved integration paths are not part of the MVP contract.

Do not expose an endpoint such as:

```http
POST /api/v1/enam/sell
```

until an actual authorized integration exists.

A future integration should be isolated:

```text
Your Decision Service
        ↓
e-NAM Adapter
        ↓
Approved e-NAM integration
```

---

# 27. Pagination

Collection endpoints should support pagination when the result set can become large.

Recommended:

```text
limit
offset
```

or later:

```text
cursor
```

For the MVP, simple `limit` may be sufficient.

Example:

```http
GET /api/v1/markets?limit=20&offset=0
```

---

# 28. Filtering

Filters should be explicit query parameters.

Example:

```text
commodity
state
district
market
start_date
end_date
```

Do not encode filters inside opaque query strings.

---

# 29. Sorting

Where supported:

```text
sort
order
```

For recommendation results, ranking is fixed:

```text
net_return DESC
```

Tie-break:

```text
distance ASC
```

---

# 30. Idempotency

Recommendation calculations are read-like and deterministic for the same inputs/data snapshot.

If future transaction endpoints are introduced, mutation endpoints must use appropriate idempotency controls.

The MVP does not require transaction idempotency keys.

---

# 31. Rate Limiting

The MVP may rely on infrastructure-level limits.

For production:

```text
API Gateway throttling
+
application-level rate limits where required
```

Public recommendation endpoints should eventually have abuse protection.

---

# 32. External API Credentials

Government/external credentials must stay on the backend.

Never send:

```text
DATA_GOV_API_KEY
BHASHINI_API_KEY
AWS credentials
```

to the React client.

---

# 33. API Data Source Metadata

Where practical, recommendation responses should retain:

```text
source
source_timestamp
retrieved_at
```

This supports:

```text
confidence
auditability
explanation
debugging
```

---

# 34. API Status Codes

Expected successful codes:

```text
200 OK
201 Created
```

Use `201 Created` only for actual resource creation.

Validation:

```text
400
422
```

Not found:

```text
404
```

Rate limit:

```text
429
```

External dependency failure:

```text
502 / 503
```

Do not return `200` for a failed business operation merely to simplify frontend handling.

---

# 35. FastAPI Router Organization

Suggested router boundaries:

```text
/api/v1/health
/api/v1/commodities
/api/v1/markets
/api/v1/recommendations
/api/v1/voice
```

Future:

```text
/api/v1/weather
/api/v1/storage
/api/v1/outcomes
/api/v1/fpo
/api/v1/enam
```

Each router should call application services rather than implement domain calculations itself.

---

# 36. API Security Boundary

The API boundary is responsible for:

```text
HTTP validation
CORS
authentication when added
rate limiting
request size
response serialization
```

The domain layer is responsible for:

```text
distance
transport
net return
trend
recommendation
confidence
```

Do not mix them.

---

# 37. Real vs Mock API Providers

Market data provider:

```text
MarketDataPort
 ├── DataGovMarketDataClient
 └── MockMarketDataClient
```

Voice provider:

```text
LanguagePort
 ├── SarvamClient          ← Phase 0 (sarvamai SDK)
 └── BhashiniClient        ← viable alternate, same port — not Phase 0
```

Future weather:

```text
WeatherPort
 ├── IMDClient
 └── MockWeatherClient
```

Future storage:

```text
StoragePort
 ├── WDRAClient
 └── MockStorageClient
```

---

# 38. API Testing Contract

At minimum test:

```text
GET /health
GET /commodities
GET /markets
GET /markets/prices
POST /recommendations
```

Recommendation tests must verify:

```text
quantity conversion
distance
transport
net return
ranking
trend
sell/wait
confidence
explanation
```

---

# 39. Example End-to-End API Call

Request:

```http
POST /api/v1/recommendations
Content-Type: application/json
```

```json
{
  "commodity": "Tomato",
  "quantity_kg": 500,
  "location": {
    "latitude": 20.2961,
    "longitude": 85.8245
  },
  "max_markets": 4
}
```

Backend:

```text
validate
    ↓
load market prices
    ↓
find candidate mandis
    ↓
calculate distance
    ↓
calculate transport
    ↓
calculate gross revenue
    ↓
calculate net return
    ↓
calculate trend
    ↓
apply recommendation rules
    ↓
calculate confidence
    ↓
generate explanation
    ↓
return JSON
```

Frontend:

```text
render recommendation
render ranking
render explanation
render confidence
```

---

# 40. API Contract Rule

Any change to:

```text
request fields
response fields
enum values
HTTP method
URL
validation rules
error format
```

must update this document and the backend/frontend implementation together.

Do not silently change the API contract.

---

# 41. MVP API Surface

The minimum required production-capable API is:

```text
GET  /api/v1/health
GET  /api/v1/commodities
GET  /api/v1/markets
GET  /api/v1/markets/prices
POST /api/v1/recommendations
```

Everything else is optional or future scope.

---

# 42. API North Star

The API should make this possible with one principal operation:

```text
POST /api/v1/recommendations
```

Input:

```text
commodity
+
quantity
+
location
```

Output:

```text
nearby markets
+
prices
+
transport
+
net returns
+
trend
+
SELL / WAIT
+
explanation
+
confidence
```

This is the API representation of the product's core value proposition.

---

# 43. Frontend API Client Contract (src/services/api.ts)

All HTTP calls from the React frontend must go through:

```text
src/services/api.ts
```

## Base URL

The base URL is read from:

```env
VITE_API_BASE_URL=http://localhost:8000
```

in development, and from the Vercel environment variable in production.

## ApiError contract

`api.ts` must export a typed error class:

```ts
export class ApiError extends Error {
  constructor(
    public readonly code: string,
    public readonly message: string,
    public readonly status: number,
    public readonly details?: unknown
  ) {
    super(message);
    this.name = "ApiError";
  }
}
```

Every API function must catch non-2xx responses and throw `ApiError`.

## Error parsing

Parse the standard backend error envelope:

```ts
const body = await response.json();
throw new ApiError(
  body.error?.code ?? "UNKNOWN_ERROR",
  body.error?.message ?? "An unexpected error occurred.",
  response.status,
  body.error?.details
);
```

## Centralized request helper

Example pattern:

```ts
async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const url = `${import.meta.env.VITE_API_BASE_URL}${path}`;
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(
      body.error?.code ?? "UNKNOWN_ERROR",
      body.error?.message ?? `HTTP ${response.status}`,
      response.status,
      body.error?.details
    );
  }
  return response.json() as Promise<T>;
}
```

All domain service files (`recommendations.ts`, `markets.ts`, `voice.ts`) call this helper, not `fetch` directly.

## Rules

```text
✅ All fetch calls go through api.ts
✅ ApiError is thrown for non-2xx
✅ Network errors are caught and re-thrown as ApiError
✅ Components/hooks receive typed data or ApiError, never raw Response
❌ No component calls fetch() directly
❌ No scattered try/catch around fetch in components
```
