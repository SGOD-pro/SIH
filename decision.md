# decision.md

# Farm Market Intelligence Platform — Architecture & Product Decisions

This document records important decisions and the reasoning behind them.

The purpose is to avoid repeatedly reconsidering settled choices during implementation.

---

# D-001 — Product Focus

## Decision

The product will focus on:

> **Helping farmers decide where and when to sell produce for maximum estimated net return.**

## Reason

Raw mandi prices already exist.

The product differentiation is the decision layer:

```text
price
+
distance
+
transport cost
+
trend
→
net return
→
sell/wait
```

The current problem statement is:

> Farmers lack a simple, location-aware way to know where, when, and how to sell their produce for maximum net return.

---

# D-002 — MVP Scope

## Decision

The MVP contains four primary components:

1. Price + trend engine.
2. Net-return calculator.
3. Voice + multilingual interface.
4. Confidence + explanation layer.

## Reason

These directly support the problem statement while remaining feasible for the 12-hour university-selection build.

---

# D-003 — No Soil in MVP

## Decision

Soil condition/fertility is not part of the current MVP.

## Reason

The current problem is market-selling optimization, not crop production planning.

Soil becomes relevant to the later farm-cycle product through:

```text
Soil Health Card
+
crop history
+
crop rotation
```

but adding it now would expand the problem unnecessarily.

---

# D-004 — No Crop Rotation in MVP

## Decision

Crop rotation is a Phase 3 capability.

## Reason

Crop rotation requires:

- Crop history.
- Soil history.
- Agronomic rules.
- Real farmer outcomes.

Building it before those data sources exist would create an impressive-looking but weakly validated recommendation system.

---

# D-005 — Use Official Mandi Data

## Decision

Primary mandi-price source:

```text
data.gov.in
```

using Agmarknet-sourced market-price data where available.

## Reason

This provides publicly checkable data and makes the core recommendation defensible in front of judges.

The system should attribute the source rather than pretending the data is proprietary.

---

# D-006 — No ML Price Prediction in MVP

## Decision

Use transparent 7-day and 30-day trend calculations.

## Reason

The 12-hour time constraint does not justify a complex forecasting model.

A transparent trend:

```text
easy to implement
easy to explain
easy to test
```

and avoids unsupported claims about predictive accuracy.

---

# D-007 — Net Return Is the Main Differentiator

## Decision

Rank mandis by estimated net return, not raw price.

## Reason

A distant mandi can have a higher quoted price but produce a lower farmer return after transportation.

Example:

```text
Mandi A
₹2,500/q
20 km

Mandi B
₹2,700/q
70 km

The highest price is not necessarily the highest return.
```

This provides the clearest differentiation from simple price dashboards.

---

# D-008 — Use Modal Price

## Decision

Use mandi modal price as the primary price for MVP calculations.

## Reason

Modal price is a better central market price representation than blindly using the daily maximum.

Using maximum price could make recommendations look artificially attractive.

---

# D-009 — Normalize Quantity to Quintals

## Decision

The backend converts:

```text
kg → quintals
```

before using mandi prices.

## Reason

Mandi prices are generally represented on a per-quintal basis in the selected dataset.

Formula:

```text
quintals = kg / 100
```

---

# D-010 — Haversine Distance for MVP

## Decision

Use Haversine distance rather than live road-routing APIs.

## Reason

Haversine is:

- Fast.
- Deterministic.
- Free.
- Easy to implement.
- Sufficient for a first-order transport estimate.

Road routing can be introduced later.

The UI should make clear that the MVP distance is geographic/straight-line unless road routing is added.

---

# D-011 — Configurable Freight Rate

## Decision

Use a configurable per-km-per-quintal freight assumption for the MVP.

## Reason

Live transporter pricing is not necessary to demonstrate the core algorithm.

However, the value must be explicitly disclosed as:

```text
demo assumption
```

unless supported by a verified source.

Phase 1 should replace the assumption with actual local transport data.

---

# D-012 — Simple Perishability Categories

## Decision

Use:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

instead of a mathematical spoilage model.

## Reason

A validated spoilage model would require substantially more data.

The MVP only needs perishability as contextual information for the wait decision.

---

# D-013 — Deterministic Sell/Wait Rules

## Decision

Use transparent heuristic thresholds based on 7-day and 30-day trends.

## Reason

Judges should be able to understand exactly why the product recommends:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

The system can become more sophisticated after collecting actual outcome data.

---

# D-014 — No Fake AI Confidence

## Decision

Confidence is qualitative:

```text
HIGH
MEDIUM
LOW
```

and is based on data freshness/completeness.

## Reason

A fabricated percentage such as:

```text
93% confidence
```

would imply model calibration that the MVP does not have.

---

# D-015 — LLM Is Not the Decision Maker

## Decision

LLM functionality, if used, is restricted to language interaction.

## Reason

Arithmetic and decision rules should be deterministic.

The LLM may:

```text
parse user language
generate natural explanations
translate
```

but it must not invent:

```text
price
distance
transport
net return
trend
recommendation
```

---

# D-016 — Voice Reuses Core Recommendation API

## Decision

Voice requests must call the same recommendation service used by the web interface.

## Reason

This prevents two separate business-logic paths from producing contradictory results.

```text
Dashboard
    ↓
Recommendation Service

Voice
    ↓
Recommendation Service
```

---

# D-017 — Bhashini as Preferred Language Layer

## Decision

Use Bhashini when integration is available and stable.

## Reason

The project is intended for Indian farmers, so multilingual and voice access is strategically important.

Bhashini also aligns with India's public digital-language infrastructure.

The voice layer remains optional during the earliest 12-hour build if it blocks the core recommendation engine.

---

# D-018 — Modular Monolith

## Decision

FastAPI will be implemented as a modular monolith for the MVP.

## Reason

Microservices would add unnecessary:

- deployment complexity
- network overhead
- debugging difficulty
- local-development friction

The internal modules still have clean boundaries so services can be extracted later if justified.

---

# D-019 — React + FastAPI

## Decision

Frontend:

```text
React + TypeScript
```

Backend:

```text
FastAPI + Python
```

## Reason

This matches the team's likely development speed and supports a clean REST architecture.

FastAPI provides strong validation through Pydantic and is suitable for Lambda-compatible ASGI deployment.

---

# D-020 — Vercel for Frontend

## Decision

Deploy the React application to Vercel.

## Reason

Vercel provides a simple deployment workflow for the frontend and is well suited for a fast hackathon project.

---

# D-021 — AWS Lambda for Backend

## Decision

Deploy FastAPI through AWS Lambda with API Gateway/compatible ASGI integration.

## Reason

This fits the project's serverless direction and keeps infrastructure lightweight for variable traffic.

The FastAPI application must remain stateless.

---

# D-022 — Explicit CORS

## Decision

Production CORS uses an allowlist of known frontend origins.

## Reason

Using:

```text
allow_origins=["*"]
```

in a production application with credentials or protected APIs is unnecessarily permissive.

CORS configuration comes from environment variables.

Allowed methods initially:

```text
GET
POST
OPTIONS
```

---

# D-023 — External Providers Behind Adapters

## Decision

Government and external services must be isolated behind clients/adapters.

Examples:

```text
MarketDataClient
BhashiniClient
WeatherClient (future)
WarehouseClient (future)
```

## Reason

This enables:

```text
real provider
```

to be replaced with:

```text
mock provider
```

without rewriting domain logic.

---

# D-024 — Real Data + Controlled Mocking

## Decision

Use real data where accessible and mock only what cannot reasonably be integrated within the MVP timeframe.

## Reason

The project should maximize credibility without allowing unstable external APIs to destroy the demo.

Mocked components must be labeled.

---

# D-025 — Do Not Fake Live Integrations

## Decision

Do not present simulated e-NAM transactions, live warehouse availability, or fabricated ML predictions as real.

## Reason

A transparent mock is defensible.

A false claim about live integration can immediately damage judge trust.

---

# D-026 — e-NAM Is a Later Integration

## Decision

e-NAM transaction execution belongs in Phase 2 or later.

## Reason

The MVP's job is to produce the best selling decision.

Transaction workflows require registration/KYC/platform integration constraints that are outside the 12-hour build.

---

# D-027 — Warehouse Availability Is Later

## Decision

Storage intelligence begins with available registered warehouse metadata where possible.

Live occupancy/availability is later.

## Reason

Static warehouse location/capacity information is different from real-time available storage.

The application must not confuse the two.

---

# D-028 — Weather Is Not Core MVP

## Decision

Weather is excluded from the first core MVP calculation.

## Reason

The original problem is about market selling decisions.

Weather can later improve sell timing, transport risk, and spoilage risk, but including it in the first 12-hour build increases dependency and scope without being necessary to prove the core value proposition.

---

# D-029 — Pilot Before Advanced Intelligence

## Decision

After the MVP, the first phase is real-world validation with 20–50 farmers or an FPO.

## Reason

The strongest future dataset is:

```text
recommendation
→ farmer action
→ actual sale
→ actual net return
```

This ground truth should guide later improvements.

---

# D-030 — Crop Rotation Depends on Real Farm Data

## Decision

Crop rotation is Phase 3.

## Reason

A meaningful rotation recommendation requires:

```text
previous crop
+
soil condition
+
water availability
+
local agronomy
+
market outlook
+
observed outcomes
```

The project should earn this capability through data collection instead of adding a speculative recommendation engine early.

---

# D-031 — Yield Prediction Requires Outcome Data

## Decision

Do not present yield prediction as a validated MVP feature.

## Reason

A credible yield model requires appropriate historical training data and validation.

Later:

```text
farm history
+
season
+
crop
+
weather
+
soil
+
actual yield
```

can support a validated model.

---

# D-032 — FPO Becomes Important After Core Validation

## Decision

The FPO dashboard is a later-stage feature.

## Reason

The FPO model becomes much stronger once the platform has proven individual recommendation usefulness and has actual farm/outcome records to aggregate.

Then:

```text
individual farmers
→ aggregate supply
→ storage
→ buyers
→ markets
```

becomes a meaningful extension.

---

# D-033 — Documentation Is a Project Artifact

## Decision

Project knowledge is maintained in:

```text
project.md
project-requirement.md
architecture.md
boundary.md
rules.md
folder-structure.md
project-picture.md
decision.md
phases.md
api.md
```

## Reason

The project will evolve quickly during the hackathon.

Documentation prevents repeated rediscovery and keeps the implementation consistent.

---

# D-034 — Memory Is a Project Checkpoint

## Decision

Material changes to scope, architecture, deployment, or major decisions should also be reflected in persistent project memory.

## Reason

Future work should not require rereading every old file or Git commit to rediscover settled decisions.

Memory stores the current baseline; detailed implementation remains in Markdown files and the repository.

---

# D-035 — MVP Success Metric

## Decision

The MVP's primary success criterion is not:

```text
number of features
```

It is:

> **Can the system produce a clear, reproducible, transport-adjusted selling recommendation from real/traceable market data?**

## Reason

That is the smallest complete proof of the product's central hypothesis.

---

# D-036 — Final Product Direction

## Decision

The long-term product evolves from:

```text
Where should I sell?
```

to:

```text
What is the best economic decision for my farm right now?
```

## Evolution

```text
Mandi Intelligence
      ↓
Net Return
      ↓
Sell / Wait
      ↓
Weather + Storage
      ↓
e-NAM / Transactions
      ↓
Soil + Crop History
      ↓
Crop Rotation + Yield
      ↓
FPO / Finance / Scale
```

The core decision engine remains the foundation.
