# FastAPI + aiosqlite

## Install
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
export GUESTBOOK_TOKEN=secret123   # optional
uvicorn app_sqlite:app --reload --port 8001
```

## API
- `GET /reviews`
- `POST /reviews` (requires `X-API-Key` if token set)

## Tests
```bash
pytest -q
```
