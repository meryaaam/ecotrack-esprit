from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class WasteBinBase(BaseModel):
    location: str
    waste_type: str
    fill_level: float
    hours_since_cleared: float
    building_occupancy: float

class WasteBinCreate(WasteBinBase):
    pass

class PredictionResponse(BaseModel):
    bin_id: Optional[int] = None
    predicted_hours_to_overflow: float
    risk_level: str
    recommendation: str

class PredictionRecordResponse(BaseModel):
    id: int
    bin_id: int
    predicted_hours_to_overflow: float
    risk_level: str
    recommendation: str
    created_at: datetime

    class Config:
        from_attributes = True

class WasteBinResponse(WasteBinBase):
    id: int
    updated_at: datetime
    predictions: List[PredictionRecordResponse] = []

    class Config:
        from_attributes = True

class StandalonePredictionRequest(BaseModel):
    fill_level: float
    hours_since_cleared: float
    building_occupancy: float
    is_weekend: bool = False