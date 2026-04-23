"""
Application service for lap analysis.

Orchestrates the lap stabilization analyzer and formats output.
"""

from datetime import datetime
from typing import Optional
from ..domain.phase_detector import LapStabilizationAnalyzer, Phase
from .models import LapAnalysisResult, PhaseEnum


class LapAnalysisService:
    """Main service for lap analysis."""
    
    def __init__(self):
        """Initialize service."""
        self._analyzer = LapStabilizationAnalyzer()
    
    def process_lap(
        self,
        session_id: str,
        lap_number: int,
        lap_time: float
    ) -> LapAnalysisResult:
        """
        Process a new lap and generate analysis result.
        
        Args:
            session_id: Unique session identifier
            lap_number: Lap number in session
            lap_time: Lap duration in seconds
        
        Returns:
            LapAnalysisResult with all metrics and recommendation
        """
        # Analyze lap
        phase, baseline = self._analyzer.analyze_lap(session_id, lap_number, lap_time)
        
        # Get metrics
        best_lap = self._analyzer.get_best_lap(session_id)
        
        # Generate recommendation
        recommendation = self._get_recommendation(phase)
        
        # Create result
        result = LapAnalysisResult(
            session_id=session_id,
            lap_number=lap_number,
            phase=PhaseEnum(phase.value),
            best_lap_time=best_lap,
            baseline_lap_time=baseline,
            current_lap_time=lap_time,
            recommendation=recommendation,
            timestamp_iso=datetime.utcnow().isoformat()
        )
        
        return result
    
    def _get_recommendation(self, phase: Phase) -> str:
        """Generate recommendation based on phase."""
        recommendations = {
            Phase.WARMUP: "Focus on consistency and smooth inputs. Avoid pushing too hard.",
            Phase.FINDING_PACE: "Approaching optimal rhythm. Continue refining brake and throttle points.",
            Phase.STABLE: "Excellent consistency! Good phase to test setup changes (brake bias, fuel strategy).",
        }
        return recommendations.get(phase, "Unknown phase")
    
    def reset_session(self, session_id: str) -> None:
        """Reset analyzer for session."""
        self._analyzer.reset_session(session_id)
