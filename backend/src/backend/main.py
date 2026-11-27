from fastapi import HTTPException, Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker, Session
from backend.database import get_database

app = FastAPI()

@app.get("/health")
def health_check(db: Session = Depends(get_database)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore connessione DB: {e}")