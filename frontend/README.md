# AuleSmart — Frontend

Applicazione web sviluppata con **React**, **TypeScript** e **Vite** per l'accesso ai servizi Studente e Docente di AuleSmart.

## Struttura

- `src/components/` — Header e Footer UniFe, layout condiviso (`AppShell`), navigazione, `SuspenseLoader`, `ErrorBoundary` e notifiche.
- `src/features/` — Moduli funzionali per utenti (`users`), lezioni e aule (`lessons`), prenotazioni e storico (`reservations`).
- `src/routes/` — Configurazione rotte client-side con caricamento lazy (`TanStack Router`).
- `src/lib/` — Client HTTP (`apiClient`) e utilità di validazione date/orari (`dateUtils`).
- `src/types/` — Tipi TypeScript allineati agli schemi del backend.

## Avvio del server frontend

* npm install
* npm run dev


