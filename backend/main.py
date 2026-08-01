"""
main.py — FastAPI entrypoint for the stock insight dashboard.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import validate_config
from core.database import Base, engine
from routers import stocks, watchlist

app = FastAPI(title="Stock Insight Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

validate_config()
Base.metadata.create_all(bind=engine)  # creates tables if they don't exist

app.include_router(stocks.router)
app.include_router(watchlist.router)


@app.get("/health")
def health():
    return {"status": "ok"}