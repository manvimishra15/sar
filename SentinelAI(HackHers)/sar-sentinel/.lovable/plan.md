
# AI-Powered SAR Narrative Generator with Audit Trail

## Overview
A premium fintech compliance dashboard for AML Analysts, Compliance Officers, and Regulators. Features AI-powered SAR narrative generation, explainable audit trails, case management, and analytics.

## Design System
- **Colors**: Deep navy (#0A2540), blue accent (#2E90FA), teal (#14B8A6), gold (#BFA36F), beige background (#F7F5F2)
- **Typography**: Playfair Display for headings (serif, bold, premium), Inter for body text
- **Style**: Rounded corners, soft shadows, generous spacing, layered panels

## Pages & Features

### 1. Landing Page
- Hero section with gradient background, bold headline, CTA
- Feature highlights: SAR Generation, Audit Trail, Risk Intelligence
- Visual product mockup section, footer CTA

### 2. Dashboard
- Welcome header with user greeting
- Risk overview cards (High/Medium/Low with color coding)
- AI insights panel, recent alerts list, recent reports

### 3. Cases Page
- Filterable data table with search, status filters
- Click-through to Case Detail

### 4. Case Detail
- Case summary card, transactions table, risk indicators
- Action buttons (Assign, Escalate, Generate SAR)

### 5. Alerts Page
- Alert list with severity badges
- Tags for typologies (structuring, layering, etc.)

### 6. Reports Page
- SAR report list with status indicators

### 7. Report Detail
- Full SAR narrative display, risk score visualization
- Button to view Audit Trail

### 8. Generate SAR (Core Feature)
- Split layout: Left = editable narrative sections (Intro, Customer Profile, Transactions, Suspicious Indicators, Conclusion)
- Right = "Why was this flagged" explainability panel with rule-based insights
- Actions: Generate SAR, Save Draft, Approve Filing

### 9. Audit Trail (Key Differentiator)
- Scroll-based structured layout with expandable sections
- Case summary, input data, rule detection results
- AI generation trace (Prompt / Context / Output tabs)
- Sentence-level interactive explainability
- Vertical timeline, Human vs AI diff view

### 10. Analytics
- Charts via Recharts: risk distribution, trends over time, case volumes

### 11. Settings
- Role selection, user preferences

## State Management
- Zustand store for global state (cases, transactions, SAR data, audit logs)
- Local state for UI interactions

## Data Layer
- Comprehensive mock data: cases, transactions, alerts, SAR narratives, audit logs

## Navigation
- Sidebar layout with collapsible navigation
- Active route highlighting, grouped menu items

## Interactions
- Hover states, expand/collapse sections, tabbed views
- Click-to-explain sentences in audit trail
- Slide-in detail panels, smooth transitions
