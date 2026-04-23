"""Quick test of the new dashboard layout without requiring iRacing."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ui import LiveRacingDashboard
from rich.console import Console
import time

def test_dashboard():
    """Test the dashboard layout with sample data."""
    console = Console()
    dashboard = LiveRacingDashboard(console)
    
    # Start dashboard
    dashboard.start()
    
    # Simulate data updates
    session_info = {
        'track_name': 'Laguna Seca',
        'car_name': 'Porsche 911 GT3',
        'session_type': 'Practice',
        'laps_completed': 5
    }
    
    # Add some sample laps
    dashboard.add_lap(1, 120.523)
    dashboard.add_lap(2, 119.847, "warm-up")
    dashboard.add_lap(3, 118.234, "improving")
    dashboard.add_lap(4, 117.912, "improving")
    dashboard.add_lap(5, 118.456)
    
    dashboard.update_session_info(session_info)
    
    # Simulate telemetry updates
    print("\n[INFO] Testing dashboard with sample telemetry (12 seconds)...")
    print("[INFO] You should see the dashboard update smoothly without structural changes\n")
    
    for i in range(24):  # 12 seconds at 2Hz
        telemetry = {
            'speed_kmh': 80 + (i * 2) % 60,
            'rpm': 4500 + (i * 100) % 1500,
            'gear': ((i // 3) % 5) + 1,
            'throttle': (i % 100) / 100.0,
            'brake': max(0, (50 - (i % 50)) / 100.0),
            'lap_time': 45 + (i % 30),
            'fuel_level': 15.99 - (i * 0.01)
        }
        
        dashboard.update_telemetry(telemetry)
        time.sleep(0.5)
    
    # Stop dashboard
    dashboard.stop()
    console.print("\n[green]✓ Dashboard test completed[/green]")
    console.print("[info]The dashboard structure remained fixed while values updated[/info]")

if __name__ == '__main__':
    test_dashboard()
