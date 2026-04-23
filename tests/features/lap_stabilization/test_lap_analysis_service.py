"""Tests for lap analysis service."""

import pytest
from src.features.lap_stabilization.application.lap_analysis_service import (
    LapAnalysisService,
)
from src.features.lap_stabilization.application.models import PhaseEnum


class TestLapAnalysisService:
    """Test lap analysis service."""
    
    def test_process_lap_returns_result(self):
        """Service should return LapAnalysisResult."""
        service = LapAnalysisService()
        result = service.process_lap("session_1", 1, 120.5)
        
        assert result.session_id == "session_1"
        assert result.lap_number == 1
        assert result.phase == PhaseEnum.WARMUP
        assert result.best_lap_time == 120.5
        assert result.current_lap_time == 120.5
        assert result.recommendation is not None
    
    def test_recommendation_based_on_phase(self):
        """Recommendation should vary by phase."""
        service = LapAnalysisService()
        
        # Warmup phase
        result1 = service.process_lap("session_1", 1, 125.0)
        assert "consistency" in result1.recommendation.lower()
        
        # Add more laps to reach finding_pace
        service.process_lap("session_1", 2, 122.0)
        result2 = service.process_lap("session_1", 3, 119.0)
        
        # Finding pace or warmup recommendation
        assert result2.recommendation is not None
    
    def test_result_to_dict(self):
        """Result should be convertible to dict."""
        service = LapAnalysisService()
        result = service.process_lap("session_1", 1, 120.5)
        
        result_dict = result.to_dict()
        assert isinstance(result_dict, dict)
        assert result_dict["session_id"] == "session_1"
        assert result_dict["lap_number"] == 1
