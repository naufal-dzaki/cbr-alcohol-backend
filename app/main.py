from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.session import engine, Base

from app.models import dataset, case_base, evaluation, diagnosis

from app.api import dashboard
from app.api import auth
from app.api import datasets
from app.api import evaluations
from app.api import case_bases
from app.api import diagnoses

app = FastAPI(
    title="CBR Alcohol Prediction API",
    description="Backend Service for Case-Based Reasoning System",
    version="1.0.0"
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(datasets.router)
app.include_router(evaluations.router)
app.include_router(case_bases.router)
app.include_router(diagnoses.router)

@app.get("/")
def read_root():
    return {"status": "success", "message": "API CBR is running smoothly!"}