# phases.md

# Farm Market Intelligence Platform — Implementation Phases

## 1. Phase Strategy

The project is intentionally developed in stages.

The MVP is not the final product.

The MVP proves one narrow hypothesis:

> Can public mandi-price data be converted into a trustworthy, location-aware selling decision based on estimated net return?

Everything after the MVP should be added only when it strengthens that core loop.

```text
MVP
 ↓
Real-world validation
 ↓
Better decision inputs
 ↓
Action / transaction integration
 ↓
Farm-cycle intelligence
 ↓
FPO / financial / geographic scale
```

---

# 2. PHASE 0 — CURRENT: UNIVERSITY MVP

## Objective

Build a working demonstration in approximately 12 hours for the university-level SIH 2026 selection.

The goal is not completeness.

The goal is to demonstrate:

```text
Real/official mandi data
        ↓
Nearby market comparison
        ↓
Transport-adjusted net return
        ↓
7-day / 30-day trend
        ↓
SELL NOW / WAIT
        ↓
Explanation + confidence
        ↓
Voice/multilingual interface
```

---

# 3. MVP PART A — Market Data

## Build now

Create the mandi-price data pipeline.

### Primary source

```text
data.gov.in
    ↓
Agmarknet-sourced mandi data
```

### Required fields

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

### Implementation

```text
External data
     ↓
API/client
     ↓
Normalize fields
     ↓
Validate
     ↓
Store/cache
     ↓
Market service
```

### MVP success condition

The application can obtain usable price history for at least a small set of demo commodities and mandis.

Do not try to ingest every agricultural commodity in India during the 12-hour build.

---

# 4. MVP PART B — Mandi Discovery

## Build now

Given:

```text
commodity
+
farmer location
```

find:

```text
3–5 nearby mandis
```

### Processing

```text
Commodity filter
     ↓
Candidate markets
     ↓
Distance calculation
     ↓
Nearest relevant markets
```

### MVP constraint

Use a controlled geographic area if necessary.

Example:

```text
One state
or
one district/region
```

The architecture should support national data later, but the demo does not need it.

---

# 5. MVP PART C — Distance

## Build now

Calculate geographic distance using Haversine distance.

```text
Farmer coordinates
        +
Mandi coordinates
        ↓
Distance in km
```

### Do not build now

- Road routing
- traffic-aware route optimization
- live vehicle routing
- route APIs

Those are later improvements.

---

# 6. MVP PART D — Net-Return Engine

## Build now

This is the main differentiator.

Farmer enters:

```text
crop
quantity
location
```

System calculates:

```text
quantity_quintals = quantity_kg / 100

gross_revenue =
modal_price × quantity_quintals

transport_cost =
distance_km × freight_rate × quantity_quintals

net_return =
gross_revenue - transport_cost
```

### Output

Rank nearby mandis by:

```text
NET RETURN DESC
```

### Example

```text
Mandi A → ₹11,900
Mandi B → ₹12,100
Mandi C → ₹12,600  ← Recommended
Mandi D → ₹12,450
```

The application should demonstrate:

```text
highest price
≠
highest net return
```

This is the central product message.

---

# 7. MVP PART E — Transport Assumption

## Build now

Keep freight simple.

Use:

```text
distance × configurable freight rate × quantity
```

The freight rate must be visible/documented as:

```text
Assumption
```

unless you have a verified real-world source for it.

### Do not build now

- dynamic transporter marketplace
- live freight quotation
- truck matching
- route optimization

These belong later.

---

# 8. MVP PART F — Trend Engine

## Build now

Calculate:

```text
7-day trend
30-day trend
```

Use a transparent moving-average / percentage-change approach.

No ML.

Example:

```text
7-day trend  = +6.2%
30-day trend = +11.4%
```

### Recommended first rule

Use configurable thresholds such as:

```text
trend > +threshold
    → upward signal

trend < -threshold
    → downward signal

otherwise
    → neutral signal
```

The threshold is a product heuristic during MVP.

Do not present it as scientifically validated.

---

# 9. MVP PART G — Sell / Wait Signal

## Build now

Combine:

```text
trend
+
net-return ranking
+
perishability
```

to produce:

```text
SELL_NOW
WAIT
NO_STRONG_SIGNAL
```

### Example

```text
Strong upward trend
+
perishable commodity
+
no immediate negative risk
→ WAIT / MONITOR
```

```text
Negative trend
+
perishable commodity
→ SELL_NOW
```

Keep the rules simple enough that the team can explain them on a whiteboard.

---

# 10. MVP PART H — Perishability

## Build now

Static crop classification:

```text
PERISHABLE
SEMI_DURABLE
DURABLE
```

Example:

```text
Tomato → PERISHABLE
Onion → SEMI_DURABLE
Wheat → DURABLE
Rice → DURABLE
```

This only provides decision context.

It is not a scientific spoilage model.

---

# 11. MVP PART I — Confidence

## Build now

Base confidence on data freshness and completeness.

Example:

```text
HIGH
Data updated today.

MEDIUM
Data is 1–2 days old.

LOW
Data is older or incomplete.
```

Do not use:

```text
AI confidence = 93%
```

unless a real validated probabilistic model exists.

---

# 12. MVP PART J — Explanation

## Build now

Every result needs an explanation.

Example:

```text
Mandi C is recommended because it gives the highest
estimated net return among 4 nearby markets after
transport costs. The 7-day price trend is +6.2%.
```

The explanation must use actual backend result values.

Never invent:

- price
- distance
- trend
- cost
- expected profit

---

# 13. MVP PART K — Voice / Multilingual

## Build now

Preferred:

```text
Bhashini
```

Flow:

```text
Farmer speaks
     ↓
ASR
     ↓
Text
     ↓
Recommendation API
     ↓
Structured result
     ↓
Translation / TTS
     ↓
Spoken response
```

### Critical requirement

Voice and dashboard must use the same backend recommendation engine.

Do not create a separate voice-specific algorithm.

### Fallback

If Bhashini integration blocks the 12-hour MVP:

```text
Browser voice/text fallback
```

The recommendation engine remains the priority.

---

# 14. MVP PART L — Frontend

## Build only three primary screens

### Screen 1

```text
Farmer Input

Crop
Quantity
Location
Language

[Analyze]
```

### Screen 2

```text
Nearby Mandis

Market
Price
Distance
Transport
Net Return
Trend
```

### Screen 3

```text
Recommended Market

SELL NOW / WAIT

Net Return

Why?

Confidence
Data freshness
```

Do not build a large dashboard.

---

# 15. MVP PART M — Demo Scenarios

Create three controlled scenarios.

## Scenario 1 — Highest price is not highest net return

Demonstrate the core differentiation.

## Scenario 2 — Positive trend

Show:

```text
WAIT
```

## Scenario 3 — Negative trend

Show:

```text
SELL_NOW
```

The demo should be deterministic and reproducible.

---

# 16. MVP PART N — MVP Acceptance Checklist

The MVP is complete when:

```text
[ ] Farmer selects a commodity.
[ ] Farmer enters quantity.
[ ] Farmer enters/selects location.
[ ] System finds 3–5 relevant nearby mandis.
[ ] System retrieves price data.
[ ] System calculates distance.
[ ] System calculates transport cost.
[ ] System calculates net return.
[ ] Markets are ranked.
[ ] 7-day trend is shown.
[ ] 30-day trend is shown.
[ ] SELL/WAIT signal is produced.
[ ] Explanation is displayed.
[ ] Confidence/data freshness is displayed.
[ ] Voice works if integration is ready.
[ ] Application works even if voice is unavailable.
```

---

# 17. PHASE 1 — 0 TO 3 MONTHS AFTER MVP

## Objective

Validate the core recommendation in the real world.

Do not start by adding ten more features.

First establish:

```text
recommendation
     ↓
farmer action
     ↓
actual sale
     ↓
actual net return
     ↓
compare
```

The project's first real dataset should come from this feedback loop.

---

## Phase 1.1 — Pilot

Target:

```text
1 FPO
or
20–50 farmers
```

Start with:

```text
1 district
1–3 important commodities
```

Collect consented operational data.

---

## Phase 1.2 — Recommendation Outcome Tracking

For each recommendation store:

```text
recommended market
recommended action
recommended expected net return
data timestamp
```

Then collect:

```text
actual market
actual price
actual quantity
actual transport cost
actual selling time
actual net realization
```

This allows:

```text
predicted decision
        vs
actual outcome
```

---

## Phase 1.3 — Improve Freight Data

Replace the MVP assumption with:

```text
FPO data
+
local transporters
+
actual invoices/quotes
```

Store the source of every freight-rate value.

---

## Phase 1.4 — SMS / IVR

Build a low-connectivity channel.

Example:

```text
SMS:
TOMATO 500KG BHUBANESWAR
        ↓
Recommendation API
        ↓
SMS response
```

Later:

```text
IVR
 ↓
Speech / keypad
 ↓
Recommendation
 ↓
Voice response
```

The objective is accessibility, not another product surface for its own sake.

---

# 18. PHASE 2 — 3 TO 6 MONTHS

## Objective

Expand the same market-decision loop with additional real-world signals.

---

## Phase 2.1 — Weather

Integrate official weather information.

Use weather narrowly for:

```text
sell timing
transport risk
near-term spoilage risk
```

Do not build a generic weather dashboard.

Architecture:

```text
Market trend
+
Weather risk
+
Net return
        ↓
Improved sell/wait decision
```

---

## Phase 2.2 — Storage Intelligence

Start with registered storage/warehouse metadata where available.

Inputs:

```text
warehouse location
registered capacity
storage type
distance
```

Later add reliable availability information.

### Decision

```text
SELL NOW
vs
STORE
```

Compare:

```text
expected price upside
-
storage cost
-
transport cost
-
spoilage risk
```

Do not claim live warehouse availability until a real source exists.

---

## Phase 2.3 — Multi-Crop Portfolio

Support farmers growing multiple crops.

Example:

```text
Crop        Action       Priority

Tomato      SELL NOW     1
Onion       WAIT         2
Rice        HOLD         3
```

Use the same decision engine.

---

## Phase 2.4 — e-NAM Integration

Only after the recommendation engine has proven useful.

The flow becomes:

```text
Recommendation
      ↓
Recommended market
      ↓
e-NAM transaction/listing path
      ↓
Actual sale
      ↓
Outcome feedback
```

Start with a supported/approved integration path rather than pretending a direct public transaction API exists when access is not available.

---

# 19. PHASE 3 — 6 TO 12 MONTHS

## Objective

Expand from market intelligence to longer-term farm-cycle intelligence.

This phase should begin only after Phase 1 produces real usage and outcome data.

---

# 20. Phase 3.1 — Soil Intelligence

Add:

```text
Soil Health Card
+
soil lab reports
+
historical soil measurements
```

Create:

```text
Farm Soil Profile
```

Track:

```text
pH
N
P
K
organic carbon
other available parameters
```

The system should interpret soil information rather than pretending phone-camera images can accurately replace lab testing.

---

# 21. Phase 3.2 — Crop History

Track:

```text
previous crop
season
yield
selling price
net realization
soil history
```

This allows the product to understand the farm across seasons.

---

# 22. Phase 3.3 — Crop Rotation

Now introduce:

```text
Previous crop
+
soil condition
+
water availability
+
climate
+
market outlook
+
profitability
        ↓
Next-crop recommendation
```

Example:

```text
Previous crop: Rice
Soil condition: low organic carbon
Water: limited
Market outlook: favorable for pulses

→ Recommend evaluating a suitable pulse rotation.
```

The recommendation must be grounded in agronomic rules and validated with agricultural experts/data.

---

# 23. Phase 3.4 — Yield Estimation

Only after enough season-over-season outcome data exists.

Start with:

```text
Farm history
+
crop
+
season
+
location
+
weather
+
soil
```

Then develop and validate a forecasting model.

Output should include uncertainty.

Example:

```text
Estimated yield:
4.2–4.8 tonnes

Confidence / uncertainty:
based on validated model performance
```

Do not manufacture confidence numbers before validation.

---

# 24. Phase 3.5 — FPO Dashboard

Move from individual decision-making to collective selling.

Example:

```text
FPO
 ├── 120 farmers
 ├── 85 acres
 ├── 70 t Tomato
 ├── 42 t Onion
 └── 110 t Rice
```

The system can then optimize:

```text
aggregate quantity
+
buyers
+
markets
+
storage
+
transport
```

This creates a stronger B2B/B2G product direction.

---

# 25. PHASE 4 — 12+ MONTHS

## Objective

Expand the platform after proving the domestic market-decision loop.

---

## Phase 4.1 — Export Intelligence

Integrate legitimate trade/demand data.

Possible inputs:

```text
APEDA
licensed trade data
international demand
commodity prices
```

Output:

```text
export opportunity signals
```

Do not scrape or fabricate trade data.

---

## Phase 4.2 — Agri-Fintech

Potential capabilities:

```text
price risk
yield risk
cash-flow risk
crop-cycle risk
```

Potential integrations:

```text
credit
insurance
working capital
```

This is an expansion, not part of the core MVP.

---

## Phase 4.3 — Geographic Expansion

Progress:

```text
Pilot district
      ↓
Pilot state
      ↓
Regional expansion
      ↓
India
```

Every geographic expansion should be validated for:

- data coverage
- mandi structure
- freight assumptions
- local language
- market behavior
- crop mix

---

# 26. Final Product Evolution

```text
PHASE 0
────────
MARKET INTELLIGENCE
        │
        │
        ▼
WHERE + WHEN TO SELL
        │
        ▼
PHASE 1
────────
REAL FARMER OUTCOMES
        │
        ▼
TRUST + GROUND TRUTH
        │
        ▼
PHASE 2
────────
WEATHER + STORAGE + e-NAM
        │
        ▼
ACTUAL DECISION → ACTUAL TRANSACTION
        │
        ▼
PHASE 3
────────
SOIL + CROP HISTORY
        │
        ▼
CROP ROTATION + YIELD
        │
        ▼
FARM-CYCLE INTELLIGENCE
        │
        ▼
PHASE 4
────────
FPO + EXPORT + FINANCE + SCALE
```

---

# 27. Feature Timeline

| Feature | MVP | Phase 1 | Phase 2 | Phase 3 | Phase 4 |
|---|---:|---:|---:|---:|---:|
| Mandi prices | ✅ | ✅ | ✅ | ✅ | ✅ |
| 7/30-day trend | ✅ | ✅ | ✅ | ✅ | ✅ |
| Mandi ranking | ✅ | ✅ | ✅ | ✅ | ✅ |
| Net return | ✅ | ✅ | ✅ | ✅ | ✅ |
| Freight assumption | ✅ | Improve | Real/partner | ✅ | ✅ |
| Sell/Wait | ✅ | Validate | Improve | Improve | ✅ |
| Voice | ✅ | ✅ | ✅ | ✅ | ✅ |
| Confidence | ✅ | ✅ | ✅ | ✅ | ✅ |
| SMS | ❌ | ✅ | ✅ | ✅ | ✅ |
| IVR | ❌ | Optional | ✅ | ✅ | ✅ |
| Weather | ❌ | ❌ | ✅ | ✅ | ✅ |
| Storage optimization | ❌ | ❌ | ✅ | ✅ | ✅ |
| e-NAM | ❌ | ❌ | ✅ | ✅ | ✅ |
| Multi-crop | ❌ | ❌ | ✅ | ✅ | ✅ |
| Soil intelligence | ❌ | ❌ | ❌ | ✅ | ✅ |
| Crop history | ❌ | ❌ | ❌ | ✅ | ✅ |
| Crop rotation | ❌ | ❌ | ❌ | ✅ | ✅ |
| Yield estimation | ❌ | ❌ | ❌ | ✅ | ✅ |
| FPO dashboard | ❌ | ❌ | ❌ | ✅ | ✅ |
| Export intelligence | ❌ | ❌ | ❌ | ❌ | ✅ |
| Agri-fintech | ❌ | ❌ | ❌ | ❌ | ✅ |

---

# 28. What NOT to Do in Each Phase

## During MVP

Do not add:

```text
soil
crop rotation
yield ML
disease detection
FPO
fintech
export
complex agents
```

## During Phase 1

Do not add features before proving that farmers actually use the recommendation.

## During Phase 2

Do not turn weather/storage into unrelated dashboards.

They exist only to improve:

```text
SELL / WAIT / WHERE
```

## During Phase 3

Do not claim agronomic or ML accuracy without validation.

## During Phase 4

Do not scale nationally before validating each new region.

---

# 29. Product North Star

The product should always optimize the same core outcome:

```text
                Farmer / FPO
                     ↓
              Current Situation
                     ↓
            Available Decisions
                     ↓
          Expected Net Outcomes
                     ↓
              Recommended Action
                     ↓
                Actual Action
                     ↓
                Actual Result
                     ↓
                 Feedback
                     ↓
              Better Decisions
```

The platform should evolve from:

> **"Where should I sell?"**

to:

> **"What is the best economic decision for my farm right now?"**

without losing the original core.

---

# 30. Current Priority

## RIGHT NOW

Only build:

```text
1. Mandi data
2. Mandi discovery
3. Distance
4. Transport cost
5. Net return
6. 7-day trend
7. 30-day trend
8. Sell/Wait
9. Explanation
10. Confidence
11. Voice if time permits
```

The immediate milestone is:

```text
12 hours
    ↓
Working MVP
    ↓
15-minute university demo
```

The next milestone is not "20 more features."

It is:

```text
MVP
    ↓
real farmers
    ↓
actual outcomes
```

That evidence determines which later features deserve to be built.
