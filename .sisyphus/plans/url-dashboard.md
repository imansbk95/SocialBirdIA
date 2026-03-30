# URL Tracking Dashboard

## TL;DR

> **Quick Summary**: Build a Next.js + Vercel dashboard to track URLs scraped by BirdX, with analytics, Supabase auth, and URL management.

> **Deliverables**:
> - `web/` - Next.js dashboard application
> - Supabase database schema for storing scrape results
> - Modified `main.py` to write to Supabase
> - Analytics page with charts and metrics
> - URL management (add/remove tracked URLs)
> - User authentication

> **Estimated Effort**: Large
> **Parallel Execution**: NO - sequential features
> **Critical Path**: Set up Next.js → Set up Supabase schema → Connect BirdX → Build analytics → Add auth

---

## Context

### Original Request
User wants a web dashboard to track URLs and their scraping results from BirdX.

### Requirements Confirmed
- **Analytics**: Full URL tracking with viral scores, categories, LLM analysis
- **Funds page**: REMOVED
- **Data Flow**: BirdX Python → Supabase → Dashboard reads
- **Auth**: Supabase (user will create account)
- **Features**: Analytics page, navigation, real-time data, auth, add/remove URLs

---

## Work Objectives

### Core Objective
Create a Next.js dashboard that displays BirdX scraping results with analytics and allows users to manage tracked URLs.

### Concrete Deliverables
1. **Next.js Project** (`web/` directory):
   - Next.js 14 with App Router
   - TypeScript
   - Tailwind CSS for styling
   - Recharts for analytics charts

2. **Supabase Integration**:
   - Database schema for scrape results
   - User authentication
   - Row Level Security (RLS)

3. **Analytics Page** (`/analytics`):
   - Total URLs tracked
   - Success/failure rates
   - Viral score distribution (chart)
   - Category breakdown (pie chart)
   - Recent activity timeline

4. **URL Management**:
   - Add new URLs to track
   - Remove URLs from tracking
   - View individual URL history

5. **Navigation**:
   - Sidebar with links
   - Active state indicators
   - Responsive design

### Definition of Done
- [ ] Next.js project runs locally
- [ ] Analytics page shows data
- [ ] Can add/remove URLs
- [ ] Auth works (login/signup)
- [ ] BirdX writes to Supabase

### Must Have
- Analytics dashboard with visualizations
- User authentication
- URL management

### Must NOT Have
- Stock/portfolio features (not needed)
- Funds page (removed)

---

## Verification Strategy

### Test Decision
- **Infrastructure exists**: NO (new Next.js project)
- **Automated tests**: NO (MVP scope)
- **Framework**: N/A - manual verification

### QA Policy
Manual verification via browser interaction.

---

## Execution Strategy

### Feature Breakdown

```
Feature 1: Project Setup
├── Initialize Next.js project in web/ directory
├── Install dependencies (Recharts, Supabase client, etc.)
├── Set up Tailwind CSS
└── Verify dev server runs

Feature 2: Supabase Schema
├── Create database schema (scrape_results, urls, users)
├── Set up Row Level Security
└── Get Supabase credentials

Feature 3: BirdX → Supabase
├── Modify main.py to write to Supabase
├── Create src/supabase.py for DB operations
└── Test write flow

Feature 4: Analytics Page
├── Create /analytics route
├── Build layout with sidebar
├── Add analytics components
├── Connect to Supabase
└── Display charts and metrics

Feature 5: URL Management
├── Create /urls route
├── Add URL form
├── Delete URL functionality
└── List view with status

Feature 6: Authentication
├── Set up Supabase Auth
├── Create login/signup pages
├── Protect routes
└── Add auth state to UI
```

---

## TODOs

- [ ] 1. Initialize Next.js project

  **What to do**:
  - Create `web/` directory
  - Run `npx create-next-app@latest web --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm`
  - Install additional dependencies:
    - `@supabase/supabase-js` - Supabase client
    - `@supabase/ssr` - SSR auth helpers
    - `recharts` - Charts
    - `lucide-react` - Icons
  - Verify `cd web && npm run dev` works

  **Must NOT do**:
  - Don't modify existing BirdX Python code yet

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: Frontend project setup with UI components
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Feature 2, 3, 4, 5, 6
  - **Blocked By**: None

  **References**:
  - `https://nextjs.org/docs/app` - Next.js docs
  - `https://supabase.com/docs` - Supabase docs

  **Acceptance Criteria**:
  - [ ] web/ directory created with Next.js
  - [ ] npm run dev runs without errors
  - [ ] http://localhost:3000 shows Next.js page

  **Commit**: NO

---

- [ ] 2. Set up Supabase schema

  **What to do**:
  - Create tables:
    - `profiles` - User profiles (id, email, created_at)
    - `tracked_urls` - URLs to track (id, user_id, url, name, active, created_at)
    - `scrape_results` - Scrape results (id, url_id, title, content, summary, viral_score, category, scraped_at, user_id)
    - `transactions` - Deposit/withdrawal history (if needed for "funds" concept, but user said remove)
  - Add RLS policies for user data isolation
  - Store credentials in web/.env.local

  **Must NOT do**:
  - Don't create stock-related tables

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Database schema design
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Feature 3, 4, 5, 6
  - **Blocked By**: Feature 1

  **References**:
  - Supabase docs for RLS

  **Acceptance Criteria**:
  - [ ] Tables created in Supabase
  - [ ] RLS policies set
  - [ ] Credentials in .env.local

  **Commit**: NO

---

- [ ] 3. Connect BirdX to Supabase

  **What to do**:
  - Install `supabase` Python package in BirdX
  - Create `src/db.py` for Supabase operations
  - Modify `main.py` to:
    - Authenticate with Supabase
    - Write scrape results to `scrape_results` table
    - Optionally sync `tracked_urls` from Supabase
  - Add Supabase credentials to BirdX .env

  **Must NOT do**:
  - Don't break existing CSV export functionality

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Backend integration
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Feature 4, 5
  - **Blocked By**: Feature 2

  **References**:
  - `main.py` - Existing code to modify
  - `src/scraper.py` - Scraping logic

  **Acceptance Criteria**:
  - [ ] BirdX can write to Supabase
  - [ ] Running main.py populates database
  - [ ] Existing CSV export still works

  **Commit**: NO

---

- [ ] 4. Build Analytics page

  **What to do**:
  - Create `web/src/app/analytics/page.tsx`
  - Build sidebar layout in `web/src/app/layout.tsx`
  - Add navigation component
  - Create analytics components:
    - `StatsCards` - Total URLs, success rate, avg viral score
    - `ViralScoreChart` - Bar chart of viral scores
    - `CategoryPieChart` - Pie chart of categories
    - `RecentActivity` - Timeline of recent scrapes
  - Fetch data from Supabase
  - Add loading states

  **Must NOT do**:
  - Don't include stock/portfolio charts

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: Frontend with charts and UI
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Feature 5, 6
  - **Blocked By**: Feature 3

  **References**:
  - `recharts` library for charts

  **Acceptance Criteria**:
  - [ ] /analytics route works
  - [ ] Charts display data
  - [ ] Sidebar navigation works

  **Commit**: NO

---

- [ ] 5. URL Management page

  **What to do**:
  - Create `web/src/app/urls/page.tsx`
  - Add form to add new URL (URL input, name)
  - List all tracked URLs with:
    - Name/URL display
    - Status (active/inactive)
    - Delete button
  - Connect to Supabase for CRUD operations

  **Must NOT do**:
  - Don't add stock management features

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: Frontend UI
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Feature 6
  - **Blocked By**: Feature 4

  **Acceptance Criteria**:
  - [ ] Can add new URL
  - [ ] Can delete URL
  - [ ] List shows all tracked URLs

  **Commit**: NO

---

- [ ] 6. Authentication

  **What to do**:
  - Set up Supabase Auth in Next.js
  - Create `web/src/app/login/page.tsx`
  - Create `web/src/app/signup/page.tsx`
  - Add auth state to layout
  - Protect routes (redirect to login if not authenticated)
  - Add logout button

  **Must NOT do**:
  - Don't use other auth providers (only Supabase)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Auth integration
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: None
  - **Blocked By**: Feature 5

  **Acceptance Criteria**:
  - [ ] Can sign up new user
  - [ ] Can log in
  - [ ] Protected routes work
  - [ ] Logout works

  **Commit**: NO

---

## Final Verification Wave

- [ ] F1. Full integration test
  Output: All features work together

---

## Success Criteria

### Verification Commands
```bash
cd web && npm run dev
# Visit http://localhost:3000/analytics
```

### Final Checklist
- [ ] Next.js project runs
- [ ] Supabase schema created
- [ ] BirdX writes to Supabase
- [ ] Analytics page shows data
- [ ] URL management works
- [ ] Auth protects routes
