# EnrollPilot
Student lead CRM and sales dashboard for edtech teams (prototype, fictional demo data).

## Live Deployment (Render)
- **Render Service ID:** `srv-dcn8euflk1mc73dv7gr0`

## Features
- Dashboard with KPIs, pipeline stages, lead sources, and sales team breakdown
- Lead add/edit/delete, live search, score & status filters, CSV download/copy
- Transparent weighted lead scoring (not an ML model)
- Follow-ups due view and per-lead communication history
- Segments and conversion insights
- AI message drafts (optional OpenAI integration; shows Demo mode notice without key)
- Mobile-responsive layout and `/health` check endpoint

## Stack
FastAPI, SQLite (WAL mode), HTML/CSS/JavaScript, OpenAI API (optional).

## Run Locally
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
$env:APP_PASSWORD="choose-one"    # macOS/Linux: export APP_PASSWORD=choose-one
$env:OPENAI_API_KEY="your-key"    # optional
uvicorn app:app --reload
```

Open http://127.0.0.1:8000. Any username works, with your `APP_PASSWORD`.

## Deploy Live (Render)
1. Push this repo to GitHub.
2. On [Render](https://render.com), click **New +** → **Blueprint** (auto-reads `render.yaml`) or **Web Service**:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
3. Set environment variables (see `.env.example`):
   - `APP_PASSWORD` (required)
   - `OPENAI_API_KEY` (optional)
   - `OPENAI_MODEL` (optional, default `gpt-4o-mini`)

## Limits
- One shared password, no user roles.
- Each save replaces all leads, so use one editor at a time.
- On free hosting tiers with ephemeral storage, SQLite changes reset on restart/redeploy and re-seed demo data. For persistent storage, mount a disk (set `DB_PATH`) or migrate to a hosted database.
- Nothing is sent automatically by email, SMS, or WhatsApp.
