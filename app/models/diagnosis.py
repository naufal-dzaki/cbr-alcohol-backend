import enum
from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime, Enum
from sqlalchemy.sql import func
from app.database.session import Base
from app.models.case_base import LabelEnum

class DiagnosisStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REVISED = "REVISED"
    REJECTED = "REJECTED"

class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    
    # Input fitur dari User (disimpan dalam bentuk raw/normalisasi tergantung kebutuhan)
    sex = Column(Integer, nullable=False)
    address = Column(Integer, nullable=False)
    pstatus = Column(Integer, nullable=False)
    romantic = Column(Integer, nullable=False)
    famrel = Column(Float, nullable=False)
    studytime = Column(Float, nullable=False)
    failures = Column(Float, nullable=False)
    absences = Column(Float, nullable=False)
    freetime = Column(Float, nullable=False)
    goout = Column(Float, nullable=False)

    # Hasil Sistem
    k_used = Column(Integer, nullable=False)
    max_similarity = Column(Float, nullable=False)
    predicted_label = Column(Enum(LabelEnum), nullable=False)
    status = Column(Enum(DiagnosisStatus), default=DiagnosisStatus.PENDING)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DiagnosisNeighbor(Base):
    __tablename__ = "diagnosis_neighbors"

    id = Column(Integer, primary_key=True, index=True)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id", ondelete="CASCADE"), nullable=False)
    case_base_id = Column(Integer, ForeignKey("case_base.id", ondelete="CASCADE"), nullable=False)
    similarity_score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False) # Peringkat neighbor (1, 2, 3...)

class ReviseLog(Base):
    __tablename__ = "revise_logs"

    id = Column(Integer, primary_key=True, index=True)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id", ondelete="CASCADE"), nullable=False)
    original_label = Column(String(50), nullable=False)
    new_label = Column(String(50), nullable=False)
    revised_at = Column(DateTime(timezone=True), server_default=func.now())