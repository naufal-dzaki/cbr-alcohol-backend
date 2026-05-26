from pydantic import BaseModel
from typing import Optional
from app.models.case_base import LabelEnum

class CaseBaseUpdate(BaseModel):
    sex: Optional[int] = None
    address: Optional[int] = None
    pstatus: Optional[int] = None
    romantic: Optional[int] = None
    famrel: Optional[float] = None
    studytime: Optional[float] = None
    failures: Optional[float] = None
    absences: Optional[float] = None
    freetime: Optional[float] = None
    goout: Optional[float] = None
    label: Optional[LabelEnum] = None