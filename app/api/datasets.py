from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
import io
import numpy as np

from app.database.session import get_db
from app.models.dataset import Dataset
from app.models.case_base import CaseBase
from app.services.ml_pipeline import process_full_dataset

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])

@router.post("")
async def store_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File harus berformat CSV")

    try:
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')), sep=',')
        
        processed_df = process_full_dataset(df)
        
        new_dataset = Dataset(
            filename=file.filename,
            total_rows=len(processed_df)
        )
        db.add(new_dataset)
        db.commit()
        db.refresh(new_dataset)

        case_base_records = []
        records_dict = processed_df.replace({np.nan: None}).to_dict('records')
        
        for row in records_dict:
            record = CaseBase(
                dataset_id=new_dataset.id,
                sex=row['sex'],
                address=row['address'],
                pstatus=row['Pstatus'],
                romantic=row['romantic'],
                famrel=row['famrel'],
                studytime=row['studytime'],
                failures=row['failures'],
                absences=row['absences'],
                freetime=row['freetime'],
                goout=row['goout'],
                original_dalc=row['original_dalc'],
                original_walc=row['original_walc'],
                ground_truth_score=row['ground_truth_score'],
                label=row['label'].capitalize(),
                is_synthetic=row['is_synthetic']
            )
            case_base_records.append(record)
            
        db.bulk_save_objects(case_base_records)
        db.commit()

        return {
            "status": "success",
            "message": "Dataset berhasil diproses dan disimpan",
            "data": {
                "dataset_id": new_dataset.id,
                "total_original": len(df),
                "total_after_smote": len(processed_df)
            }
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Terjadi kesalahan: {str(e)}")