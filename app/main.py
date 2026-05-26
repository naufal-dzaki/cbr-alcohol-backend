from fastapi import FastAPI
from app.database.session import engine, Base

from app.models import dataset, case_base, evaluation, diagnosis

app = FastAPI(
    title="CBR Alcohol Prediction API",
    description="Backend Service for Case-Based Reasoning System",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"status": "success", "message": "API CBR is running smoothly!"}