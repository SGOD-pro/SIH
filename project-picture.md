# project-picture.md

# Farm Market Intelligence Platform — Full Project Working Picture

## 1. Product Picture

The product is a **farm-market decision intelligence system**.

Its current job is:

```text
Farmer
  ↓
Crop + Quantity + Location
  ↓
Nearby Mandi Discovery
  ↓
Current Price
  ↓
Transport Cost
  ↓
Net Return
  ↓
7-Day / 30-Day Trend
  ↓
SELL NOW / WAIT
  ↓
Explanation + Confidence
  ↓
Voice in Farmer's Language
```

---

# 2. User-to-Decision Picture

```text
                         👨‍🌾 FARMER
                              │
                 ┌────────────┼────────────┐
                 │            │            │
                Crop       Quantity     Location
                 │            │            │
                 └────────────┼────────────┘
                              ▼
                    ┌──────────────────┐
                    │  MARKET SEARCH   │
                    │                  │
                    │ Find 3–5 nearby  │
                    │ relevant mandis  │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  PRICE ENGINE    │
                    │                  │
                    │ Modal price      │
                    │ 7-day trend      │
                    │ 30-day trend     │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │ NET RETURN ENGINE│
                    │                  │
                    │ Revenue          │
                    │ - Transport      │
                    │ - Storage*       │
                    └────────┬─────────┘
                             ▼
                   ┌────────────────────┐
                   │ DECISION ENGINE    │
                   │                    │
                   │ SELL NOW           │
                   │ WAIT               │
                   │ NO STRONG SIGNAL   │
                   └─────────┬──────────┘
                             ▼
                ┌──────────────────────────┐
                │ EXPLANATION + CONFIDENCE │
                └────────────┬─────────────┘
                             ▼
                    🎙 VOICE RESPONSE
```

`*` Simple perishability/storage context in the MVP.

---

# 3. Technical Project Picture

```text
┌─────────────────────────────────────────────────────────────────────┐
│                            FARMER                                  │
│                                                                     │
│  Web Browser                                                      │
│  Voice / Text                                                     │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                │ HTTPS
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         VERCEL                                     │
│                                                                     │
│                       React + TypeScript                            │
│                                                                     │
│  Input → Results → Recommendation → Voice                          │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                │ REST / JSON
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     API GATEWAY                                    │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       AWS LAMBDA                                  │
│                       FASTAPI                                      │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │ API Layer                                                     │ │
│  │                                                               │ │
│  │ /health /markets /commodities /recommendations /voice         │ │
│  └──────────────────────────────┬────────────────────────────────┘ │
│                                 │                                  │
│  ┌──────────────────────────────▼────────────────────────────────┐ │
│  │ Application Layer                                             │ │
│  │                                                               │ │
│  │ Recommendation Service                                       │ │
│  └──────────────────────────────┬────────────────────────────────┘ │
│                                 │                                  │
│        ┌────────────────────────┼─────────────────────────┐       │
│        │                        │                         │       │
│        ▼                        ▼                         ▼       │
│  Market Data              Mandi Discovery           Voice         │
│  Service                  Service                   Service       │
│        │                        │                         │       │
│        ▼                        ▼                         ▼       │
│  ┌────────────┐          ┌────────────┐          ┌────────────┐  │
│  │ Geography  │          │ Transport  │          │ Bhashini   │  │
│  └─────┬──────┘          └─────┬──────┘          └────────────┘  │
│        │                        │                                 │
│        └────────────┬───────────┘                                 │
│                     ▼                                             │
│              ┌──────────────┐                                     │
│              │ Net Return   │                                     │
│              └──────┬───────┘                                     │
│                     ▼                                             │
│              ┌──────────────┐                                     │
│              │ Trend Engine │                                     │
│              └──────┬───────┘                                     │
│                     ▼                                             │
│              ┌──────────────┐                                     │
│              │ Recommendation│                                    │
│              └──────┬───────┘                                     │
│                     ▼                                             │
│          ┌──────────────────────────┐                              │
│          │ Confidence + Explanation │                              │
│          └────────────┬─────────────┘                              │
└───────────────────────┼─────────────────────────────────────────────┘
                        │
              ┌─────────┴───────────────┐
              │                         │
              ▼                         ▼
┌──────────────────────────┐  ┌────────────────────────────────────┐
│ DATABASE / CACHE         │  │ EXTERNAL DATA PROVIDERS             │
│                          │  │                                    │
│ Markets                  │  │ data.gov.in / Agmarknet            │
│ Market prices            │  │ Bhashini                           │
│ Recommendation records   │  │ IMD — future                       │
└──────────────────────────┘  │ WDRA — future                      │
                              │ e-NAM — future                     │
                              └────────────────────────────────────┘
```

---

# 4. Core Decision Calculation

```text
                 MANDI PRICE
                     │
                     ▼
              Gross Revenue
                     │
                     ▼
            ┌────────────────┐
            │ Transport Cost│
            └───────┬────────┘
                    │
                    ▼
             Net Return
                    │
                    ▼
        ┌────────────────────────┐
        │ Compare Nearby Mandis  │
        └────────────┬───────────┘
                     ▼
             Best Net Return
```

Formula:

```text
quantity_quintals = quantity_kg / 100

gross_revenue =
modal_price × quantity_quintals

transport_cost =
distance_km × freight_rate × quantity_quintals

net_return =
gross_revenue - transport_cost
```

---

# 5. Market Decision Picture

The product should make this distinction visually obvious:

```text
                    RAW MARKET PRICE
                          │
             ┌────────────┴────────────┐
             │                         │
        Mandi A                    Mandi B
        ₹2,500/q                   ₹2,700/q
        20 km                      70 km
             │                         │
             ▼                         ▼
       Transport                   Transport
         ₹200                        ₹700
             │                         │
             ▼                         ▼
       Net Return                  Net Return
        ₹12,300                     ₹12,000

                    ↓

        HIGHEST PRICE ≠ HIGHEST RETURN

                    ↓

               Mandi A Wins
```

This is the primary product insight.

---

# 6. Trend Picture

```text
                    PRICE HISTORY
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
         7-day window           30-day window
             │                       │
             ▼                       ▼
       +6.2% / -4.1%          +11.4% / -5.2%
             │                       │
             └───────────┬───────────┘
                         ▼
                  TREND SIGNAL
                         │
             ┌───────────┼───────────┐
             ▼           ▼           ▼
          RISING       NEUTRAL     FALLING
             │           │           │
             ▼           ▼           ▼
           WAIT       NO STRONG    SELL NOW
                        SIGNAL
```

---

# 7. Trust Picture

Every recommendation should expose the basis.

```text
┌─────────────────────────────────────────────┐
│              RECOMMENDATION                 │
│                                             │
│  🟢 WAIT                                    │
│                                             │
│  Mandi C                                    │
│  Estimated Net Return: ₹12,600              │
│                                             │
│  Why?                                       │
│  ✓ Highest net return among 4 markets       │
│  ✓ 7-day price trend: +6.2%                 │
│  ✓ Transport cost included                  │
│  ✓ Data updated today                       │
│                                             │
│  Confidence: HIGH                           │
└─────────────────────────────────────────────┘
```

---

# 8. Voice Picture

```text
Farmer
  │
  │ "ଆଜି ଟମାଟୋ କେଉଁଠି ବିକ୍ରି କରିବି?"
  ▼
Bhashini ASR
  │
  ▼
Text / Structured Request
  │
  ▼
Recommendation API
  │
  ▼
Same deterministic decision engine
  │
  ▼
Structured result
  │
  ▼
Bhashini Translation / TTS
  │
  ▼
Farmer hears:
"ମଣ୍ଡି C ରେ ବିକ୍ରି କଲେ ଆନୁମାନିକ
ସର୍ବାଧିକ ନେଟ୍ ରିଟର୍ନ ମିଳିପାରେ..."
```

The voice path must never bypass the core recommendation service.

---

# 9. MVP → Product Evolution Picture

```text
CURRENT MVP
───────────

Mandi Price
     +
Distance
     +
Transport
     +
Trend
     ↓
Net Return
     ↓
SELL / WAIT
     │
     ▼
PHASE 1
────────
Real farmer validation
Actual selling outcomes
Actual transport
SMS / IVR
     │
     ▼
PHASE 2
────────
Weather
Storage
Multi-crop
e-NAM integration
     │
     ▼
PHASE 3
────────
Soil Health Card
Crop history
Crop rotation
Yield modelling
FPO
     │
     ▼
PHASE 4
────────
Export intelligence
Finance / insurance
Geographic expansion
```

---

# 10. Final Full-Cycle Vision

```text
                    ┌─────────────┐
                    │ FARMER / FPO│
                    └──────┬──────┘
                           ▼
                    CURRENT FARM
                           │
                           ▼
                  MARKET INTELLIGENCE
                           │
                           ▼
                 NET RETURN DECISION
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
            SELL         WAIT         STORE
              │            │            │
              └────────────┼────────────┘
                           ▼
                       ACTUAL SALE
                           │
                           ▼
                     ACTUAL RESULT
                           │
                           ▼
                       FEEDBACK
                           │
                           ▼
                     BETTER SIGNALS
                           │
                           ▼
                  NEXT FARM CYCLE
                           │
                           ▼
                SOIL + CROP HISTORY
                           │
                           ▼
                    CROP ROTATION
                           │
                           ▼
                      NEXT CROP
```

The long-term platform therefore evolves from a **market-selling decision engine** into a **farm-cycle economic intelligence platform**.

---

# 11. Design Direction

The UI should use the supplied Airbnb analysis as a reference for design discipline, not as branding.

Reference principles:

```text
white canvas
near-black ink
one primary accent
modest typography
rounded controls
soft cards
limited shadow
generous spacing
```

Our adaptation:

```text
white canvas
near-black ink
warm saffron/orange accent
Inter typography
8–14px rounded surfaces
pill voice/action controls
minimal shadows
farmer-first information hierarchy
```

Primary orange:

```text
#F97316
```

Active orange:

```text
#EA580C
```

Primary soft:

```text
#FFF7ED
```

The supplied reference explicitly uses restrained typography, generous whitespace, rounded search surfaces, and a single dominant brand accent. fileciteturn1file0L337-L345

---

# 12. One-Screen Product Mental Model

If the whole project has to fit into one mental picture:

```text
┌─────────────────────────────────────────────────────────┐
│                 FARM MARKET INTELLIGENCE                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  👨‍🌾 Farmer                                               │
│                                                         │
│  Tomato · 500 kg · Bhubaneswar                         │
│                                                         │
│                    ↓                                    │
│          Nearby mandi price data                       │
│                    ↓                                    │
│          Transport-adjusted calculation                │
│                    ↓                                    │
│             NET RETURN RANKING                         │
│                    ↓                                    │
│             7/30-day trend                             │
│                    ↓                                    │
│             🟢 WAIT / 🔴 SELL NOW                      │
│                    ↓                                    │
│          "Here is why."                                 │
│                    ↓                                    │
│            🎙 Farmer's language                         │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

That is the current product.

Everything else is an extension of this core decision loop.
