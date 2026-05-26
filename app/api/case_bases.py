from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.models.case_base import CaseBase, LabelEnum
from app.schemas.case_base_schema import CaseBaseUpdate

router = APIRouter(prefix="/api/case-bases", tags=["Case Bases"])

@router.get("")
def get_case_bases(
    db: Session = Depends(get_db),
    label: Optional[LabelEnum] = Query(None, description="Filter berdasarkan label (Normal/Waspada/Bahaya)"),
    is_synthetic: Optional[bool] = Query(None, description="Filter data asli (false) atau hasil SMOTE (true)"),
    limit: int = Query(100, description="Batasi jumlah data yang direturn"),
    offset: int = Query(0, description="Offset untuk pagination")
):
    """Mengambil list Case Base dengan opsi filter dan pagination"""
    query = db.query(CaseBase)

    if label:
        query = query.filter(CaseBase.label == label)
    if is_synthetic is not None:
        query = query.filter(CaseBase.is_synthetic == is_synthetic)

    total_data = query.count()
    cases = query.offset(offset).limit(limit).all()

    return {
        "status": "success",
        "data": cases,
        "meta": {
            "total": total_data,
            "limit": limit,
            "offset": offset
        }
    }

@router.patch("/{id}")
def update_case_base(id: int, payload: CaseBaseUpdate, db: Session = Depends(get_db)):
    """Mengedit parameter atau label pada case tertentu (Revise manual)"""
    case = db.query(CaseBase).filter(CaseBase.id == id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Data Case Base tidak ditemukan")

    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(case, key, value)

    db.commit()
    db.refresh(case)

    return {
        "status": "success",
        "message": f"Data Case Base ID {id} berhasil diperbarui",
        "data": case
    }

@router.delete("/{id}")
def delete_case_base(id: int, db: Session = Depends(get_db)):
    """Menghapus data case base (digunakan jika ada outlier/noise)"""
    case = db.query(CaseBase).filter(CaseBase.id == id).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Data Case Base tidak ditemukan")

    db.delete(case)
    db.commit()

    return {
        "status": "success",
        "message": f"Data Case Base ID {id} berhasil dihapus"
    }