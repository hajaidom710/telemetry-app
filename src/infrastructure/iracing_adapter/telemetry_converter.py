"""Convert iRacing SDK data to domain models."""

from src.shared.models import TelemetrySample, Lap


class TelemetryConverter:
    """Converts iRacing telemetry data to domain models."""
    
    @staticmethod
    def telemetry_to_sample(telemetry_data: dict) -> TelemetrySample:
        """Convert iRacing telemetry dict to TelemetrySample model.
        
        Args:
            telemetry_data: Dict with keys like throttle, brake, steering, etc.
        
        Returns:
            TelemetrySample instance
        """
        # Normalize steering from iRacing units to [-1, 1] range
        # iRacing steering: -450 to +450 radians/some_unit
        steering_normalized = max(-1.0, min(1.0, telemetry_data.get('steering', 0) / 450.0))
        
        return TelemetrySample(
            timestamp=telemetry_data.get('timestamp'),
            throttle=max(0, min(1, telemetry_data.get('throttle', 0))),
            brake=max(0, min(1, telemetry_data.get('brake', 0))),
            steering=steering_normalized,
            speed_kmh=telemetry_data.get('speed_kmh', 0),
            rpm=telemetry_data.get('rpm', 0),
            gear=telemetry_data.get('gear', 0),
            fuel_level=telemetry_data.get('fuel_level', 0)
        )
    
    @staticmethod
    def telemetry_to_lap(
        lap_number: int,
        lap_time_seconds: float,
        session_id: str
    ) -> Lap:
        """Convert iRacing lap data to Lap model.
        
        Args:
            lap_number: Current lap number
            lap_time_seconds: Lap time in seconds
            session_id: Unique session identifier
        
        Returns:
            Lap instance
        """
        return Lap(
            session_id=session_id,
            lap_number=lap_number,
            lap_time=lap_time_seconds,
            timestamp_start=None  # Would be set from telemetry start
        )
