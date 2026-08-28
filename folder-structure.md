# folder-structure.md

# Farm Market Intelligence Platform — Repository Structure

## 1. Repository Goal

The repository should separate:

```text
frontend
backend
documentation
data
deployment/configuration
tests
```

The structure must remain simple enough for a hackathon while being ready for later growth.

---

# 2. Recommended Root Structure

```text
farm-market-intelligence/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── ...
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── ...
│
├── data/
│   ├── demo/
│   ├── normalized/
│   └── README.md
│
├── docs/
│   ├── project.md
│   ├── project-requirement.md
│   ├── architecture.md
│   ├── boundary.md
│   ├── rules.md
│   ├── folder-structure.md
│   ├── project-picture.md
│   ├── decision.md
│   ├── phases.md
│   ├── api.md
│   ├── design.md
│   └── memory.md
│
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

---

# 3. Backend Structure

```text
backend/
│
├── app/
│   │
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── cors.py
│   │   ├── logging.py
│   │   └── errors.py
│   │
│   ├── api/
│   │   ├── router.py
│   │   │
│   │   └── v1/
│   │       ├── health.py
│   │       ├── commodities.py
│   │       ├── markets.py
│   │       ├── recommendations.py
│   │       └── voice.py
│   │
│   ├── schemas/
│   │   ├── common.py
│   │   ├── commodity.py
│   │   ├── market.py
│   │   ├── recommendation.py
│   │   └── voice.py
│   │
│   ├── application/
│   │   ├── recommendation_service.py
│   │   ├── market_service.py
│   │   └── voice_service.py
│   │
│   ├── domain/
│   │   ├── geography/
│   │   │   └── distance.py
│   │   │
│   │   ├── transport/
│   │   │   └── calculator.py
│   │   │
│   │   ├── net_return/
│   │   │   └── calculator.py
│   │   │
│   │   ├── trend/
│   │   │   └── calculator.py
│   │   │
│   │   ├── recommendation/
│   │   │   ├── rules.py
│   │   │   └── engine.py
│   │   │
│   │   ├── perishability/
│   │   │   └── rules.py
│   │   │
│   │   ├── confidence/
│   │   │   └── calculator.py
│   │   │
│   │   └── explanation/
│   │       └── generator.py
│   │
│   ├── ports/
│   │   ├── market_data.py
│   │   └── language.py
│   │
│   ├── infrastructure/
│   │   ├── market_data/
│   │   │   ├── data_gov_client.py
│   │   │   └── mock_client.py
│   │   │
│   │   ├── language/
│   │   │   ├── bhashini_client.py
│   │   │   └── mock_client.py
│   │   │
│   │   ├── database/
│   │   │   ├── session.py
│   │   │   ├── models.py
│   │   │   └── repositories/
│   │   │       ├── market_repository.py
│   │   │       └── price_repository.py
│   │   │
│   │   └── cache/
│   │       └── ...
│   │
│   └── models/
│       ├── market.py
│       ├── price.py
│       └── recommendation.py
│
├── tests/
│   ├── unit/
│   │   ├── test_distance.py
│   │   ├── test_transport.py
│   │   ├── test_net_return.py
│   │   ├── test_trend.py
│   │   ├── test_recommendation.py
│   │   └── test_confidence.py
│   │
│   └── integration/
│       ├── test_health.py
│       ├── test_markets.py
│       └── test_recommendations.py
│
├── requirements.txt
├── pyproject.toml
└── lambda_handler.py
```

---

# 4. Backend Dependency Direction

```text
api/
  ↓
application/
  ↓
domain/
  ↓
ports/
  ↑
infrastructure/
```

The infrastructure layer implements the ports.

The domain does not import:

```text
FastAPI
HTTPX clients
database-specific code
React concepts
```

---

# 5. Frontend Structure

```text
frontend/
│
├── src/
│   │
│   ├── main.tsx
│   ├── App.tsx
│   │
│   ├── pages/
│   │   ├── HomePage.tsx
│   │   ├── ResultsPage.tsx
│   │   └── RecommendationPage.tsx
│   │
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Badge.tsx
│   │   │   └── Loading.tsx
│   │   │
│   │   ├── farmer/
│   │   │   ├── FarmerForm.tsx
│   │   │   ├── CropSelector.tsx
│   │   │   ├── QuantityInput.tsx
│   │   │   └── LocationSelector.tsx
│   │   │
│   │   ├── markets/
│   │   │   ├── MarketCard.tsx
│   │   │   ├── MarketTable.tsx
│   │   │   ├── TrendIndicator.tsx
│   │   │   └── MarketMap.tsx
│   │   │
│   │   ├── recommendation/
│   │   │   ├── RecommendationCard.tsx
│   │   │   ├── ExplanationCard.tsx
│   │   │   └── ConfidenceBadge.tsx
│   │   │
│   │   └── voice/
│   │       ├── VoiceButton.tsx
│   │       └── VoiceStatus.tsx
│   │
│   ├── services/
│   │   ├── api.ts
│   │   ├── recommendations.ts
│   │   ├── markets.ts
│   │   └── voice.ts
│   │
│   ├── hooks/
│   │   ├── useRecommendation.ts
│   │   └── useVoice.ts
│   │
│   ├── types/
│   │   ├── api.ts
│   │   ├── market.ts
│   │   └── recommendation.ts
│   │
│   ├── config/
│   │   └── env.ts
│   │
│   ├── styles/
│   │   ├── globals.css
│   │   └── tokens.css
│   │
│   └── assets/
│
├── public/
├── package.json
├── tsconfig.json
├── vite.config.ts
└── eslint.config.js
```

---

# 6. Frontend Responsibility

Frontend structure should follow:

```text
pages
 ↓
components
 ↓
hooks
 ↓
services
 ↓
API
```

Do not place business calculations in components.

---

# 7. Data Directory

```text
data/
│
├── demo/
│   ├── mandi_coordinates.csv
│   ├── commodity_rules.json
│   └── demo_scenarios.json
│
├── normalized/
│   ├── market_prices.csv
│   └── markets.csv
│
└── README.md
```

## Rule

Demo data must not be confused with source-of-truth production data.

---

# 8. Documentation Directory

All project Markdown documents belong in:

```text
docs/
```

Recommended:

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

---

# 9. Configuration Files

Root:

```text
.env.example
.gitignore
README.md
```

Backend:

```text
backend/.env
```

Frontend:

```text
frontend/.env
```

Actual `.env` files must be ignored by Git.

---

# 10. Environment Separation

Use:

```text
development
testing
production
```

without changing source code.

Configuration should control:

```text
API URLs
database
CORS
external providers
freight rate
trend thresholds
```

---

# 11. Lambda Files

A small Lambda-specific layer may contain:

```text
backend/lambda_handler.py
```

or the Lambda adapter may be initialized through the application entrypoint.

The application should still expose:

```python
app = FastAPI(...)
```

for local Uvicorn execution.

---

# 12. Test Organization

Unit tests test pure logic:

```text
distance
transport
net return
trend
recommendation
confidence
```

Integration tests test:

```text
FastAPI routes
database/repository interactions
provider adapters
```

Do not require live government APIs for normal unit tests.

---

# 13. Mock Organization

Mock providers belong here:

```text
backend/app/infrastructure/*/mock_*.py
```

Example:

```text
mock_market_data_client.py
mock_language_client.py
```

Controlled demo datasets belong under:

```text
data/demo/
```

---

# 14. Naming Rules

Python:

```text
snake_case
```

React components:

```text
PascalCase
```

Functions:

```text
verb_noun
```

Examples:

```text
calculate_net_return
find_nearby_markets
calculate_trend
generate_explanation
```

Constants:

```text
UPPER_SNAKE_CASE
```

Types/interfaces:

```text
PascalCase
```

---

# 15. File Size Rule

Do not allow one file to become the entire application.

When a module starts combining:

```text
HTTP
business logic
database
external provider
```

split it.

---

# 16. Current MVP Minimum Files

For the 12-hour build, the actual minimum can be smaller:

```text
backend/
├── app/
│   ├── main.py
│   ├── api/
│   ├── core/
│   ├── services/
│   ├── domain/
│   └── infrastructure/
└── tests/

frontend/
├── src/
│   ├── pages/
│   ├── components/
│   ├── services/
│   └── types/
└── package.json
```

The full structure can be introduced incrementally.

Do not create 100 empty files before writing working code.

---

# 17. Folder Structure North Star

The repository should make it visually obvious:

```text
Where is the API?
Where is the business logic?
Where is the external integration?
Where is the data?
Where are the tests?
Where is the documentation?
```

If those answers require searching the whole repository, the structure is too coupled.
