from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.evaluation import Evaluation
from app.services.evaluation import run_evaluation_pipeline

router = APIRouter(prefix="/api/evaluations", tags=["Evaluations"])

@router.post("/run")
def trigger_evaluations(db: Session = Depends(get_db)):
    """Menjalankan ulang seluruh pengujian K dan menyimpan hasilnya"""
    try:
        eval_results = run_evaluation_pipeline(db)

        db.query(Evaluation).delete()

        saved_evals = []
        for res in eval_results:
            new_eval = Evaluation(
                split_ratio=res['split_ratio'],
                k_value=res['k_value'],
                accuracy=res['accuracy'],
                precision=res['precision'],
                recall=res['recall'],
                f1_score=res['f1_score'],
                confusion_matrix=res['confusion_matrix']
            )
            db.add(new_eval)
            saved_evals.append(new_eval)

        db.commit()

        return {
            "status": "success",
            "message": "Evaluasi berhasil dijalankan untuk seluruh K",
            "data": eval_results
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("")
def get_all_evaluations(db: Session = Depends(get_db)):
    """Mengambil list hasil evaluasi, diurutkan dari akurasi tertinggi"""
    evals = db.query(Evaluation).order_by(Evaluation.accuracy.desc()).all()
    return {"status": "success", "data": evals}

@router.patch("/{id}/active")
def set_active_k(id: int, db: Session = Depends(get_db)):
    """Menentukan konfigurasi K mana yang akan dipakai untuk sistem realtime"""
    target_eval = db.query(Evaluation).filter(Evaluation.id == id).first()
    
    if not target_eval:
        raise HTTPException(status_code=404, detail="ID Evaluasi tidak ditemukan")

    db.query(Evaluation).update({"is_active": False})
    
    target_eval.is_active = True
    db.commit()

    return {
        "status": "success",
        "message": f"K={target_eval.k_value} dengan skenario {target_eval.split_ratio} berhasil diaktifkan sebagai model utama."
    }