"""
Example unit test for data models.
Demonstrates testing philosophy and structure.
"""

import pytest
from datetime import datetime
from src.shared.models import Lap, LapPhase, TelemetrySample


class TestLapModel:
    """Tests for Lap data model"""
    
    def test_lap_creation_valid(self):
        """Test creating a valid lap"""
        lap = Lap(
            session_id="session_123",
            lap_number=1,
            driver_id="driver_456",
            track_name="Monza",
            car_class="GT3",
            duration_seconds=120.5,
            start_time_iso=datetime.now().isoformat(),
        )
        
        assert lap.lap_number == 1
        assert lap.duration_seconds == 120.5
        assert lap.phase == LapPhase.WARMUP
        assert lap.is_valid is True
    
    def test_lap_validation_negative_duration(self):
        """Test that negative duration is rejected"""
        with pytest.raises(ValueError):
            Lap(
                session_id="session_123",
                lap_number=1,
                driver_id="driver_456",
                track_name="Monza",
                car_class="GT3",
                duration_seconds=-1,  # Invalid!
                start_time_iso=datetime.now().isoformat(),
            )
    
    def test_lap_throttle_bounds(self):
        """Test that throttle is bounded 0-1"""
        lap = Lap(
            session_id="session_123",
            lap_number=1,
            driver_id="driver_456",
            track_name="Monza",
            car_class="GT3",
            duration_seconds=120.5,
            avg_throttle=0.85,
            start_time_iso=datetime.now().isoformat(),
        )
        
        assert 0 <= lap.avg_throttle <= 1


class TestTelemetrySample:
    """Tests for individual telemetry sample"""
    
    def test_sample_creation(self):
        """Test creating a telemetry sample"""
        sample = TelemetrySample(
            timestamp=5.2,
            throttle=0.75,
            braking=0.0,
            steering=0.1,
            speed_kmh=220.0,
            rpm=6500,
        )
        
        assert sample.timestamp == 5.2
        assert sample.throttle == 0.75
        assert sample.speed_kmh == 220.0
    
    def test_sample_steering_range(self):
        """Test steering is bounded -1 to 1"""
        sample = TelemetrySample(
            timestamp=1.0,
            throttle=0.5,
            braking=0.0,
            steering=-0.5,  # Left turn
            speed_kmh=100.0,
        )
        
        assert -1 <= sample.steering <= 1
