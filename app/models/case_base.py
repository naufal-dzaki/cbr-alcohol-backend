import enum
from sqlalchemy import Column, Integer, Float, Boolean, ForeignKey, DateTime, Enum
from sqlalchemy.sql import func
from app.database.session import Base

class LabelEnum(str, enum.Enum):
    NORMAL = "Normal"
    WASPADA = "Waspada"
    BAHAYA = "Bahaya"

class CaseBase(Base):
    __tablename__ = "case_base"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)

    # Parameter Kategorikal (Telah di-encode 0/1)
    sex = Column(Integer, nullable=False)
    address = Column(Integer, nullable=False)
    pstatus = Column(Integer, nullable=False)
    romantic = Column(Integer, nullable=False)

    # Parameter Numerik (Telah dinormalisasi Min-Max)
    famrel = Column(Float, nullable=False)
    studytime = Column(Float, nullable=False)
    failures = Column(Float, nullable=False)
    absences = Column(Float, nullable=False)
    freetime = Column(Float, nullable=False)
    goout = Column(Float, nullable=False)

    # Detail Ground Truth
    original_dalc = Column(Integer, nullable=True)
    original_walc = Column(Integer, nullable=True)
    ground_truth_score = Column(Float, nullable=False)

    # Output & Metadata
    label = Column(Enum(LabelEnum), nullable=False)
    is_synthetic = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())