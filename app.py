from contextlib import closing
from pathlib import Path
from typing import Dict, List
import json
import logging
import os
import secrets
import sqlite3

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from openai import OpenAI
from pydantic import BaseModel

logger = logging.getLogger("enrollpilot")

BASE_DIR = Path(__file__).resolve().parent
STATIC_INDEX = BASE_DIR / "static" / "index.html"
DB_PATH = Path(os.getenv("DB_PATH", str(BASE_DIR / "enrollpilot.db")))

basic = HTTPBasic()


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(DB_PATH), timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY, data TEXT)")
    return con


def init_db():
    with closing(connect()) as con, con:
        pass


def auth(c: HTTPBasicCredentials = Depends(basic)):
    password = os.getenv("APP_PASSWORD")
    if not password:
        raise HTTPException(503, "Server misconfigured: set APP_PASSWORD environment variable.")
    if not secrets.compare_digest(c.password.encode("utf-8"), password.encode("utf-8")):
        raise HTTPException(401, "Wrong password", {"WWW-Authenticate": "Basic"})


app = FastAPI(title="EnrollPilot")
init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", dependencies=[Depends(auth)])
def home():
    if not STATIC_INDEX.exists():
        raise HTTPException(500, "Frontend file static/index.html is missing.")
    return FileResponse(str(STATIC_INDEX))


@app.get("/api/config", dependencies=[Depends(auth)])
def get_config():
    return {
        "ai_enabled": bool(os.getenv("OPENAI_API_KEY")),
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    }


@app.get("/api/leads", dependencies=[Depends(auth)])
def get_leads():
    with closing(connect()) as con:
        rows = con.execute("SELECT data FROM leads ORDER BY id").fetchall()
    return [json.loads(row[0]) for row in rows]


@app.put("/api/leads", dependencies=[Depends(auth)])
def put_leads(leads: List[Dict]):
    rows = []
    seen_ids = set()
    for idx, item in enumerate(leads, start=1):
        if not isinstance(item, dict):
            raise HTTPException(400, "Each lead must be a JSON object.")
        raw_id = item.get("id")
        try:
            lead_id = int(raw_id) if raw_id is not None else idx
        except (TypeError, ValueError):
            raise HTTPException(400, f"Invalid lead id: {raw_id!r}")
        if lead_id in seen_ids:
            raise HTTPException(400, f"Duplicate lead id: {lead_id}")
        seen_ids.add(lead_id)
        item["id"] = lead_id
        rows.append((lead_id, json.dumps(item)))

    with closing(connect()) as con, con:
        con.execute("DELETE FROM leads")
        con.executemany("INSERT INTO leads VALUES (?, ?)", rows)
    return {"saved": len(rows)}


class Draft(BaseModel):
    prompt: str


@app.post("/api/draft", dependencies=[Depends(auth)])
def draft(d: Draft):
    prompt = d.prompt.strip()
    if not prompt:
        raise HTTPException(400, "Prompt cannot be empty.")
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(503, "Demo mode: set OPENAI_API_KEY to enable AI drafts.")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        r = OpenAI().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt[:4000]}],
        )
    except Exception as exc:
        logger.exception("OpenAI draft request failed: %s", exc)
        raise HTTPException(502, "The AI request failed. Check your API key, billing, and model.")
    return {"text": r.choices[0].message.content or ""}
