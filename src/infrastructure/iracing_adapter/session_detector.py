from enum import Enum
from threading import Thread
import time
import logging

logger = logging.getLogger(__name__)


class SessionStatus(Enum):
    """Current iRacing session connection status."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


class IRacingSessionDetector:
    """Detects active iRacing sessions in background thread."""
    
    DETECTION_INTERVAL = 1.0  # Check every 1 second
    
    def __init__(self):
        self._status = SessionStatus.DISCONNECTED
        self._detection_thread = None
        self._running = False
        self._on_connected_callback = None
        self._on_disconnected_callback = None
        self._was_connected = False
        self._irsdk = None
    
    def start(self, on_connected=None, on_disconnected=None):
        """Start background detection thread.
        
        Args:
            on_connected: Callback when session detected
            on_disconnected: Callback when session ends
        """
        if self._running:
            logger.debug("Detection already running, skipping start")
            return
        
        self._on_connected_callback = on_connected
        self._on_disconnected_callback = on_disconnected
        self._running = True
        self._detection_thread = Thread(target=self._detection_loop, daemon=True)
        self._detection_thread.start()
        logger.info("iRacing session detector started (checking every %.1fs)", self.DETECTION_INTERVAL)
    
    def stop(self):
        """Stop background detection thread."""
        self._running = False
        if self._detection_thread:
            self._detection_thread.join(timeout=2.0)
        if self._irsdk:
            try:
                self._irsdk.shutdown()
            except Exception:
                pass
            self._irsdk = None
        logger.info("iRacing session detector stopped")
    
    def get_status(self) -> SessionStatus:
        """Get current connection status."""
        return self._status
    
    def _detection_loop(self):
        """Background detection loop - runs every DETECTION_INTERVAL."""
        while self._running:
            try:
                is_connected = self._is_iracing_running()
                
                # Check for state transition
                if is_connected and not self._was_connected:
                    self._status = SessionStatus.CONNECTED
                    self._was_connected = True
                    logger.info("✓ iRacing session CONNECTED")
                    if self._on_connected_callback:
                        self._on_connected_callback()
                
                elif not is_connected and self._was_connected:
                    self._status = SessionStatus.DISCONNECTED
                    self._was_connected = False
                    logger.info("✗ iRacing session DISCONNECTED")
                    if self._on_disconnected_callback:
                        self._on_disconnected_callback()
                
                elif not is_connected:
                    self._status = SessionStatus.DISCONNECTED
                    logger.debug("Waiting for iRacing session...")
                
            except Exception as e:
                self._status = SessionStatus.ERROR
                logger.exception("Error in detection loop: %s", str(e))
            
            time.sleep(self.DETECTION_INTERVAL)
    
    def _is_iracing_running(self) -> bool:
        """Check if iRacing process is running."""
        try:
            import irsdk
            
            # Initialize iRSDK if not already done
            if self._irsdk is None:
                logger.debug("Initializing iRSDK connection...")
                self._irsdk = irsdk.IRSDK()
                if not self._irsdk.startup():
                    logger.debug("iRSDK startup failed - iRacing may not be running")
                    self._irsdk = None
                    return False
                logger.debug("iRSDK initialized successfully")
            
            # Check if connected (property check with proper iRacing state)
            is_ready = self._irsdk.is_initialized and self._irsdk.is_connected
            if is_ready:
                logger.debug("iRacing ready (initialized=%s, connected=%s)", 
                           self._irsdk.is_initialized, self._irsdk.is_connected)
            return is_ready
        except Exception as e:
            logger.debug("Exception checking iRacing: %s", str(e))
            if self._irsdk:
                try:
                    self._irsdk.shutdown()
                except Exception:
                    pass
                self._irsdk = None
            return False
