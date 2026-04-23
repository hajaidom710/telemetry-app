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
        """Get current session info."""
        if not self.is_connected():
            return {}
        
        try:
            # Access session info via dictionary interface
            return self._irsdk['SessionInfo']
        except Exception:
            return {}
    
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
