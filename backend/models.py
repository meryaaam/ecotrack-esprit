from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class WasteBin(Base):
    __tablename__ = "waste_bins"

    id = Column(Integer, primary_key=True, index=True)
    location = Column(String(100), nullable=False)
    waste_type = Column(String(50), nullable=False) # Plastic, Organic, Paper, E-Waste
    fill_level = Column(Float, nullable=False) # 0 to 100 percentage
    hours_since_cleared = Column(Float, nullable=False)
    building_occupancy = Column(Float, nullable=False) # 0 to 100 percentage
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    predictions = relationship("PredictionRecord", back_populates="bin", cascade="all, delete-orphan")

class PredictionRecord(Base):
    __tablename__ = "prediction_records"

    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("waste_bins.id"), nullable=False)
    predicted_hours_to_overflow = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False) # LOW, MEDIUM, HIGH, CRITICAL
    recommendation = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    bin = relationship("WasteBin", back_populates="predictions")