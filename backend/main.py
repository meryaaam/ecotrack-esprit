from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from database import Base, engine, get_db
import models, schemas
from ai_model import ai_engine

# Initialize DB Tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EcoTrack ESPRIT - SDG 12 AI API")

# Setup CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "online", "system": "EcoTrack AI Engine Active"}

@app.get("/api/bins", response_model=List[schemas.WasteBinResponse])
def list_waste_bins(db: Session = Depends(get_db)):
    return db.query(models.WasteBin).all()

@app.post("/api/bins", response_model=schemas.WasteBinResponse)
def create_waste_bin(bin_data: schemas.WasteBinCreate, db: Session = Depends(get_db)):
    db_bin = models.WasteBin(**bin_data.dict())
    db.add(db_bin)
    db.commit()
    db.refresh(db_bin)
    return db_bin

@app.delete("/api/bins/{bin_id}")
def delete_waste_bin(bin_id: int, db: Session = Depends(get_db)):
    db_bin = db.query(models.WasteBin).filter(models.WasteBin.id == bin_id).first()
    if not db_bin:
        raise HTTPException(status_code=404, detail="Bin not found")
    db.delete(db_bin)
    db.commit()
    return {"message": f"Bin {bin_id} deleted successfully"}

@app.post("/api/bins/{bin_id}/predict", response_model=schemas.PredictionResponse)
def predict_bin_status(bin_id: int, db: Session = Depends(get_db)):
    db_bin = db.query(models.WasteBin).filter(models.WasteBin.id == bin_id).first()
    if not db_bin:
        raise HTTPException(status_code=404, detail="Bin not found")

    prediction = ai_engine.predict(
        fill_level=db_bin.fill_level,
        hours_cleared=db_bin.hours_since_cleared,
        occupancy=db_bin.building_occupancy
    )

    # Save prediction history record
    record = models.PredictionRecord(
        bin_id=db_bin.id,
        predicted_hours_to_overflow=prediction["predicted_hours_to_overflow"],
        risk_level=prediction["risk_level"],
        recommendation=prediction["recommendation"]
    )
    db.add(record)
    db.commit()

    prediction["bin_id"] = db_bin.id
    return prediction

@app.post("/api/predict/standalone", response_model=schemas.PredictionResponse)
def predict_custom_scenario(req: schemas.StandalonePredictionRequest):
    return ai_engine.predict(
        fill_level=req.fill_level,
        hours_cleared=req.hours_since_cleared,
        occupancy=req.building_occupancy,
        is_weekend=req.is_weekend
    )