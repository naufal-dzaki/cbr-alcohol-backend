from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.session import get_db
from app.models.diagnosis import Diagnosis, DiagnosisNeighbor, DiagnosisStatus, ReviseLog
from app.models.case_base import CaseBase
from app.schemas.diagnosis_schema import DiagnosisInput, ReviseAction
from app.services.cbr_engine import run_cbr_diagnosis, normalize_value

router = APIRouter(prefix="/api/diagnoses", tags=["Diagnosis & Revise"])

@router.post("")
def create_diagnosis(payload: DiagnosisInput, db: Session = Depends(get_db)):
    """Simulasi Diagnosis dari Public User"""
    try:
        result = run_cbr_diagnosis(db, payload.dict())
        encoded = result["encoded_data"]

        # Simpan Kasus Baru (PENDING)
        new_diag = Diagnosis(
            sex=encoded['sex'], address=encoded['address'], pstatus=encoded['pstatus'],
            romantic=encoded['romantic'],
            famrel=normalize_value(payload.famrel, 'famrel'),
            studytime=normalize_value(payload.studytime, 'studytime'),
            failures=normalize_value(payload.failures, 'failures'),
            absences=normalize_value(payload.absences, 'absences'),
            freetime=normalize_value(payload.freetime, 'freetime'),
            goout=normalize_value(payload.goout, 'goout'),
            k_used=result['k_used'],
            max_similarity=result['max_similarity'],
            predicted_label=result['predicted_label']
        )
        db.add(new_diag)
        db.flush() 

        for n in result['neighbors']:
            neighbor_record = DiagnosisNeighbor(
                diagnosis_id=new_diag.id,
                case_base_id=n['case_base_id'],
                similarity_score=n['similarity'],
                rank=n['rank']
            )
            db.add(neighbor_record)
        
        db.commit()

        return {
            "status": "success",
            "message": "Diagnosis berhasil dilakukan",
            "data": {
                "diagnosis_id": new_diag.id,
                "predicted_label": result['predicted_label'],
                "max_similarity": result['max_similarity'],
                "k_used": result['k_used'],
                "neighbors": result['neighbors']
            }
        }

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ADMIN ENDPOINTS (Revise & Retain)
# ==========================================
@router.get("")
def get_diagnosis_history(db: Session = Depends(get_db)):
    """Menampilkan antrean kasus untuk admin"""
    diagnoses = db.query(Diagnosis).order_by(desc(Diagnosis.created_at)).all()
    return {"status": "success", "data": diagnoses}

@router.patch("/{id}/revise")
def revise_and_retain(id: int, payload: ReviseAction, db: Session = Depends(get_db)):
    """Validasi Pakar: Approve, Revise, atau Reject (REVISE & RETAIN)"""
    diagnosis = db.query(Diagnosis).filter(Diagnosis.id == id).first()
    
    if not diagnosis:
        raise HTTPException(status_code=404, detail="Diagnosis tidak ditemukan")
    if diagnosis.status != DiagnosisStatus.PENDING:
        raise HTTPException(status_code=400, detail=f"Diagnosis ini sudah di-proses ({diagnosis.status.value})")

    action = payload.action.upper()
    final_label = diagnosis.predicted_label.value

    # Logika REVISE
    if action == "REVISE":
        if not payload.new_label:
            raise HTTPException(status_code=400, detail="new_label wajib diisi untuk tindakan REVISE")
        
        final_label = payload.new_label.capitalize()
        log = ReviseLog(
            diagnosis_id=diagnosis.id,
            original_label=diagnosis.predicted_label.value,
            new_label=final_label
        )
        db.add(log)
        diagnosis.status = DiagnosisStatus.REVISED

    elif action == "APPROVE":
        diagnosis.status = DiagnosisStatus.APPROVED
    
    elif action == "REJECT":
        diagnosis.status = DiagnosisStatus.REJECTED
        db.commit()
        return {"status": "success", "message": "Kasus ditolak dan tidak dimasukkan ke Case Base"}
    
    else:
        raise HTTPException(status_code=400, detail="Action tidak valid (APPROVE/REVISE/REJECT)")

    new_case = CaseBase(
        dataset_id=None, 
        sex=diagnosis.sex, address=diagnosis.address, pstatus=diagnosis.pstatus,
        romantic=diagnosis.romantic, famrel=diagnosis.famrel, studytime=diagnosis.studytime,
        failures=diagnosis.failures, absences=diagnosis.absences, freetime=diagnosis.freetime,
        goout=diagnosis.goout, original_dalc=None, original_walc=None,
        ground_truth_score=0.0, 
        label=final_label,
        is_synthetic=False 
    )
    db.add(new_case)
    db.commit()

    return {
        "status": "success",
        "message": f"Tindakan {action} berhasil. Kasus telah dimasukkan ke Case Base (Retain)."
    }