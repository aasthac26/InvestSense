"""
watchlist.py

Simple CRUD for the watchlist - no auth, single shared list for this scope.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from core.database import get_db
from data.models import WatchlistItem

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


class WatchlistAdd(BaseModel):
    symbol: str


@router.get("/")
def get_watchlist(db: Session = Depends(get_db)):
    items = db.query(WatchlistItem).all()
    return [{"symbol": item.symbol, "added_at": item.added_at.isoformat()} for item in items]


@router.post("/")
def add_to_watchlist(item: WatchlistAdd, db: Session = Depends(get_db)):
    symbol = item.symbol.upper()
    existing = db.query(WatchlistItem).filter(WatchlistItem.symbol == symbol).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"{symbol} already in watchlist")

    new_item = WatchlistItem(symbol=symbol)
    db.add(new_item)
    db.commit()
    return {"symbol": symbol, "added": True}


@router.delete("/{symbol}")
def remove_from_watchlist(symbol: str, db: Session = Depends(get_db)):
    symbol = symbol.upper()
    item = db.query(WatchlistItem).filter(WatchlistItem.symbol == symbol).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"{symbol} not in watchlist")

    db.delete(item)
    db.commit()
    return {"symbol": symbol, "removed": True}