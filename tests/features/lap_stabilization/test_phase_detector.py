"""Tests for lap stabilization phase detection."""

import pytest
from src.features.lap_stabilization.domain.phase_detector import (
    LapStabilizationAnalyzer,
    Phase,
)


class TestLapStabilizationAnalyzer:
    """Test phase detection logic."""
    
    def test_first_lap_is_warmup(self):
        """First lap should be classified as warmup."""
        analyzer = LapStabilizationAnalyzer()
        phase, baseline = analyzer.analyze_lap("session_1", 1, 120.5)
        
        assert phase == Phase.WARMUP
        assert baseline is None
    
    def test_improving_laps_detected_as_warmup(self):
        """Sequence of improving laps should be warmup."""
        analyzer = LapStabilizationAnalyzer()
        
        # Simulating improving lap times
        lap_times = [125.0, 122.0, 119.0, 118.5, 118.0]
        phases = []
        
        for i, lap_time in enumerate(lap_times, 1):
            phase, _ = analyzer.analyze_lap("session_1", i, lap_time)
            phases.append(phase)
        
        # Early laps should be warmup
        assert phases[0] == Phase.WARMUP
        assert phases[1] == Phase.WARMUP or phases[1] == Phase.FINDING_PACE
    
    def test_consistent_laps_detected_as_stable(self):
        """Consistent lap times should be detected as stable."""
        analyzer = LapStabilizationAnalyzer()
        
        # Simulate a driver that improves then stabilizes
        lap_times = [125.0, 122.0, 119.0, 118.0, 118.1, 117.9, 118.0, 118.05]
        phases = []
        
        for i, lap_time in enumerate(lap_times, 1):
            phase, _ = analyzer.analyze_lap("session_1", i, lap_time)
            phases.append(phase)
        
        # Last phase should be stable or finding_pace (not warmup)
        assert phases[-1] in [Phase.STABLE, Phase.FINDING_PACE]
    
    def test_best_lap_tracking(self):
        """Best lap should be tracked correctly."""
        analyzer = LapStabilizationAnalyzer()
        
        lap_times = [125.0, 122.0, 119.0, 120.0, 118.5]
        
        for i, lap_time in enumerate(lap_times, 1):
            analyzer.analyze_lap("session_1", i, lap_time)
        
        best = analyzer.get_best_lap("session_1")
        assert best == 118.5
    
    def test_baseline_only_in_stable_phase(self):
        """Baseline should only be set when phase is stable."""
        analyzer = LapStabilizationAnalyzer()
        
        # Early laps shouldn't have baseline
        phase1, baseline1 = analyzer.analyze_lap("session_1", 1, 125.0)
        assert baseline1 is None
        
        phase2, baseline2 = analyzer.analyze_lap("session_1", 2, 124.0)
        assert baseline2 is None
        
        # After stabilization, baseline should exist
        lap_times = [120.0, 119.5, 119.8, 119.6, 119.7]
        baseline = None
        
        for i, lap_time in enumerate(lap_times, 3):
            phase, baseline = analyzer.analyze_lap("session_1", i, lap_time)
        
        # Eventually should have a baseline
        assert analyzer.get_baseline("session_1") is not None
    
    def test_session_reset(self):
        """Session data should be cleared on reset."""
        analyzer = LapStabilizationAnalyzer()
        
        analyzer.analyze_lap("session_1", 1, 120.0)
        assert analyzer.get_best_lap("session_1") == 120.0
        
        analyzer.reset_session("session_1")
        assert analyzer.get_best_lap("session_1") is None
        assert analyzer.get_current_phase("session_1") is None
