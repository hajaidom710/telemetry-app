import time
import logging

logger = logging.getLogger(__name__)


class IRacingTelemetryClient:
    """Connects to iRacing and streams telemetry data."""
    
    TELEMETRY_POLL_INTERVAL = 0.016  # ~60Hz polling
    
    def __init__(self):
        self._irsdk = None
    
    def connect(self) -> bool:
        """Connect to iRacing SDK via startup()."""
        try:
            import irsdk
            
            logger.info("Attempting to connect to iRacing telemetry...")
            self._irsdk = irsdk.IRSDK()
            # startup() is required to initialize connection
            if not self._irsdk.startup():
                logger.warning("iRSDK startup failed - iRacing may not be running")
                self._irsdk = None
                return False
            
            is_ready = self._irsdk.is_initialized and self._irsdk.is_connected
            if is_ready:
                logger.info("✓ Telemetry connection successful")
            else:
                logger.warning("iRSDK initialized but not connected")
            return is_ready
        except Exception as e:
            logger.error("Failed to connect to telemetry: %s", str(e))
            self._irsdk = None
            return False
    
    def disconnect(self):
        """Disconnect from iRacing."""
        if self._irsdk:
            try:
                self._irsdk.shutdown()
                logger.info("Telemetry disconnected")
            except Exception as e:
                logger.debug("Error during telemetry shutdown: %s", str(e))
            self._irsdk = None
    
    def is_connected(self) -> bool:
        """Check if connected to iRacing."""
        if self._irsdk is None:
            return False
        return self._irsdk.is_initialized and self._irsdk.is_connected
    
    def get_session_info(self) -> dict:
        """Get current session info in a friendly format.
        
        Returns:
            Dict with keys: track_name, car_name, session_type, laps_completed
        """
        if not self.is_connected():
            return {}
        
        try:
            # Get session info from iRSDK
            session_data = self._irsdk['SessionInfo']
            
            # Extract relevant fields safely
            track_name = self._safe_get_nested(session_data, ['WeekendInfo', 'TrackName'], 'Unknown Track')
            car_name = self._safe_get_nested(session_data, ['DriverInfo', 'Drivers', 0, 'CarPath'], 'Unknown Car')
            session_type = self._safe_get_nested(session_data, ['Session', 0, 'SessionType'], 'Unknown')
            
            # Get number of laps completed (from telemetry)
            lap_num = self._irsdk['Lap'] if 'Lap' in self._irsdk else 0
            
            return {
                'track_name': track_name.split('\\')[-1] if '\\' in str(track_name) else str(track_name),
                'car_name': car_name.split('\\')[-1] if '\\' in str(car_name) else str(car_name),
                'session_type': str(session_type),
                'laps_completed': int(lap_num)
            }
        except (KeyError, TypeError, IndexError):
            # Return empty dict if unable to extract - dashboard handles gracefully
            return {}
    
    @staticmethod
    def _safe_get_nested(data: dict, keys: list, default='---'):
        """Safely get nested dictionary value.
        
        Args:
            data: Dictionary to search
            keys: List of keys to traverse (can include integers for list access)
            default: Default value if key not found
        
        Returns:
            Value at path or default
        """
        current = data
        try:
            for key in keys:
                if isinstance(current, dict):
                    current = current[key]
                elif isinstance(current, (list, tuple)):
                    current = current[int(key)]
                else:
                    return default
            return current
        except (KeyError, TypeError, IndexError, ValueError):
            return default
    
    def get_telemetry(self) -> dict:
        """Get current telemetry data using iRSDK dict interface."""
        if not self.is_connected():
            return {}
        
        try:
            # iRSDK uses dictionary interface: self._irsdk['VariableName']
            return {
                'throttle': max(0, min(1, self._irsdk['Throttle'])),
                'brake': max(0, min(1, self._irsdk['Brake'])),
                'steering': max(-1, min(1, self._irsdk['SteeringWheelAngle'] / 450.0)),
                'speed_kmh': self._irsdk['Speed'] * 3.6,  # Convert m/s to km/h
                'rpm': self._irsdk['RPM'],
                'gear': self._irsdk['Gear'],
                'lap': self._irsdk['Lap'],
                'lap_time': self._irsdk['LapCurrentLapTime'],
                'fuel_level': self._irsdk['FuelLevel'],
                'timestamp': time.time()
            }
        except (KeyError, TypeError, AttributeError) as e:
            # Variables not available - session may not be active
            logger.debug("Telemetry data unavailable: %s", str(e))
            return {}
