"""
Domain data models.

Pydantic models representing:
- Lap telemetry and metrics
- Stint data
- Session information
- Driver profile
"""

from enum import Enum
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class LapPhase(str, Enum):
    """Current phase of lap analysis"""
    WARMUP = "warmup"           # Initial laps, finding pace
    FINDING_PACE = "finding_pace"  # Active improvement phase
    STABLE = "stable"           # Consistent lap times achieved
    DEGRADATION = "degradation"  # Performance declining


class Lap(BaseModel):
    """Represents telemetry data for a single lap"""
    
    model_config = ConfigDict(use_enum_values=True)
    
    session_id: str
    lap_number: int
    driver_id: str
    track_name: str
    car_class: str
    
    duration_seconds: float = Field(..., gt=0)
    fuel_used: Optional[float] = None
    
    # Performance metrics
    avg_throttle: Optional[float] = Field(None, ge=0, le=1)
    avg_braking: Optional[float] = Field(None, ge=0, le=1)
    max_speed_kmh: Optional[float] = None
    
    # Timestamps
    start_time_iso: str  # ISO 8601 format
    
    # Status
    is_valid: bool = True
    phase: LapPhase = LapPhase.WARMUP


class Stint(BaseModel):
    """Represents a stint (collection of consecutive laps)"""
    
    stint_number: int
    session_id: str
    driver_id: str
    
    laps: list[Lap] = []
    fuel_added: Optional[float] = None
    tires_changed: bool = False
    
    # Computed metrics
    avg_lap_time_seconds: Optional[float] = None
    consistency_score: Optional[float] = Field(None, ge=0, le=100)
    
    def add_lap(self, lap: Lap):
        """Add lap to stint"""
        self.laps.append(lap)


class Session(BaseModel):
    """Represents a racing session"""
    
    session_id: str
    track_name: str
    car_class: str
    session_type: str  # Practice, Qualifier, Race
    
    driver_name: str
    driver_id: str
    
    start_time_iso: str
    end_time_iso: Optional[str] = None
    
    stints: list[Stint] = []
    
    # Summary metrics
    best_lap_time: Optional[float] = None
    laps_completed: int = 0
    is_active: bool = True


class TelemetrySample(BaseModel):
    """Individual telemetry data point within a lap"""
    
    timestamp: float  # Seconds since lap start
    throttle: float = Field(..., ge=0, le=1)
    braking: float = Field(..., ge=0, le=1)
    steering: float = Field(..., ge=-1, le=1)
    speed_kmh: float
    rpm: Optional[int] = None
    
    # Tire telemetry (optional)
    tire_temp_fl: Optional[float] = None  # Front left
    tire_temp_fr: Optional[float] = None  # Front right
    tire_temp_rl: Optional[float] = None  # Rear left
    tire_temp_rr: Optional[float] = None  # Rear right
    
    fuel_level: Optional[float] = None
