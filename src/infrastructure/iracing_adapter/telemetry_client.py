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
            logger.debug("Session info: not connected")
            return {}
        
        try:
            # Helper to safely get telemetry variables (NOT SessionInfo keys)
            def safe_get_telem(key: str, default=0):
                """Safely get a telemetry variable without triggering YAML parse."""
                try:
                    # Direct access to telemetry - faster, no YAML parsing
                    return self._irsdk[key]
                except (KeyError, TypeError):
                    return default
            
            # Get base info from telemetry (always available, no YAML parsing needed)
            info = {
                'track_name': '---',
                'car_name': '---',
                'session_type': 'Unknown',
                'laps_completed': int(safe_get_telem('Lap', 0))
            }
            logger.debug("Session info: base info initialized, laps=%d", info['laps_completed'])
            
            # Try to get SessionInfo only if really needed (expensive YAML parse)
            try:
                # This will trigger YAML parsing - only do it once
                session_data = self._irsdk['SessionInfo']
                logger.debug("Session info: SessionInfo retrieved")
                
                if not isinstance(session_data, dict):
                    logger.debug("Session info: SessionInfo is not a dict")
                    return info
                
                # Extract session type from Sessions array if available
                sessions = session_data.get('Sessions')
                if isinstance(sessions, (list, tuple)) and len(sessions) > 0:
                    current_session = sessions[0]
                    if isinstance(current_session, dict):
                        session_type = current_session.get('SessionType')
                        if session_type:
                            info['session_type'] = str(session_type)
                            logger.debug("Session info: SessionType=%s", session_type)
                
                # Try to extract track info
                weekend_info = session_data.get('WeekendInfo')
                if isinstance(weekend_info, dict):
                    track = weekend_info.get('TrackName')
                    if track:
                        info['track_name'] = str(track).split('\\')[-1]
                        logger.debug("Session info: Track=%s", track)
                
                # Try to extract driver/car info
                driver_info = session_data.get('DriverInfo')
                if isinstance(driver_info, dict):
                    car_name = driver_info.get('DriverCarName')
                    if car_name:
                        info['car_name'] = str(car_name).split('\\')[-1]
                        logger.debug("Session info: Car=%s", car_name)
            
            except Exception as e:
                # SessionInfo parsing failed - continue with defaults
                logger.debug("Session info: SessionInfo unavailable: %s", str(e))
            
            logger.debug("Session info: Final - track=%s, car=%s, type=%s, laps=%d",
                       info['track_name'], info['car_name'], info['session_type'], info['laps_completed'])
            return info
            
        except Exception as e:
            logger.debug("Session info: Error: %s", str(e))
            return {
                'track_name': '---',
                'car_name': '---',
                'session_type': 'Unknown',
                'laps_completed': 0
            }
    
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
        """Get current telemetry data using iRSDK dict interface.
        
        Returns:
            Dict with telemetry values, or empty dict if not connected
        """
        if not self.is_connected():
            logger.debug("Telemetry: Not connected to iRacing")
            return {}
        
        try:
            # Log the raw iRSDK object for debugging
            logger.debug(f"Telemetry: iRSDK object type = {type(self._irsdk)}")
            logger.debug(f"Telemetry: iRSDK object = {self._irsdk}")
            
            # Safely get each variable with fallback to 0/None
            # IMPORTANT: Do NOT use 'in' operator - it triggers expensive YAML parsing!
            def safe_get(key: str, default: float = 0.0, converter=None):
                """Safely get a value from iRSDK without checking 'in' first."""
                try:
                    value = self._irsdk[key]
                    logger.debug(f"Telemetry: ir['{key}'] = {value} (raw type: {type(value).__name__})")
                    if converter:
                        result = converter(value)
                        logger.debug(f"Telemetry: ir['{key}'] converted to {result}")
                        return result
                    converted = float(value) if value is not None else default
                    logger.debug(f"Telemetry: ir['{key}'] float value = {converted}")
                    return converted
                except KeyError as e:
                    logger.warning(f"Telemetry: ir['{key}'] - KeyError (not available in iRSDK)")
                    return default
                except TypeError as e:
                    logger.warning(f"Telemetry: ir['{key}'] - TypeError: {e}")
                    return default
                except ValueError as e:
                    logger.warning(f"Telemetry: ir['{key}'] - ValueError: {e}")
                    return default
                except Exception as e:
                    logger.error(f"Telemetry: ir['{key}'] - Unexpected error {type(e).__name__}: {e}")
                    return default
            
            logger.debug("Telemetry: Starting to fetch variables...")
            
            # Get all telemetry values directly
            throttle = safe_get('Throttle', 0.0)
            brake = safe_get('Brake', 0.0)
            steering_raw = safe_get('SteeringWheelAngle', 0.0)
            speed_ms = safe_get('Speed', 0.0)  # m/s
            logger.info(f"Telemetry: Speed raw value = {speed_ms} m/s")
            
            rpm = safe_get('RPM', 0.0)
            gear = safe_get('Gear', 0, int)
            lap = safe_get('Lap', 0, int)
            lap_time = safe_get('LapCurrentLapTime', -1.0)
            fuel = safe_get('FuelLevel', 0.0)
            
            # Normalize values to expected ranges
            throttle = max(0, min(1, throttle))
            brake = max(0, min(1, brake))
            steering = max(-1, min(1, steering_raw / 450.0))
            speed_kmh = speed_ms * 3.6  # Convert m/s to km/h
            
            logger.info(f"Telemetry: Speed = {speed_kmh:.1f} km/h (from {speed_ms} m/s)")
            logger.info(f"Telemetry: RPM = {rpm:.0f}, Gear = {int(gear)}, Fuel = {fuel:.2f}L")
            
            telemetry = {
                'throttle': throttle,
                'brake': brake,
                'steering': steering,
                'speed_kmh': speed_kmh,
                'rpm': rpm,
                'gear': int(gear),
                'lap': int(lap),
                'lap_time': lap_time,
                'fuel_level': fuel,
                'timestamp': time.time()
            }
            
            logger.debug("Telemetry: Full snapshot - throttle=%.1f%%, brake=%.1f%%, speed=%.1f km/h, rpm=%.0f, gear=%d, fuel=%.2f",
                        throttle*100, brake*100, speed_kmh, rpm, int(gear), fuel)
            
            return telemetry
            
        except Exception as e:
            logger.exception("Telemetry: Critical error reading telemetry: %s", str(e))
            return {}
