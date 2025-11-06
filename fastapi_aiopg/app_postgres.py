import os
from typing import List
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, Field
import aiopg

DATABASE_URL = os.getenv("DATABASE_URL")
API_TOKEN = os.getenv("GUESTBOOK_TOKEN")

class ReviewIn(BaseModel):
    author: str = Field(min_length=1, max_length=100)
    text: str = Field(min_length=1)

class ReviewOut(ReviewIn):
    id: int
    created_at: str

pool: aiopg.Pool | None = None

async def init_db(conn):
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id SERIAL PRIMARY KEY,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    ''')

@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool
    if not DATABASE_URL:
        raise RuntimeError("Set DATABASE_URL env var, e.g. postgresql://user:pass@localhost:5432/db")
    pool = await aiopg.create_pool(DATABASE_URL, minsize=1, maxsize=5)
    async with pool.acquire() as conn:
        await init_db(conn)
    try:
        yield
    finally:
        pool.close()
        await pool.wait_closed()

app = FastAPI(title="Guestbook (aiopg/PostgreSQL)", lifespan=lifespan)

async def require_api_key(x_api_key: str | None = Header(default=None)):
    if API_TOKEN and x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.get("/reviews", response_model=List[ReviewOut])
async def list_reviews():
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute('''
                SELECT id, author, text, to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"')
                FROM reviews ORDER BY created_at DESC
            ''')
            rows = await cur.fetchall()
            return [ReviewOut(id=r[0], author=r[1], text=r[2], created_at=r[3]) for r in rows]

@app.post("/reviews", response_model=ReviewOut, status_code=201, dependencies=[Depends(require_api_key)])
async def create_review(payload: ReviewIn):
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                '''INSERT INTO reviews (author, text) VALUES (%s, %s)
                   RETURNING id, author, text, to_char(created_at AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS"Z"')''',
                (payload.author.strip(), payload.text.strip())
            )
            rid, author, text, created_at = await cur.fetchone()
            return ReviewOut(id=rid, author=author, text=text, created_at=created_at)
