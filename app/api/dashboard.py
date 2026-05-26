from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.session import get_db
from app.models.case_base import CaseBase
from app.models.diagnosis import Diagnosis, ReviseLog, DiagnosisStatus
from app.models.evaluation import Evaluation

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Mengambil semua statistik untuk halaman utama Admin"""
    
    total_cases = db.query(CaseBase).count()
    
    label_distribution = db.query(CaseBase.label, func.count(CaseBase.id)).group_by(CaseBase.label).all()
    dist_dict = {label.value: count for label, count in label_distribution}

    retained_cases = db.query(CaseBase).filter(CaseBase.dataset_id == None).count()

    total_revise = db.query(ReviseLog).count()

    total_diagnosis = db.query(Diagnosis).count()

    active_eval = db.query(Evaluation).filter(Evaluation.is_active == True).first()
    
    return {
        "status": "success",
        "data": {
            "total_case_base": total_cases,
            "retained_cases": retained_cases,
            "total_revises": total_revise,
            "total_diagnoses": total_diagnosis,
            "label_distribution": dist_dict,
            "active_evaluation": {
                "k_value": active_eval.k_value if active_eval else None,
                "split_ratio": active_eval.split_ratio if active_eval else None,
                "accuracy": active_eval.accuracy if active_eval else 0,
                "precision": active_eval.precision if active_eval else 0,
                "recall": active_eval.recall if active_eval else 0,
                "f1_score": active_eval.f1_score if active_eval else 0
            }
        }
    }