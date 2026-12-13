## Descrizione del progetto

Il progetto consiste nello sviluppo di in un portale web per la prenotazione e gestione delle lezioni universitarie a capienza limitata.
L’obiettivo è semplificare il processo di prenotazione e organizzazione delle attività didattiche

Il sistema mira a migliorare l'esperienza di utilizzo sia degli studenti, semplificando le procedure di iscrizione 
e cancellazione dai corsi, sia dei docenti, offrendo strumenti per la prenotazione delle aule e la pianificazione delle lezioni, evitando sovrapposizioni e problemi legati alla capienza.

Per motivi legati alla complessità del progetto, non è stata implementata la logica relativa all’autenticazione degli utenti.

## Funzionalità dell'applicazione
Il sistema accetta due tipi di utenti: studenti e docenti

### Requisiti Funzionali Studente
L'utente studente deve poter:
* Visualizzare l'elenco dei corsi disponibili con relativi orari, aula e posti residui,con data, orario di inizio/fine e capienza totale.
* Iscriversi ad un corso.
* Visualizzare lo storico delle proprie iscrizioni.
* Cancellare una propria prenotazione prima dell'inizio del corso.

### Requisiti Funzionali Docente
L'utente docente deve poter:
* Visualizzare l'elenco delle aule disponibili con data, slot temporali e capienza totale.
* Visualizzare il numero e l'elenco degli studenti iscritti ad un corso.
* Prenotare l'aula per un corso.
* Eliminare una lezione prima di un tempo limite.
* Visualizzare la programmazione delle lezioni degli altri docenti

## Struttura del progetto
La struttura del progetto è stata organizzata in due componenti principali, backend e frontend, ciascuno con responsabilità ben definite.

Il backend gestisce la logica di dominio, ovvero le regole di business relative alle lezioni e alle prenotazioni. 
Le funzionalità vengono esposte attraverso API REST sviluppate con FastAPI, mentre l'interazione con il database MySQL è gestita tramite l'ORM SQLAlchemy.

Il frontend sviluppato con React comunica con il backend attraverso gli endpoint REST, e fornisce all'utente un'interfaccia web per interagire con le funzionalità del sistema.

## Strumenti utilizzati
### Ambiente di sviluppo
* Git come VCS
* uv come project manager
* Visual Studio Code
* Docker e Docker Compose
### Backend
* FastAPI framework web per l'esposizione delle API REST
* MySQL Server come database relazionale
* SQLAlchemy come orchestrator
* Pydantic per schemi JSON
* Uvicorn come server ASGI
### Testing e Code review
* Pytest come framework di test
* Coverage per la copertura del codice
* Hypothesis per Property-Based Testing
* Mutmut per il Mutation Testing
* Ruff come linter
### Frontend
* React + Vite utilizzato come framework per il frontend
* npm come package manager

## Requisiti per l'avvio
* Docker
* Rinominare il file backend/src/backend/.env.example in backend/src/backend/.env inserendo le credenziali di MySQL
* MySQL Server

## Quick Start
```bash
git clone https://github.com/Enricoloose/AuleSmart.git
cd AuleSmart
cp backend/src/backend/.env.example backend/src/backend/.env
// Inserire le proprie credenziali MySQL
docker compose up --build
```


