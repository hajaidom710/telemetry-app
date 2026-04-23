import time


class IRacingTelemetryClient:
    """Connects to iRacing and streams telemetry data."""
    
    TELEMETRY_POLL_INTERVAL = 0.016  # ~60Hz polling
    
    def __init__(self):
        self._irsdk = None
        self._is_connected = False
        self._last_update_num = -1
    
    def connect(self) -> bool:
        """Connect to iRacing SDK."""
        try:
            import irsdk
            self._irsdk = irsdk.iRSDK()
            self._is_connected = self._irsdk.is_initialized
            return self._is_connected
        except Exception:
            return False
    
    def disconnect(self):
        """Disconnect from iRacing."""
        self._is_connected = False
        self._irsdk = None
    
    def is_connected(self) -> bool:
        """Check if connected to iRacing."""
        return self._is_connected and self._irsdk is not None
    
    def get_session_info(self) -> dict:
        """Get current session info."""
        if not self.is_connected():
            return {}
        
        try:
            return self._irsdk.data.session_info
        except Exception:
            return {}
    
    def get_telemetry(self) -> dict:
        """Get current telemetry data."""
        if not self.is_connected():
            return {}
        
        try:
            data = self._irsdk.data
            if data is None:
                return {}
            
            return {
                'throttle': data.throttle,
                'brake': data.brake,
                'steering': data.steering,
                'speed_kmh': data.speed * 3.6,  # Convert m/s to km/h
                'rpm': data.rpm,
                'gear': data.gear,
                'lap': data.lap,
                'lap_time': data.lap_current_lap_time,
                'fuel_level': data.fuel,
                'timestamp': time.time()
            }
        except Exception:
            return {}
