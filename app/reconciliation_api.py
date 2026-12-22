from __future__ import annotations
from fastapi import APIRouter

router = APIRouter(prefix="/reconciliation", tags=["reconciliation"])

@router.get("/health")
def health():
    return {"status": "ok", "service": "week2-reconciliation"}
