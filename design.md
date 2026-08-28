# design.md

# Farm Market Intelligence Platform — Visual Design System

## 1. Design Direction

The interface should borrow the **design principles** of the supplied Airbnb analysis while becoming clearly agricultural and India-specific.

The reference emphasizes:

- A warm, generous consumer marketplace.
- White canvas.
- Near-black ink.
- One strong brand accent.
- Modest display typography.
- Generous whitespace.
- Rounded controls.
- Pill-shaped primary interaction.
- Soft cards.
- Very limited elevation.
- Clear visual hierarchy.

These principles are preserved, but the brand accent changes from Airbnb Rausch to a **warm saffron/orange system**.

The reference uses Airbnb Cereal VF with Circular/system fallbacks and a scale centered around modest 22–28px display sizes. fileciteturn1file0L31-L43

Use the same overall restraint rather than copying Airbnb's branding or identity.

---

# 2. Brand Personality

The product should feel:

```text
Trustworthy
Simple
Warm
Farmer-friendly
Modern
Data-driven
Indian
```

Avoid:

```text
generic enterprise SaaS
dark AI dashboard
neon gradients
excessive glassmorphism
overloaded analytics screens
```

The farmer should immediately understand:

```text
What is the best market?
How much will I get?
Should I sell now or wait?
Why?
```

---

# 3. Brand Colors

The reference uses a single primary brand color over white and near-black ink. fileciteturn1file0L6-L29

Our adaptation:

```yaml
colors:
  primary: "#F97316"
  primary-active: "#EA580C"
  primary-soft: "#FFEDD5"
  primary-pale: "#FFF7ED"

  accent-saffron: "#F59E0B"
  accent-deep: "#D97706"

  ink: "#222222"
  body: "#3F3F3F"
  muted: "#6A6A6A"
  muted-soft: "#929292"

  hairline: "#DDDDDD"
  hairline-soft: "#EBEBEB"
  border-strong: "#C1C1C1"

  canvas: "#FFFFFF"
  surface-soft: "#F7F7F7"
  surface-card: "#FFFFFF"
  surface-strong: "#F2F2F2"

  success: "#16803C"
  success-soft: "#EAF7EE"

  warning: "#B45309"
  warning-soft: "#FFF7E6"

  error: "#C13515"
  error-soft: "#FFF1ED"

  info: "#2563EB"
  info-soft: "#EFF6FF"

  on-primary: "#FFFFFF"
  on-dark: "#FFFFFF"
```

### Usage

Primary orange/saffron should be used sparingly for:

```text
main CTA
recommended badge
active controls
voice action
brand mark
key positive emphasis
```

Do not color every card orange.

---

# 4. Color Philosophy

The reference system deliberately relies on a white canvas, near-black ink and one primary brand voltage. fileciteturn1file0L331-L344

Follow the same principle:

```text
~85–90% neutral surfaces
small primary orange moments
semantic colors only where meaning requires them
```

Orange should identify **action and attention**, not represent every data state.

For trend:

```text
positive → semantic success
negative → semantic error
neutral → muted
```

Do not use orange itself as the universal "good" color.

---

# 5. Typography

The reference uses Airbnb Cereal VF with Circular and system fallbacks. fileciteturn1file0L31-L43

Because Airbnb Cereal is proprietary, do not bundle or distribute it unless separately licensed.

Recommended implementation:

```css
font-family:
  Inter,
  ui-sans-serif,
  system-ui,
  -apple-system,
  BlinkMacSystemFont,
  "Segoe UI",
  Roboto,
  "Helvetica Neue",
  Arial,
  sans-serif;
```

Inter is explicitly identified by the reference as the closest open-source substitute when Cereal/Circular are unavailable. fileciteturn1file0L417-L420

---

# 6. Typography Tokens

Preserve the reference's restrained hierarchy.

```yaml
typography:
  display-xl:
    font-size: 28px
    font-weight: 700
    line-height: 1.43
    letter-spacing: 0

  display-lg:
    font-size: 22px
    font-weight: 500
    line-height: 1.18
    letter-spacing: -0.44px

  display-md:
    font-size: 21px
    font-weight: 700
    line-height: 1.43

  display-sm:
    font-size: 20px
    font-weight: 600
    line-height: 1.20

  title-md:
    font-size: 16px
    font-weight: 600
    line-height: 1.25

  title-sm:
    font-size: 16px
    font-weight: 500
    line-height: 1.25

  body-md:
    font-size: 16px
    font-weight: 400
    line-height: 1.5

  body-sm:
    font-size: 14px
    font-weight: 400
    line-height: 1.43

  caption:
    font-size: 14px
    font-weight: 500
    line-height: 1.29

  caption-sm:
    font-size: 13px
    font-weight: 400
    line-height: 1.23

  badge:
    font-size: 11px
    font-weight: 600
    line-height: 1.18

  micro-label:
    font-size: 12px
    font-weight: 700
    line-height: 1.33

  button-md:
    font-size: 16px
    font-weight: 500
    line-height: 1.25

  button-sm:
    font-size: 14px
    font-weight: 500
    line-height: 1.29
```

The reference typography table establishes this same modest hierarchy. fileciteturn1file0L389-L410

---

# 7. Typography Rules

Do:

```text
strong numbers
modest headings
comfortable body copy
clear metric labels
```

Do not:

```text
96px dashboard headings
heavy 800/900 text everywhere
all-caps paragraphs
tiny data tables
```

The largest numeric emphasis should be the farmer's key decision metric:

```text
₹12,600
Estimated Net Return
```

This replaces the reference's travel-rating emphasis with a trust/profit signal.

---

# 8. Spacing

Follow the reference 4px base / 8px practical spacing rhythm.

```yaml
spacing:
  xxs: 2px
  xs: 4px
  sm: 8px
  md: 12px
  base: 16px
  lg: 24px
  xl: 32px
  xxl: 48px
  section: 64px
```

The reference defines the same progression from 2px through 64px. fileciteturn1file0L151-L159

---

# 9. Corner Radius

Use soft shapes, adapting the reference system:

```yaml
radius:
  none: 0px
  xs: 4px
  sm: 8px
  md: 14px
  lg: 20px
  xl: 32px
  full: 9999px
```

The reference uses 8px buttons, approximately 14px cards, and fully rounded search/input controls. fileciteturn1file0L142-L149

---

# 10. Elevation

Keep elevation extremely restrained.

Preferred:

```text
flat
```

for most surfaces.

One primary shadow:

```css
box-shadow:
  rgba(0, 0, 0, 0.02) 0 0 0 1px,
  rgba(0, 0, 0, 0.04) 0 2px 6px,
  rgba(0, 0, 0, 0.10) 0 4px 8px;
```

The reference intentionally uses essentially one shadow tier. fileciteturn1file0L438-L446

Do not add:

```text
shadow-sm
shadow-md
shadow-lg
shadow-xl
```

for every component.

---

# 11. Main Navigation

Desktop:

```text
┌─────────────────────────────────────────────────────────────┐
│ Brand     Market Intelligence   My Farm   About     Language │
└─────────────────────────────────────────────────────────────┘
```

Recommended height:

```text
72–80px
```

White background.

1px bottom hairline.

The reference uses an 80px white top navigation with a bottom hairline. fileciteturn1file0L210-L214

---

# 12. Brand Mark

Create a simple custom farm/market mark.

Visual direction:

```text
leaf + market/price line
```

Use:

```text
primary orange
```

Avoid copying the Airbnb wordmark, icon, or visual identity.

---

# 13. Hero / Entry Surface

The homepage should prioritize the farmer's task.

Example:

```text
Where should you sell today?

Compare nearby mandis by your
expected net return — not just price.

┌───────────────────────────────────────────────┐
│ Crop      Quantity       Location      🎙    │
│ Tomato    500 kg         Bhubaneswar         │
└───────────────────────────────┬───────────────┘
                                │
                        [ Find Best Market ]
```

The primary CTA is orange.

The interface should feel closer to a consumer search experience than an enterprise dashboard.

---

# 14. Search/Input Surface

Use a large softly rounded input container.

Reference search surfaces use fully rounded 64px pill-shaped controls. fileciteturn1file0L224-L235

Adaptation:

```text
border: 1px solid hairline
background: white
radius: full
height: 60–64px
```

On focus:

```text
2px ink/orange border
```

No glowing neon ring.

---

# 15. Primary Button

```yaml
primary_button:
  background: "#F97316"
  text: "#FFFFFF"
  height: 48px
  padding: 14px 24px
  radius: 8px
  font-size: 16px
  font-weight: 500
```

Active:

```text
#EA580C
```

Disabled:

```text
#FED7AA
```

The reference uses a 48px primary CTA and modest 16px weight-500 button type. fileciteturn1file0L162-L177

---

# 16. Voice Button

Because voice is a core differentiator, give it a more prominent circular action.

```text
48–56px circle
orange background
white microphone icon
```

Use it as:

```text
🎙 Ask in your language
```

The voice control is the agricultural equivalent of the reference's search orb.

---

# 17. Market Comparison Cards

Each mandi should be a soft rounded card.

```text
┌──────────────────────────────────────────┐
│ ⭐ BEST NET RETURN                        │
│                                          │
│ Mandi C                                  │
│ 30.2 km away                             │
│                                          │
│ ₹2,580 / quintal                         │
│                                          │
│ Net return                                │
│ ₹12,600                                  │
│                                          │
│ +6.2% 7-day trend                        │
│ Transport ₹300                           │
└──────────────────────────────────────────┘
```

The recommended card can use:

```text
primary-soft background
orange outline/accent
```

Do not fill the whole card with saturated orange.

---

# 18. Net Return Emphasis

The key number should dominate the market card.

```text
₹12,600
```

Then:

```text
Estimated net return
```

The number should be roughly:

```text 24–32px
font-weight: 700
```

This is the core trust metric.

---

# 19. Ranking

Use clear rank labels:

```text
01
02
03
04
```

Avoid excessive badges.

Only the top recommendation needs:

```text
BEST NET RETURN
```

---

# 20. Trend Visualization

Use simple line charts.

Do not build dense financial trading charts.

Display:

```text
7 days
30 days
```

with:

- small line.
- current price marker.
- percentage change.
- human-readable status.

Example:

```text
↑ 6.2%
Prices rising
```

---

# 21. SELL / WAIT Status

Make the action impossible to miss.

```text
┌──────────────────────────┐
│ 🟢 WAIT                  │
│                          │
│ Prices are trending up   │
│ over the recent window.  │
└──────────────────────────┘
```

or:

```text
┌──────────────────────────┐
│ 🔴 SELL NOW              │
│                          │
│ Recent prices are         │
│ trending downward.       │
└──────────────────────────┘
```

Use icons + text, not color alone.

---

# 22. Explanation Card

Use a white card with subtle border.

```text
Why this recommendation?

✓ Highest estimated net return
✓ 30 km from your location
✓ Transport cost included
✓ 7-day trend is +6.2%
✓ Data updated today
```

This is the trust surface.

---

# 23. Confidence Indicator

Use a small pill:

```text
HIGH CONFIDENCE
```

with:

```text
green soft background
green text
full radius
```

Then show the explanation beneath:

```text
Market data updated today.
```

Avoid a fake percentage.

---

# 24. Data Source Badge

Use a subtle badge:

```text
DATA.GOV.IN • AGMARKNET
```

Style:

```text
surface-soft
muted text
pill
```

This makes source transparency visible without overwhelming the UI.

---

# 25. Map

Map is secondary, not the hero.

Use it to support:

```text
farmer location
nearby mandis
distance
```

Orange marker for the recommended mandi.

Neutral markers for alternatives.

Avoid a giant map consuming the primary viewport.

---

# 26. Empty State

Example:

```text
No nearby mandi data found.

Try a broader location or another commodity.
```

Include:

```text
[ Try Another Search ]
```

Do not display an empty table.

---

# 27. Error State

Example:

```text
We couldn't refresh market prices right now.

Your saved/last-known data may still be available.
```

Use the semantic error token.

Never show raw API errors.

---

# 28. Loading State

Use skeleton placeholders rather than spinners everywhere.

Example:

```text
┌──────────────────────┐
│ ███████████          │
│ ██████               │
│ ███████████████      │
└──────────────────────┘
```

Keep animation subtle.

---

# 29. Tables

Tables are secondary to cards on mobile.

Desktop:

```text
Market | Distance | Price | Transport | Net Return | Trend
```

Mobile:

```text
card
```

Never make a 7-column table the primary farmer experience.

---

# 30. Responsive Breakpoints

Use the reference's conceptual breakpoint behavior:

```text
Mobile    < 744px
Tablet    744–1128px
Desktop   1128–1440px
Wide      > 1440px
```

The reference defines the same broad responsive bands. fileciteturn1file0L518-L525

---

# 31. Mobile Strategy

Mobile is especially important.

At <744px:

```text
Logo + menu
        ↓
Single search/input card
        ↓
Recommendation
        ↓
Top mandi
        ↓
Other mandis
        ↓
Explanation
```

Voice button should remain easy to reach.

Primary CTA minimum:

```text
48×48px
```

The reference also uses 48px minimum primary touch targets. fileciteturn1file0L527-L530

---

# 32. Desktop Strategy

Desktop:

```text
┌──────────────────────────────────────────────────┐
│ NAV                                              │
├──────────────────────────────────────────────────┤
│ Hero / Search                                    │
├────────────────────────┬─────────────────────────┤
│ Recommended market     │ Map / context            │
├────────────────────────┴─────────────────────────┤
│ Other nearby markets                             │
├──────────────────────────────────────────────────┤
│ Trend + explanation + confidence                  │
└──────────────────────────────────────────────────┘
```

Keep the layout airy.

---

# 33. Page Density

Follow the reference philosophy:

```text
open hero
+
dense but organized results
```

Major section spacing:

```text
64px
```

Card gaps:

```text
16px
```

The reference uses 64px major sections and 16px card gaps. fileciteturn1file0L422-L427

---

# 34. Iconography

Use simple outlined icons.

Recommended:

```text
Lucide
```

or another consistent open-source icon set.

Avoid mixing:

```text
filled icons
3D illustrations
emoji everywhere
multiple icon families
```

Voice may use a recognizable microphone icon.

Market:

```text
storefront / market icon
```

Transport:

```text
truck
```

Trend:

```text
arrow / line chart
```

---

# 35. Cards

Default card:

```text
background: white
border: 1px solid #EBEBEB
radius: 14px
padding: 16–24px
shadow: none
```

Recommended card:

```text
border: 1px solid #F97316
background: #FFF7ED
```

Use subtle emphasis, not giant gradients.

---

# 36. Inputs

Reference inputs use white surfaces, hairline outlines, 8px rounding and 56px height. fileciteturn1file0L307-L313

Adaptation:

```text
height: 52–56px
radius: 8px
border: 1px solid #DDDDDD
font: 16px
```

Focus:

```text
2px orange/ink border
```

Error:

```text
1–2px error border
error helper text
```

---

# 37. Badges

Use rounded pills.

Examples:

```text
BEST NET RETURN
HIGH CONFIDENCE
UPDATED TODAY
PERISHABLE
```

The reference uses pill badges with small 11px typography. fileciteturn1file0L265-L276

---

# 38. Footer

Keep it lightweight.

```text
About
Data Sources
How Recommendations Work
Privacy
Contact
```

No giant dark footer.

The reference keeps a light footer on the same white canvas. fileciteturn1file0L314-L325

---

# 39. Visual Priority

The page hierarchy should be:

```text
1. Recommended action
2. Net return
3. Recommended mandi
4. Why
5. Market alternatives
6. Trend
7. Data source/confidence
8. Secondary details
```

Never let a chart become more visually important than the recommendation.

---

# 40. Farmer UX Rule

The screen must answer three questions within seconds:

```text
WHERE?
WHEN?
WHY?
```

Where:

```text
Recommended mandi
```

When:

```text
SELL NOW / WAIT
```

Why:

```text
Net return + trend + transport
```

---

# 41. Visual Anti-Patterns

Do not use:

```text
❌ dark cyberpunk dashboard
❌ purple AI gradients
❌ neon green profit cards
❌ giant hero typography
❌ excessive glassmorphism
❌ 10 KPI cards before recommendation
❌ giant maps
❌ tiny tables
❌ fake AI confidence percentages
```

The reference design is intentionally restrained and whitespace-led. fileciteturn1file0L331-L345

---

# 42. Design Token Implementation

Recommended CSS variables:

```css
:root {
  --color-primary: #F97316;
  --color-primary-active: #EA580C;
  --color-primary-soft: #FFEDD5;
  --color-primary-pale: #FFF7ED;

  --color-ink: #222222;
  --color-body: #3F3F3F;
  --color-muted: #6A6A6A;
  --color-muted-soft: #929292;

  --color-border: #DDDDDD;
  --color-border-soft: #EBEBEB;

  --color-canvas: #FFFFFF;
  --color-surface-soft: #F7F7F7;
  --color-surface-strong: #F2F2F2;

  --color-success: #16803C;
  --color-warning: #B45309;
  --color-error: #C13515;
  --color-info: #2563EB;

  --radius-sm: 8px;
  --radius-md: 14px;
  --radius-lg: 20px;
  --radius-xl: 32px;
  --radius-full: 9999px;

  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 12px;
  --space-base: 16px;
  --space-lg: 24px;
  --space-xl: 32px;
  --space-xxl: 48px;
  --space-section: 64px;
}
```

---

# 43. Final Design Principle

The visual system should communicate:

> **Simple enough for a farmer. Trustworthy enough for a judge. Modern enough to feel like a serious product.**

The orange/saffron brand color should create warmth and Indian agricultural identity without turning the UI into a stereotypical "government portal".

The reference's most useful design lesson is not its exact appearance. It is the discipline of using **one strong accent, generous whitespace, modest typography, rounded surfaces, and restrained elevation**. fileciteturn1file0L337-L345

---

# 44. Tailwind CSS Implementation

The project uses Tailwind CSS (latest) as its primary styling system.

All design tokens from this document must be registered in `tailwind.config.ts` so they are available as Tailwind utility classes.

## Required Tailwind theme extension

```ts
// tailwind.config.ts
import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#F97316",
          active:  "#EA580C",
          soft:    "#FFEDD5",
          pale:    "#FFF7ED",
          foreground: "#FFFFFF",
        },
        ink:     "#222222",
        body:    "#3F3F3F",
        muted:   "#6A6A6A",
        border:  "#DDDDDD",
        canvas:  "#FFFFFF",
        success: "#16803C",
        warning: "#B45309",
        error:   "#C13515",
        info:    "#2563EB",
      },
      borderRadius: {
        sm:   "8px",
        md:   "14px",
        lg:   "20px",
        xl:   "32px",
        full: "9999px",
      },
      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "Helvetica Neue",
          "Arial",
          "sans-serif",
        ],
      },
      spacing: {
        section: "64px",
      },
    },
  },
  plugins: [],
} satisfies Config;
```

Use token-based class names such as:

```text
bg-primary
text-ink
border-border
rounded-md
```

Do not hard-code raw hex values in JSX class strings.

---

# 45. shadcn/ui Usage Rules

The project uses shadcn/ui for all primitive UI components.

## Rules

```text
✅ Install components via the MCP tool only
✅ Do not hand-write replacements for Button, Input, Card, Badge, Dialog, etc.
✅ Customize components by editing the generated file in src/components/ui/
✅ Override tokens through tailwind.config.ts, not by forking internal shadcn styles
✅ Use the project's Tailwind color tokens (not the default slate/zinc shadcn palette)
```

## shadcn/ui configuration

`components.json` must be configured to use the project's Tailwind theme:

```json
{
  "style": "default",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "config": "tailwind.config.ts",
    "css": "src/styles/globals.css",
    "baseColor": "neutral",
    "cssVariables": true
  },
  "aliases": {
    "components": "src/components",
    "utils": "src/lib/utils"
  }
}
```

## Do not

```text
❌ Hand-write Button, Input, Card, Badge from scratch
❌ Mix shadcn/ui with Chakra UI, MUI, or Ant Design
❌ Override shadcn internals with !important
❌ Use shadcn's default blue/slate palette without mapping to the project's orange tokens
```
