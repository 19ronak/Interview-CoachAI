# Interview Coach AI frontend

Responsive Next.js App Router frontend for the Interview Coach AI practice product. The interface uses the existing dark navy and purple visual language and contains no resume upload or resume-analysis flows.

## Local setup

1. Copy `.env.example` to `.env.local`.
2. Set `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL`, and `NEXT_PUBLIC_SUPABASE_ANON_KEY` to your own environment values (do not commit `.env.local`).
3. In Supabase Auth, configure the allowed redirect URL for the local app (`http://localhost:3000/dashboard`) and enable email/password sign-in.
4. Install and run: `npm install`, then `npm run dev`.

The frontend sends the signed-in Supabase access token as `Authorization: Bearer <token>` on API calls and retries a 401 once after refreshing the session. API requests target the configured API base URL; without a value it defaults to `http://localhost:8000`.

## Routes

- `/login` and `/signup` — Supabase email/password authentication
- `/dashboard` — protected overview, recent sessions, and practice metrics
- `/interview/new` — interview type, difficulty, and question count setup
- `/interview/[id]` — live Q&A and per-answer evaluation
- `/history` — session list with resume/report links
- `/report/[id]` — completed session report and answer transcript

App routes under `(protected)` are guarded in the browser by the Supabase session provider. `.env.example` contains placeholders only; no credentials are included.
