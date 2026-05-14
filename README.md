# REAL/NOT

**Know your lobby.**  
**Human. AI. Hybrid.**

REAL/NOT is an independent community evidence system for estimating real-player presence in multiplayer lobbies. Users upload voluntary match evidence, join or create match rooms, and improve a probabilistic estimate through community correlation.

REAL/NOT does not access private game servers, bypass game APIs, inspect game memory, or claim official bot counts. Results are community estimates based on user-submitted evidence.

## Stack

- Backend: FastAPI, SQLAlchemy-ready structure, SQLite default for local MVP, PostgreSQL via `DATABASE_URL`
- Frontend: React, Vite, TypeScript
- OCR: Mock OCR behind an interface, designed for later OpenCV/Tesseract/EasyOCR replacement

## Local Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Environment

Backend variables are documented in `backend/.env.example`.
Frontend variables are documented in `frontend/.env.example`.

## Current MVP Limits

- OCR is mock-only and clearly marked as `MOCK_OCR_ONLY`.
- Estimates are probabilistic and should not be presented as official bot counts.
- Player names are masked in public responses.
- Delete/upload-retention flows are planned but not yet implemented.

## Product Language

Use:

- confirmed humans
- probable humans
- unknown
- suspected bot-like slots
- probabilistic estimate

Do not use:

- official bot count
- proven bots
- server-confirmed humans
- Activision API result
