from typing import Dict, List
import json, os, secrets, sqlite3
from contextlib import closing
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from openai import OpenAI
from pydantic import BaseModel

DB = os.getenv("DB_PATH", "enrollpilot.db")
basic = HTTPBasic()

def auth(c: HTTPBasicCredentials = Depends(basic)):
    password = os.getenv("APP_PASSWORD")
    if not password or not secrets.compare_digest(c.password.encode(), password.encode()):
        raise HTTPException(401, "Wrong password", {"WWW-Authenticate": "Basic"})

app = FastAPI(dependencies=[Depends(auth)])

def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY, data TEXT)")
        return con.executemany(sql, args) if isinstance(args, list) else con.execute(sql, args).fetchall()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/leads")
def get_leads():
    return [json.loads(row[0]) for row in query("SELECT data FROM leads")]

@app.put("/api/leads")
def put_leads(leads: List[Dict]):
    rows = [(x.get("id"), json.dumps(x)) for x in leads]
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY, data TEXT)")
        con.execute("DELETE FROM leads")
        con.executemany("INSERT INTO leads VALUES (?, ?)", rows)
    return {"saved": len(rows)}

class Draft(BaseModel):
    prompt: str

@app.post("/api/draft")
def draft(d: Draft):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(503, "Demo mode: set OPENAI_API_KEY to enable AI drafts.")
    try:
        r = OpenAI().chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": d.prompt[:4000]}])
    except Exception:
        raise HTTPException(502, "The AI request failed. Check your key and model.")
    return {"text": r.choices[0].message.content}
