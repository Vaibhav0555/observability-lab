import os
import random
import time
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Where the database is. Docker Compose passes this in as an environment variable.
DB_URL = os.environ.get("DATABASE_URL", "postgresql://notes:notes@localhost:5432/notes")


def db():
    return psycopg.connect(DB_URL, autocommit=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup: wait for Postgres, then create the table if it doesn't exist.
    for attempt in range(30):
        try:
            with db() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    " id SERIAL PRIMARY KEY,"
                    " text TEXT NOT NULL,"
                    " created_at TIMESTAMPTZ DEFAULT now())"
                )
            break
        except psycopg.OperationalError:
            print(f"Postgres not ready yet (attempt {attempt + 1}), retrying in 2s...")
            time.sleep(2)
    yield


app = FastAPI(title="notes-api", lifespan=lifespan)


class NoteIn(BaseModel):
    text: str


@app.get("/health")
def health():
    # Used by Docker (and later by monitoring) to check the app is alive.
    with db() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}


@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    with db() as conn:
        row = conn.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id, text, created_at",
            (note.text,),
        ).fetchone()
    return {"id": row[0], "text": row[1], "created_at": row[2]}


@app.get("/notes")
def list_notes():
    with db() as conn:
        rows = conn.execute(
            "SELECT id, text, created_at FROM notes ORDER BY id DESC LIMIT 50"
        ).fetchall()
    return [{"id": r[0], "text": r[1], "created_at": r[2]} for r in rows]


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    with db() as conn:
        row = conn.execute(
            "SELECT id, text, created_at FROM notes WHERE id = %s", (note_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="note not found")
    return {"id": row[0], "text": row[1], "created_at": row[2]}


# ---- "Break it on purpose" endpoints, used to practise finding problems ----

@app.get("/slow")
def slow():
    # Simulates a slow request: waits 1 to 3 seconds.
    delay = random.uniform(1, 3)
    time.sleep(delay)
    return {"slept_seconds": round(delay, 2)}


@app.get("/error")
def error():
    # Simulates a server bug: always returns HTTP 500.
    raise HTTPException(status_code=500, detail="simulated server error")
