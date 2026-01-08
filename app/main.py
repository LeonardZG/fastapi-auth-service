from fastapi import FastAPI

from app.db.database import Base, engine
from app.models import user 

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Service")

@app.get("/health")
def health():
    return {"status": "ok"}
