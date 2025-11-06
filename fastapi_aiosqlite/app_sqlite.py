import os, aiosqlite
from typing import List
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, Field

DB_PATH = os.getenv("SQLITE_PATH", "guestbook.db")
API_TOKEN = os.getenv("GUESTBOOK_TOKEN")

app = FastAPI(title="Guestbook (aiosqlite)")

class ReviewIn(BaseModel):
    author: str = Field(min_length=1, max_length=100)
    text: str = Field(min_length=1)

class ReviewOut(ReviewIn):
    id: int
    created_at: str

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        ''')
        await db.commit()

@app.on_event("startup")
async def on_startup():
    await init_db()

async def require_api_key(x_api_key: str | None = Header(default=None)):
    if API_TOKEN and x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.get("/reviews", response_model=List[ReviewOut])
async def list_reviews():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        rows = await db.execute_fetchall(
            "SELECT id, author, text, created_at FROM reviews ORDER BY datetime(created_at) DESC"
        )
        return [ReviewOut(**dict(r)) for r in rows]

@app.post("/reviews", response_model=ReviewOut, status_code=201, dependencies=[Depends(require_api_key)])
async def create_review(payload: ReviewIn):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO reviews (author, text) VALUES (?, ?)",
            (payload.author.strip(), payload.text.strip()),
        )
        await db.commit()
        rid = cur.lastrowid
        row = await db.execute_fetchone(
            "SELECT id, author, text, created_at FROM reviews WHERE id = ?", (rid,)
        )
        return ReviewOut(**dict(row))
