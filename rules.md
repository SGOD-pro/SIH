# rules.md

# Farm Market Intelligence Platform — Engineering & Backend Rules

## 1. Purpose

These rules define the non-negotiable engineering conventions for the project.

The goal is to keep the MVP:

- Fast to build.
- Easy to understand.
- Deterministic.
- Secure.
- Modular.
- Deployable on Vercel + AWS Lambda.
- Honest about real versus mocked data.
- Extendable without rewriting the core.

---

# 2. Core Product Rule

The current MVP exists to answer:

> **Where and when should a farmer sell to maximize estimated net return?**

The core calculation chain is:

```text
Market Price
    +
Distance
    +
Transport Cost
    +
Trend
    +
Perishability Context
    ↓
Net Return
    ↓
SELL / WAIT
```

Do not introduce unrelated decision factors into the MVP.

---

# 3. MVP Scope Rule

The MVP includes:

```text
✅ Agmarknet/data.gov.in mandi prices
✅ 7-day trend
✅ 30-day trend
✅ Nearby mandi discovery
✅ Distance calculation
✅ Transport cost
✅ Net-return ranking
✅ Simple perishability classification
✅ SELL_NOW / WAIT / NO_STRONG_SIGNAL
✅ Explanation
✅ Data-freshness confidence
✅ Voice/multilingual interface where feasible
```

The MVP does not include:

```text
❌ Soil fertility detection
❌ Crop rotation
❌ Yield prediction
❌ Disease detection
❌ Live warehouse availability
❌ e-NAM transaction execution
❌ FPO dashboard
❌ Credit scoring
❌ Insurance recommendations
❌ Export intelligence
```

---

# 4. Backend Ownership Rule

Business logic belongs in FastAPI.

The frontend must not implement authoritative calculations for:

- Net return.
- Transport cost.
- Trend.
- Recommendation.
- Confidence.
- Market ranking.

Frontend calculations may be used only for presentation, formatting, or immediate UX feedback.

---

# 5. API Versioning Rule

All public API routes must use versioning:

```text
/api/v1/...
```

Do not create unversioned production business endpoints such as:

```text
/api/recommend
```

Prefer:

```text
/api/v1/recommendations
```

---

# 6. HTTP Method Rules

Use HTTP methods semantically:

```text
GET
```

For read-only operations.

```text
POST
```

For recommendation requests or operations that submit a calculation/input payload.

The MVP should not use:

```text
PUT
PATCH
DELETE
```

unless the feature actually requires mutation.

---

# 7. CORS Rules

Production CORS must use explicit origins.

Allowed origin examples:

```text
http://localhost:5173
https://<production-vercel-domain>
```

Never use broad production configuration:

```python
allow_origins=["*"]
```

when credentials or protected APIs are involved.

Use environment-driven configuration.

Example:

```python
allowed_origins = [
    origin.strip()
    for origin in settings.cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
```

---

# 8. CORS Preflight Rule

The backend must allow browser preflight requests.

Required:

```text
OPTIONS
```

This is normally handled by FastAPI's `CORSMiddleware`.

Do not create duplicated manual CORS handling inside every endpoint.

Do not return a manually invented CORS header from each route unless there is a specific infrastructure reason.

---

# 9. CORS Environment Rule

Development:

```env
CORS_ORIGINS=http://localhost:5173
```

Production:

```env
CORS_ORIGINS=https://your-app.vercel.app
```

Multiple origins may be comma-separated:

```env
CORS_ORIGINS=http://localhost:5173,https://your-app.vercel.app
```

The backend should reject requests from unlisted browser origins through CORS policy.

CORS is not authentication. It must never be treated as an authorization mechanism.

---

# 10. HTTP Error Rules

Use correct HTTP semantics.

Examples:

```text
400 Bad Request
```

for malformed requests when appropriate.

```text
404 Not Found
```

when a requested resource does not exist.

```text
422 Unprocessable Entity
```

for Pydantic validation failures.

```text
429 Too Many Requests
```

when rate limiting is implemented.

```text
502 Bad Gateway
```

when an upstream external service fails and the application cannot provide a usable fallback.

```text
503 Service Unavailable
```

when the application is temporarily unable to serve the request.

Never return HTTP 200 for a failed recommendation and hide the failure inside a generic message.

---

# 11. Request Validation Rules

Validate all external input.

Required validations:

```text
quantity_kg > 0
latitude ∈ [-90, 90]
longitude ∈ [-180, 180]
commodity != empty
```

Reject:

```text
NaN
Infinity
negative quantity
invalid coordinates
empty commodity
unrecognized enum values
```

Pydantic models are the first validation layer.

Business-level validation happens inside the appropriate service.

---

# 12. Units Rule

Every physical/economic value must have a known unit.

Examples:

```text
quantity_kg → kg
quantity_quintals → quintal
distance_km → km
modal_price_per_quintal → currency/quintal
transport_rate → currency/quintal/km
transport_cost → currency
net_return → currency
```

Never pass a number through the system without knowing its unit.

---

# 13. Quantity Normalization Rule

Convert farmer-entered quantity to quintals before using mandi prices.

```text
quantity_quintals = quantity_kg / 100
```

Mandi price and quantity must never be multiplied before unit normalization.

---

# 14. Currency Rule

Use one internal currency representation.

For the MVP:

```text
INR
```

Frontend may format:

```text
₹12,600
```

Backend should store numeric values without formatting symbols.

---

# 15. Mandi Price Rule

Use:

```text
modal_price
```

as the primary price for net-return comparison unless the product explicitly documents another price choice.

Do not silently substitute:

```text
max_price
```

for:

```text
modal_price
```

because it creates an optimistic and potentially misleading estimate.

---

# 16. Source Attribution Rule

All market data must have source metadata.

At minimum:

```text
source
source_updated_at
retrieved_at
```

Preferred:

```text
source = data.gov.in / Agmarknet
```

The UI should provide a way to identify that the data originates from the stated public source.

---

# 17. Data Freshness Rule

Never hide the age of market data.

Every recommendation should know:

```text
data_timestamp
```

and determine:

```text
HIGH
MEDIUM
LOW
```

confidence using documented freshness rules.

---

# 18. No Fake Confidence Rule

Never output arbitrary values such as:

```text
AI confidence: 97.4%
```

unless a validated probabilistic model actually produces that value and its meaning is documented.

For the MVP use:

```text
HIGH
MEDIUM
LOW
```

with an explicit reason.

---

# 19. Freight Rate Rule

The freight rate must be:

- Configurable.
- Traceable to its source or explicitly documented as an assumption.
- Returned as part of the calculation context.

Never describe a demo assumption as:

```text
"official government freight rate"
```

unless verified.

---

# 20. Net Return Rule

Core MVP calculation:

```text
quantity_quintals = quantity_kg / 100

gross_revenue =
modal_price × quantity_quintals

transport_cost =
distance_km × freight_rate × quantity_quintals

net_return =
gross_revenue - transport_cost
```

Future storage scenarios may subtract storage costs.

Do not introduce undocumented financial deductions.

---

# 21. No Double-Counting Rule

Do not subtract the same cost twice.

For example, if transport cost is already included in:

```text
net_return
```

the explanation must not present it as another independent deduction.

The calculation pipeline must maintain a clear cost ledger.

---

# 22. Trend Rules

MVP trend must be transparent.

Required:

```text
7-day trend
30-day trend
```

No hidden ML model.

Trend thresholds must be configurable.

Example:

```env
TREND_UP_THRESHOLD=3
TREND_DOWN_THRESHOLD=-3
```

The exact thresholds are MVP heuristics and must not be presented as scientifically established values.

---

# 23. Trend Data Sufficiency Rule

Do not calculate a fake 30-day trend if fewer than the required historical observations are available.

Possible behavior:

```text
insufficient_data
```

and show:

> Not enough recent data to calculate a reliable 30-day trend.

Do not fill missing history with invented values.

---

# 24. Missing Data Rule

Never silently replace missing market values with:

```text
0
```

For prices, zero is a valid-looking number that can corrupt rankings.

Use:

```text
null
```

or exclude the record from the applicable calculation with an explicit reason.

---

# 25. Market Ranking Rule

Primary sort:

```text
net_return DESC
```

Secondary deterministic tie-breakers may be:

```text
distance ASC
data_freshness DESC
```

The API and frontend must show the same ranking.

---

# 26. Nearby Mandi Rule

The MVP should return only a small useful set:

```text
3–5 relevant nearby mandis
```

Do not display dozens of markets in the primary recommendation screen.

The product must remain decision-focused.

---

# 27. Commodity Matching Rule

Commodity matching must be normalized.

Examples of possible source differences:

```text
Tomato
tomato
TOMATO
```

must map to the same internal commodity identifier where appropriate.

Do not use uncontrolled text matching everywhere.

Create a normalization layer.

---

# 28. Perishability Rule

Use only three MVP categories:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

Perishability is contextual metadata.

It must not be presented as a precise spoilage prediction.

---

# 29. Recommendation Rule

Possible actions:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

Every action must be generated by a documented deterministic rule during the MVP.

Do not let an LLM freely choose the recommendation.

---

# 30. Recommendation Explainability Rule

Every recommendation must expose:

```text
recommended_market
net_return
price
distance
transport_cost
trend
data_freshness
reason
```

The user must be able to understand why the result was selected.

---

# 31. LLM Rule

An LLM, if used, is not the source of truth for:

```text
price
distance
transport
net_return
trend
recommendation
```

The LLM may be used for:

```text
natural-language interaction
parameter extraction
translation
response phrasing
```

only after deterministic backend calculations.

---

# 32. Voice Architecture Rule

Voice must reuse the same recommendation API.

Correct:

```text
Voice
 ↓
Text / structured intent
 ↓
Recommendation Service
 ↓
Result
 ↓
TTS
```

Incorrect:

```text
Voice
 ↓
LLM
 ↓
LLM independently guesses recommendation
```

---

# 33. External API Rule

No route handler should contain raw external HTTP integration logic.

Bad:

```python
@router.get(...)
async def prices():
    response = await httpx.get(...)
```

Prefer:

```text
Router
 ↓
Service
 ↓
External Client / Adapter
 ↓
Provider
```

This allows real and mock providers to be swapped.

---

# 34. External API Timeout Rule

Every external API call must have a timeout.

Never allow an external provider to hold a request indefinitely.

Use separate timeout configuration for:

```text
connect
read
write
pool
```

where supported.

---

# 35. External Failure Rule

If an external provider fails:

```text
1. Log the failure.
2. Return a controlled error or fallback.
3. Never leak provider credentials/errors.
4. Do not fabricate real-time data.
```

A cached/locally stored official snapshot may be used if explicitly identified as cached/stale data.

---

# 36. Mock Data Rule

Mock data may be used when the external source is not available for the MVP.

But it must be:

```text
explicit
controlled
documented
replaceable
```

Never silently label mock data as live government data.

---

# 37. Demo Data Rule

University/demo scenarios should be deterministic.

Use seeded or fixed demo inputs so the team can reproduce:

```text
highest price ≠ highest net return
positive trend → WAIT
negative trend → SELL_NOW
```

The demo must not depend on a fragile third-party service unless required.

---

# 38. Secret Management Rule

Never commit:

```text
API keys
JWT secrets
database passwords
Sarvam AI credentials
Bhashini credentials (if used in future)
data.gov.in credentials
AWS credentials
```

to Git.

Use:

```text
.env
```

locally and deployment-platform environment variables in production.

Commit only:

```text
.env.example
```

with placeholder values.

---

# 39. Frontend Environment Rule

Only public configuration belongs in Vite frontend environment variables.

Example:

```env
VITE_API_BASE_URL=https://api.example.com
```

Never place private API keys in:

```text
VITE_*
```

because frontend environment variables are exposed to the browser bundle.

---

# 40. Database Rule

**Phase 0 (MVP):** No database. The data layer uses a pre-fetched CSV snapshot loaded at startup.

```text
data/normalized/market_prices.csv
data/normalized/markets.csv
```

Do not introduce DynamoDB, PostgreSQL, or SQLite during the Phase 0 build.

**Phase 1+:** When the recommendation-outcomes endpoint is built (the first feature that actually needs to persist data), introduce Amazon DynamoDB as the AWS-native persistent database. If file storage is required, use AWS S3. If AI/LLM capabilities are required, use AWS Bedrock models.

Do not rely on Lambda's local filesystem for persistent production data.

---

# 41. Lambda Rule

The FastAPI application must be stateless across invocations.

Never assume:

```text
same container
same process
same memory
same filesystem state
```

between requests.

---

# 42. Lambda Timeout Rule

MVP API operations should be optimized for short request lifetimes.

Do not perform unnecessary long-running ingestion jobs inside the recommendation request.

Separate future ingestion/background jobs from synchronous recommendation requests.

---

# 43. Caching Rule

Cache public market data when appropriate.

Cache keys must include relevant dimensions, such as:

```text
commodity
market
date/range
```

Never return one commodity's cached result for another commodity.

---

# 44. Logging Rule

Logs should help answer:

```text
what request happened?
what service failed?
what external provider failed?
what data timestamp was used?
```

Do not log:

```text
API keys
authorization headers
passwords
sensitive farmer information
```

Use structured logging where practical.

---

# 45. Observability Rule

At minimum, production logs should include:

```text
request_id
route
status_code
latency
error_code
external_service
```

Recommendation-specific logs should avoid unnecessary personal information.

---

# 46. API Response Rule

All endpoints should return predictable JSON structures.

Do not return different shapes for equivalent success paths.

Use consistent fields such as:

```text
data
error
meta
```

where a shared response envelope is adopted.

---

# 47. Documentation Rule

Every externally visible API must be documented in:

```text
api.md
```

Every architectural decision that materially changes implementation must be recorded in:

```text
decision.md
```

Scope changes must update:

```text
phases.md
project.md
```

when applicable.

---

# 48. Dependency Rule

Do not introduce a dependency just because it is popular.

For every dependency ask:

```text
Does the MVP actually need it?
Can standard library/FastAPI solve it?
Does it complicate Lambda deployment?
```

Avoid dependency bloat during the hackathon.

---

# 49. Module Boundary Rule

Dependencies should flow inward toward business logic.

Preferred:

```text
API
 ↓
Application Service
 ↓
Domain Logic
 ↓
Repository / External Adapter
```

Not:

```text
Database
 ↓
Router
 ↓
random utility
 ↓
frontend-specific logic
```

---

# 50. Circular Dependency Rule

No circular module imports.

If two modules need each other's functionality, extract the shared abstraction or move orchestration into a higher-level service.

---

# 51. Domain Calculation Purity Rule

The core calculations should be as pure and deterministic as possible.

Examples:

```text
calculate_distance()
calculate_transport_cost()
calculate_net_return()
calculate_trend()
rank_markets()
```

These should be easy to unit test without network access.

---

# 52. Testing Rule

Do not test only the frontend.

Backend unit tests must cover:

```text
quantity conversion
distance
transport
net return
trend
ranking
recommendation
confidence
validation
```

---

# 53. Regression Rule

Every discovered bug in a core calculation must become a regression test.

Example:

```text
500 kg × ₹2,580/q
```

must always normalize to:

```text
5 quintals
```

before revenue calculation.

---

# 54. Frontend Rule

Frontend should consume structured APIs and render them.

Do not duplicate recommendation logic in React.

If the UI wants a "recommended" badge:

```text
backend → recommendation.action
```

not:

```text
frontend independently checks trend
```

---

# 55. Loading State Rule

Every API request displayed in the UI must have:

```text
loading
success
empty
error
```

states.

Do not leave the user staring at a frozen interface.

---

# 56. Accessibility Rule

Important farmer-facing information must not depend on color alone.

For example:

```text
GREEN + "WAIT"
RED + "SELL NOW"
```

not just a green/red dot.

Voice should supplement, not replace, readable information.

---

# 57. Farmer UX Rule

Prefer actionable language.

Bad:

```text
Trend coefficient: +0.062
```

Good:

```text
Prices are up 6.2% over the last 7 days.
```

The user should see:

```text
What?
Why?
What should I do?
```

without needing financial expertise.

---

# 58. Data Honesty Rule

Never claim:

```text
live
real-time
official
AI predicted
scientifically validated
```

unless the project can substantiate the claim.

Use:

```text
updated today
cached
demo assumption
simulated
historical
```

where appropriate.

---

# 59. Roadmap Boundary Rule

Future features must not leak into current MVP requirements.

Future features include:

```text
IMD weather
WDRA storage capacity
e-NAM execution
SMS/IVR
FPO
Soil Health Card
Crop rotation
Yield models
Fintech
Export
```

These can influence architecture extension points but cannot block the current MVP.

---

# 60. No Scope Creep Rule

During the 12-hour build, if a proposed feature does not directly strengthen:

```text
price
→ net return
→ trend
→ sell/wait
→ explanation
```

defer it.

---

# 61. Deployment Rule

Before production deployment verify:

```text
frontend builds
backend starts
Lambda handler works
CORS works
API URL is correct
environment variables exist
no secrets are bundled
health endpoint succeeds
recommendation endpoint succeeds
```

---

# 62. Git Rule

Use small, meaningful commits.

Examples:

```text
feat: add mandi price service
feat: add net return calculator
feat: add trend engine
feat: add recommendation endpoint
fix: normalize kg to quintals
fix: restrict production cors origins
docs: update architecture
```

Do not make one giant commit containing the entire application when avoidable.

---

# 63. Branch Rule

For rapid development:

```text
main
```

should remain deployable.

Use feature branches when the team has multiple contributors.

Do not leave production broken on `main` for extended periods.

---

# 64. Documentation Synchronization Rule

When code changes architecture or behavior, update documentation in the same development cycle.

Examples:

```text
new API
→ api.md

new module
→ architecture.md

new environment variable
→ project-requirement.md

new architectural trade-off
→ decision.md

new phase scope
→ phases.md
```

---

# 65. Final Engineering Rule

The project should optimize for:

```text
Correctness
>
Explainability
>
Reliability
>
Security
>
Simplicity
>
Feature count
```

A smaller system that produces a defensible recommendation is better than a large system with fabricated intelligence.

---

# 66. Frontend Stack Rule

The frontend must use:

```text
Vite (latest)
React (latest)
TypeScript (TSX)
Tailwind CSS (latest)
shadcn/ui via MCP only
```

Do not hand-write component clones of shadcn/ui primitives (Button, Input, Card, Badge, etc.).

Always install shadcn/ui components through the MCP tool.

Do not use other UI libraries (Chakra, MUI, Ant Design) unless explicitly approved.

---

# 67. Tailwind Rule

Design tokens (colors, radius, spacing, typography) must be configured in:

```text
tailwind.config.ts
```

and reference the values defined in `design.md`.

Do not hard-code hex colors or spacing values in component class lists.

Use CSS custom properties for dynamic theming where Tailwind falls short.

---

# 68. Centralized API Client Rule

All API calls must go through a single centralized file:

```text
src/services/api.ts
```

No component, hook, or page may call `fetch` or `axios` directly.

Correct:

```text
Component
  ↓
hook (useRecommendation)
  ↓
src/services/api.ts
  ↓
HTTP
```

Incorrect:

```text
Component
  ↓
fetch('/api/v1/recommendations')
```

---

# 69. Centralized Frontend Error Handling Rule

`src/services/api.ts` must handle all API errors centrally.

Every API function must:

1. Catch HTTP errors and network errors.
2. Parse the standard error envelope `{ error: { code, message } }`.
3. Throw a typed `ApiError` class so callers can pattern-match.
4. Never silently swallow errors.

No component should contain its own raw `try/catch` around `fetch`.

Components receive either the resolved data or a typed error.

---

# 70. Backend Tooling Rule

The backend must use:

```text
uv     — package manager and virtual-environment manager
uv venv — create isolated environment
Python 3.14
```

Do not use:

```text
pip install          (use: uv add)
virtualenv / venv    (use: uv venv)
conda
pipenv
poetry
```

The project's Python version must be pinned in:

```text
backend/.python-version
```

Example content:

```text
3.14
```

---

# 71. Backend Dependency Management Rule

All backend dependencies must be declared in:

```text
backend/pyproject.toml
```

Managed by `uv`.

Do not commit a hand-maintained `requirements.txt` as the primary dependency source.

A `requirements.txt` may be generated for Lambda packaging if needed:

```bash
uv export --format requirements-txt > requirements.txt
```

but it is a derived artifact, not the authoritative source.

---

# 72. Centralized Backend Config Rule

All environment variable reads must go through a single centralized module:

```text
app/core/config.py
```

Using Pydantic `BaseSettings`.

No module may call `os.environ` or `os.getenv` outside of `config.py`.

Correct:

```python
# app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    cors_origins: str = "http://localhost:5173"
    default_freight_rate: float = 2.0
    data_gov_api_key: str = ""
    ...

settings = Settings()
```

Incorrect:

```python
# scattered throughout codebase
import os
api_key = os.getenv("DATA_GOV_API_KEY")
```

All modules import `settings` from `app.core.config`, never from `os`.
