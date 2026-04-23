from enum import Enum
from threading import Thread
import time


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
            return
        
        self._on_connected_callback = on_connected
        self._on_disconnected_callback = on_disconnected
        self._running = True
        self._detection_thread = Thread(target=self._detection_loop, daemon=True)
        self._detection_thread.start()
    
    def stop(self):
        """Stop background detection thread."""
        self._running = False
        if self._detection_thread:
            self._detection_thread.join(timeout=2.0)
        if self._irsdk:
            self._irsdk.shutdown()
            self._irsdk = None
    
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
                    if self._on_connected_callback:
                        self._on_connected_callback()
                
                elif not is_connected and self._was_connected:
                    self._status = SessionStatus.DISCONNECTED
                    self._was_connected = False
                    if self._on_disconnected_callback:
                        self._on_disconnected_callback()
                
                elif not is_connected:
                    self._status = SessionStatus.DISCONNECTED
                
            except Exception as e:
                self._status = SessionStatus.ERROR
            
            time.sleep(self.DETECTION_INTERVAL)
    
    def _is_iracing_running(self) -> bool:
        """Check if iRacing process is running."""
        try:
            import irsdk
            
            # Initialize iRSDK if not already done
            if self._irsdk is None:
                self._irsdk = irsdk.IRSDK()
                if not self._irsdk.startup():
                    self._irsdk = None
                    return False
            
            # Check if connected (property check with proper iRacing state)
            return self._irsdk.is_initialized and self._irsdk.is_connected
        except Exception:
            if self._irsdk:
                try:
                    self._irsdk.shutdown()
                except Exception:
                    pass
                self._irsdk = None
            return False
