# Django Guestbook (SQLite, sync)

## Install
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python manage.py makemigrations
python manage.py migrate
export GUESTBOOK_TOKEN=secret123  # optional
python manage.py runserver 8000
```

## API
- `GET /reviews` — list reviews
- `POST /reviews` — create (requires header `X-API-Key` if GUESTBOOK_TOKEN set)

## Tests
```bash
python manage.py test
```
