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
            Dict with keys: track_name, car_name, session_type, laps_completed, driver_name
        """
        if not self.is_connected():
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
                'driver_name': '---',
                'session_type': 'Unknown',
                'laps_completed': int(safe_get_telem('Lap', 0))
            }
            
            # Try to get SessionInfo only if really needed (expensive YAML parse)
            try:
                # This will trigger YAML parsing - only do it once
                session_data = self._irsdk['SessionInfo']
                
                if not isinstance(session_data, dict):
                    return info
                
                # Extract session type from Sessions array if available
                sessions = session_data.get('Sessions')
                if isinstance(sessions, (list, tuple)) and len(sessions) > 0:
                    current_session = sessions[0]
                    if isinstance(current_session, dict):
                        session_type = current_session.get('SessionType')
                        if session_type:
                            info['session_type'] = str(session_type)
                
                # Try to extract track info from WeekendInfo
                weekend_info = session_data.get('WeekendInfo')
                if isinstance(weekend_info, dict):
                    track = weekend_info.get('TrackName')
                    if track:
                        # Clean up path separators
                        track_clean = str(track).replace('\\', '/').split('/')[-1].strip()
                        if track_clean:
                            info['track_name'] = track_clean
                
                # Try to extract driver/car info from DriverInfo
                driver_info = session_data.get('DriverInfo')
                if isinstance(driver_info, dict):
                    # Car name
                    car_name = driver_info.get('DriverCarName')
                    if car_name:
                        car_clean = str(car_name).replace('\\', '/').split('/')[-1].strip()
                        if car_clean:
                            info['car_name'] = car_clean
                    
                    # Driver name
                    driver_name = driver_info.get('DriverUserName')
                    if driver_name:
                        driver_clean = str(driver_name).strip()
                        if driver_clean:
                            info['driver_name'] = driver_clean
            
            except Exception:
                # SessionInfo parsing failed - continue with defaults
                pass
            
            return info
            
        except Exception:
            return {
                'track_name': '---',
                'car_name': '---',
                'driver_name': '---',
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
        """Get current telemetry data including damage and tire info."""
        if not self.is_connected():
            return {}
        
        try:
            def safe_get(key: str, default: float = 0.0, converter=None):
                """Safely get a value from iRSDK without checking 'in' first."""
                try:
                    value = self._irsdk[key]
                    if converter:
                        return converter(value)
                    return float(value) if value is not None else default
                except (KeyError, TypeError, ValueError):
                    return default
                except Exception:
                    return default
            
            # EXISTING TELEMETRY
            throttle = safe_get('Throttle', 0.0)
            brake = safe_get('Brake', 0.0)
            brake_bias = safe_get('BrakeBias', 0.5)  # 0.0 to 1.0
            steering_raw = safe_get('SteeringWheelAngle', 0.0)
            speed_ms = safe_get('Speed', 0.0)  # m/s
            rpm = safe_get('RPM', 0.0)
            gear = safe_get('Gear', 0, int)
            lap = safe_get('Lap', 0, int)
            lap_time = safe_get('LapCurrentLapTime', -1.0)
            fuel = safe_get('FuelLevel', 0.0)
            
            throttle = max(0, min(1, throttle))
            brake = max(0, min(1, brake))
            brake_bias = max(0, min(1, brake_bias))  # Normalize to 0-1
            steering = max(-1, min(1, steering_raw / 450.0))
            speed_kmh = speed_ms * 3.6
            
            # NEW: DAMAGE DATA
            damage = {
                'front_wing': max(0, min(100, safe_get('FrontWingDamage', 0.0))),
                'rear_wing': max(0, min(100, safe_get('RearWingDamage', 0.0))),
                'body': max(0, min(100, safe_get('BodyDamage', 0.0))),
                'suspension': max(0, min(100, safe_get('SuspensionDamage', 0.0))),
                'engine': max(0, min(100, safe_get('EngineDamage', 0.0))),
                'gearbox': max(0, min(100, safe_get('GearboxDamage', 0.0)))
            }
            
            # NEW: TIRE DATA
            tire_data = {
                'FL': {
                    'wear': max(0, min(100, safe_get('TireWear_FL', 0.0))),
                    'temp': max(0, safe_get('TireTemp_FL', 0.0))
                },
                'FR': {
                    'wear': max(0, min(100, safe_get('TireWear_FR', 0.0))),
                    'temp': max(0, safe_get('TireTemp_FR', 0.0))
                },
                'RL': {
                    'wear': max(0, min(100, safe_get('TireWear_RL', 0.0))),
                    'temp': max(0, safe_get('TireTemp_RL', 0.0))
                },
                'RR': {
                    'wear': max(0, min(100, safe_get('TireWear_RR', 0.0))),
                    'temp': max(0, safe_get('TireTemp_RR', 0.0))
                }
            }
            
            # BUILD COMPLETE TELEMETRY
            telemetry = {
                'throttle': throttle,
                'brake': brake,
                'brake_bias': brake_bias,
                'steering': steering,
                'speed_kmh': speed_kmh,
                'rpm': rpm,
                'gear': int(gear),
                'lap': int(lap),
                'lap_time': lap_time,
                'fuel_level': fuel,
                'timestamp': time.time(),
                'damage': damage,
                'tire_data': tire_data
            }
            
            return telemetry
            
        except Exception as e:
            logger.exception("Telemetry: Critical error reading telemetry: %s", str(e))
            return {}
