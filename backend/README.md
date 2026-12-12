# AuleSmart — Backend

API REST e logica di dominio per la gestione e prenotazione delle lezioni universitarie, sviluppate in Python con FastAPI, SQLAlchemy e MySQL.

## Struttura

- `src/backend/services/` — Logica di dominio.
- `src/backend/api/` — Endpoint FastAPI, schemi Pydantic e mapper.
- `src/backend/database/` — Modelli di dominio, modelli ORM SQLAlchemy e connessione al database.
- `src/backend/exceptions/` — Eccezioni di dominio usate per i test.
- `tests/` — Test di unità con pytest, Property-Based Test con Hypothesis.

## Configurazione

Per configurare l'ambiente uv:
* uv sync

Copia il file delle variabili d'ambiente src/backend/.env.example contiene delle credenziali di esempio, in un file .env inserendo le credenziali MySQL.

Per eseguire i test sulle logiche di dominio:
* uv run pytest

Per visualizzare la copertura dei branch:
* uv run coverage run -m pytest

Per visualizzare il report di pytest:
* uv run coverage report -m

Per avviare il server backend:
* uv run uvicorn backend.api.endpoint:app



