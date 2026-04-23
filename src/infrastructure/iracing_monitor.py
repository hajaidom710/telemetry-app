"""High-level orchestrator for iRacing session monitoring and telemetry streaming."""

import logging
from src.infrastructure.iracing_adapter import (
    IRacingSessionDetector,
    IRacingTelemetryClient,
    TelemetryConverter,
    SessionStatus,
)

logger = logging.getLogger(__name__)


class IRacingSessionMonitor:
    """Orchestrates session detection and telemetry streaming."""
    
    def __init__(self):
        """Initialize the session monitor."""
        logger.debug("Initializing IRacingSessionMonitor")
        self._detector = IRacingSessionDetector()
        self._telemetry_client = IRacingTelemetryClient()
        self._converter = TelemetryConverter()
        self._is_running = False
        self._on_connected_callback = None
        self._on_disconnected_callback = None
    
    def start(self, on_connected=None, on_disconnected=None):
        """Start monitoring for iRacing sessions.
        
        Args:
            on_connected: Callback when session connects
            on_disconnected: Callback when session disconnects
        """
        if self._is_running:
            logger.debug("Monitor already running")
            return
        
        self._is_running = True
        self._on_connected_callback = on_connected
        self._on_disconnected_callback = on_disconnected
        
        logger.info("Starting iRacing session monitor...")
        # Start detector with internal callbacks
        self._detector.start(
            on_connected=self._on_session_connected,
            on_disconnected=self._on_session_disconnected
        )
    
    def stop(self):
        """Stop monitoring and disconnect from iRacing."""
        if not self._is_running:
            return
        
        self._is_running = False
        logger.info("Stopping iRacing session monitor")
        self._detector.stop()
        self._telemetry_client.disconnect()
    
    def get_status(self) -> str:
        """Get human-readable status message."""
        status = self._detector.get_status()
        
        status_messages = {
            SessionStatus.DISCONNECTED: "⏸️  No active session",
            SessionStatus.CONNECTING: "🔄 Connecting to iRacing...",
            SessionStatus.CONNECTED: "🟢 Connected to iRacing",
            SessionStatus.ERROR: "❌ Error connecting to iRacing",
        }
        
        return status_messages.get(status, "❓ Unknown status")
    
    def get_telemetry(self) -> dict:
        """Get current telemetry data if connected.
        
        Returns:
            Telemetry dict or empty dict if not connected
        """
        if not self._telemetry_client.is_connected():
            return {}
        
        return self._telemetry_client.get_telemetry()
    
    def get_session_info(self) -> dict:
        """Get current session info if connected."""
        if not self._telemetry_client.is_connected():
            return {}
        
        return self._telemetry_client.get_session_info()
    
    def _on_session_connected(self):
        """Internal callback when session is detected."""
        logger.info("Session detected - connecting telemetry client")
        # Connect telemetry client
        self._telemetry_client.connect()
        
        # Call user callback if provided
        if self._on_connected_callback:
            self._on_connected_callback()
    
    def _on_session_disconnected(self):
        """Internal callback when session ends."""
        logger.info("Session ended - disconnecting telemetry")
        # Disconnect telemetry client
        self._telemetry_client.disconnect()
        
        # Call user callback if provided
        if self._on_disconnected_callback:
            self._on_disconnected_callback()
