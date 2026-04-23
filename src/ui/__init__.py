"""
Terminal UI layer using Rich.

Responsible for:
- Rendering telemetry data to terminal
- Displaying real-time metrics
- User interaction and input handling
- Formatting output for readability
"""

from .live_dashboard import LiveRacingDashboard

__all__ = ["LiveRacingDashboard"]
