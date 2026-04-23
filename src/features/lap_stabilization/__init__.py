"""
Lap Stabilization Engine

Analyzes lap telemetry in real-time to determine driver performance phases:
- WARMUP: Initial adaptation phase
- FINDING_PACE: Active improvement phase  
- STABLE: Consistent optimal performance

Provides recommendations based on current phase.
"""

from .domain.phase_detector import LapStabilizationAnalyzer
from .application.lap_analysis_service import LapAnalysisService
from .application.models import LapAnalysisResult

__all__ = [
    "LapStabilizationAnalyzer",
    "LapAnalysisService", 
    "LapAnalysisResult",
]
