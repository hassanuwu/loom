# Loom · Saurer Tracker

Production tracking system for a Saurer embroidery unit. It replaces the daily Excel sheets with one web app that the floor team and management can open from any phone or computer.

**Live:** https://saurer-tracker.vercel.app

<p align="center"><img src="https://github.com/user-attachments/assets/9736c4e0-983a-4d9c-8610-d911acbcd150" alt="Saurer Tracker homepage" width="100%"></p>

## What it does

| Module | Purpose |
| --- | --- |
| **Production Dashboard** | Daily log for every machine, split into day and night shifts: design, stitch count, LC, ND, ND (BL) and notes. Includes a month summary with active and idle days, and a date finder. |
| **Gate Pass** | Register of outgoing shipments: gate pass number, date, party, design, total pieces, weight, and the fresh / sample / B-grade split. |
| **Raw Stock** | Material purchase ledger: date, quantity, rate, description, total, supplier and remarks. |

The home page gives an overview of all three modules with live record counts.

## Tech stack

- **Backend:** Python, [FastAPI](https://fastapi.tiangolo.com/), SQLite
- **Frontend:** plain HTML, CSS and JavaScript (no build step)
- **Hosting:** [Vercel](https://vercel.com/) serverless Python runtime

## Project structure

```
api/index.py        Vercel entry point (loads the FastAPI app)
app/main.py         Routes and REST API
app/database.py     SQLite schema, connection and seed data
static/home.html    Home page
static/index.html   Production dashboard
static/gatepass.html  Gate pass register
static/rawstock.html  Raw stock ledger
vercel.json         Vercel build and routing config
```

## Running locally

Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8010
```

Open http://localhost:8010. The local database is created at `data/tracker.db` on first run and seeded with the existing production records.

## API

All endpoints return JSON.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` / `POST` | `/api/machines` | List or add machines |
| `DELETE` | `/api/machines/{id}` | Remove a machine |
| `GET` | `/api/entries/{machine_id}` | Shift entries for a machine |
| `PUT` | `/api/entries/{machine_id}` | Create or update a day's entry |
| `GET` / `DELETE` | `/api/entries/{machine_id}/{date}` | Read or delete one day |
| `GET` | `/api/stats/{machine_id}/{year}/{month}` | Month summary |
| `GET` / `POST` | `/api/gatepasses` | List or add gate passes |
| `DELETE` | `/api/gatepasses/{id}` | Remove a gate pass |
| `GET` / `POST` | `/api/rawstock` | List or add stock purchases |
| `DELETE` | `/api/rawstock/{id}` | Remove a stock purchase |

Interactive API docs are available at `/docs` when the app is running.

## Deployment

The project is linked to Vercel. To publish changes to production:

```bash
npx vercel --prod
```

> **Note on data storage:** Vercel's filesystem is read-only except `/tmp`, which is cleared when the app restarts or is redeployed. On Vercel the database is rebuilt from the seed records in `app/database.py`, so entries made on the live site are not permanent. Moving to a hosted database (for example Vercel Postgres, Neon or Turso) is the next step for permanent storage.

## License

Private and proprietary. All rights reserved.
