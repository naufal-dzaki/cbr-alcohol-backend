from pydantic import BaseModel, Field


class DiagnosisInput(BaseModel):
    sex: str = Field(..., description="'F' atau 'M'")
    address: str = Field(..., description="'U' atau 'R'")
    pstatus: str = Field(..., description="'T' atau 'A'")
    romantic: str = Field(..., description="'no' atau 'yes'")
    famrel: float = Field(..., ge=1, le=5)
    studytime: float = Field(..., ge=1, le=4)
    failures: float = Field(..., ge=0, le=3)
    absences: float = Field(..., ge=0, le=75)
    freetime: float = Field(..., ge=1, le=5)
    goout: float = Field(..., ge=1, le=5)

class ReviseAction(BaseModel):
    action: str = Field(..., description="'APPROVE', 'REVISE', atau 'REJECT'")
    new_label: str | None = Field(default=None, description="Wajib diisi jika action = 'REVISE'")