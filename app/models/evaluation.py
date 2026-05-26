from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.database.session import Base

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    split_ratio = Column(String(10), nullable=False) # Format: "80:20" atau "60:40"
    k_value = Column(Integer, nullable=False)
    
    # Metrics
    accuracy = Column(Float, nullable=False)
    precision = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    f1_score = Column(Float, nullable=False)
    
    confusion_matrix = Column(JSON, nullable=False)
    is_active = Column(Boolean, default=False) # Flag penanda K mana yang saat ini dipakai
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())