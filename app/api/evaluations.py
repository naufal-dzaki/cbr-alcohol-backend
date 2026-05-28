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
        
        db.commit()

        grouped_response = {}
        for res in eval_results:
            k = res['k_value']
            if k not in grouped_response:
                grouped_response[k] = {
                    "k_value": k,
                    "scenarios": []
                }
            
            scenario_data = {
                "split_ratio": res['split_ratio'],
                "accuracy": res['accuracy'],
                "precision": res['precision'],
                "recall": res['recall'],
                "f1_score": res['f1_score'],
                "confusion_matrix": res['confusion_matrix']
            }
            grouped_response[k]["scenarios"].append(scenario_data)

        final_data = list(grouped_response.values())

        return {
            "status": "success",
            "message": "Evaluasi berhasil dijalankan untuk seluruh K",
            "data": final_data
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("")
def get_all_evaluations(db: Session = Depends(get_db)):
    """Mengambil list hasil evaluasi dan mengelompokkannya berdasarkan nilai K"""

    evals = db.query(Evaluation).order_by(
        Evaluation.k_value.asc(), 
        Evaluation.accuracy.desc()
    ).all()

    if not evals:
        return {"status": "success", "data": []}

    grouped_response = {}
    
    for record in evals:
        k = record.k_value
        if k not in grouped_response:
            grouped_response[k] = {
                "k_value": k,
                "is_active": False, 
                "scenarios": []
            }
        
        if record.is_active:
            grouped_response[k]["is_active"] = True

        scenario_data = {
            "evaluation_id": record.id, 
            "split_ratio": record.split_ratio,
            "accuracy": record.accuracy,
            "precision": record.precision,
            "recall": record.recall,
            "f1_score": record.f1_score,
            "is_active": record.is_active,
            "confusion_matrix": record.confusion_matrix
        }
        grouped_response[k]["scenarios"].append(scenario_data)

    final_data = list(grouped_response.values())

    return {
        "status": "success",
        "data": final_data
    }

@router.patch("/k/{k_value}/active")
def set_active_k_value(k_value: int, db: Session = Depends(get_db)):
    """Mengaktifkan nilai K tertentu untuk sistem realtime diagnosis"""
    
    exists = db.query(Evaluation).filter(Evaluation.k_value == k_value).first()
    if not exists:
        raise HTTPException(status_code=404, detail=f"Nilai K={k_value} tidak ditemukan dalam riwayat evaluasi")

    db.query(Evaluation).update({"is_active": False})
    
    db.query(Evaluation).filter(Evaluation.k_value == k_value).update({"is_active": True})
    
    db.commit()

    return {
        "status": "success",
        "message": f"K={k_value} berhasil diaktifkan sebagai model utama."
    }