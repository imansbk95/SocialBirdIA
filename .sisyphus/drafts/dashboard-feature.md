# Draft: URL Tracking Dashboard

## Requirements (confirmed)
- **Project**: Add Next.js dashboard to existing BirdX repo
- **Analytics**: Full URL tracking with viral scores, categories, LLM analysis
- **Funds page**: REMOVED - not needed
- **Data Flow**: BirdX Python → Supabase → Dashboard reads
- **Auth**: Supabase (need to create project)
- **Features needed**: Analytics page, navigation, real-time data, auth, add/remove URLs

## Open Questions
- [x] New or existing repo? → Existing repo
- [x] Supabase? → Create new project
- [x] Stock API? → NOT needed
- [x] Analytics scope? → Full analytics
- [x] Funds page? → Remove it
- [x] Data flow? → Scrape → Supabase

## Scope Boundaries
- IN: Next.js dashboard, Supabase integration, BirdX → Supabase writes
- OUT: Stock-related features, Funds page
