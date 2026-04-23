"""
Data models for lap stabilization analysis output.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from enum import Enum


class PhaseEnum(str, Enum):
    """Performance phase enum"""
    WARMUP = "warmup"
    FINDING_PACE = "finding_pace"
    STABLE = "stable"


class LapAnalysisResult(BaseModel):
    """Result of lap analysis with all metrics."""
    
    model_config = ConfigDict(use_enum_values=True)
    
    session_id: str = Field(..., description="Session identifier")
    lap_number: int = Field(..., ge=1, description="Lap number")
    phase: PhaseEnum = Field(..., description="Current performance phase")
    
    best_lap_time: float = Field(..., gt=0, description="Best lap time in seconds")
    baseline_lap_time: Optional[float] = Field(
        None, gt=0, description="Baseline lap time (only in stable phase)"
    )
    current_lap_time: float = Field(..., gt=0, description="Current lap time")
    
    recommendation: str = Field(..., description="Driver recommendation based on phase")
    
    # Metadata
    timestamp_iso: str = Field(..., description="ISO 8601 timestamp")
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump()
