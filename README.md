# EnrollPilot
Student lead CRM and sales dashboard for edtech teams (prototype, fictional demo data).

## Features
Dashboard, lead add/edit/delete/search, transparent weighted lead scoring (not an ML model),
follow-ups due, communication history, segments, AI message drafts.

## Stack
FastAPI, SQLite, HTML/CSS/JavaScript, OpenAI API (optional).

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    export APP_PASSWORD=choose-one   # PowerShell: $env:APP_PASSWORD="choose-one"
    export OPENAI_API_KEY=your-key   # optional; PowerShell: $env:OPENAI_API_KEY="your-key"
    uvicorn app:app --reload

Open http://127.0.0.1:8000. Any username works, with your APP_PASSWORD.

## Limits
One shared password, no user roles. Each save replaces all leads, so use one editor at a time.
Nothing is sent by email, SMS or WhatsApp. No GTM or market research module yet.
