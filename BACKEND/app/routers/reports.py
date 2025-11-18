# app/routers/reports.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import schemas, crud, auth, models
from ..deps import get_db

router = APIRouter(prefix="/reports", tags=["reports"])

@router.post("/users", response_model=schemas.ReportOut)
def report_user(payload: schemas.ReportCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    target = crud.get_user(db, payload.reported_user_id)
    if not target:
        raise HTTPException(status_code=404, detail="Usuario reportado no encontrado")
    reporter_id = current_user.id if current_user and current_user.is_active else None
    r = crud.create_report(db, reporter_id=reporter_id, reported_user_id=payload.reported_user_id, reason=payload.reason, details=payload.details)
    return r

# Admin: list reports and resolve
@router.get("/", response_model=List[schemas.ReportOut])
def list_reports(skip: int = 0, limit: int = 50, only_unresolved: bool = False, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin_user)):
    return crud.list_reports(db, skip=skip, limit=limit, only_unresolved=only_unresolved)

@router.post("/{report_id}/resolve", response_model=schemas.ReportOut)
def resolve_report(report_id: int, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin_user)):
    r = db.query(models.Report).filter(models.Report.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reporte no encontrado")
    return crud.resolve_report(db, r)
