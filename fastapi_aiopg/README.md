# FastAPI + aiopg (PostgreSQL)

## Install
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/guestbook"
export GUESTBOOK_TOKEN=secret123   # optional
uvicorn app_postgres:app --reload --port 8002
```

## API
- `GET /reviews`
- `POST /reviews` (requires `X-API-Key` if token set)

## Docker Compose
```bash
docker compose up --build
# API: http://127.0.0.1:8002/reviews
```

## Tests
- Run against local Postgres (compose or your own):
```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/guestbook"
pytest -q
```
