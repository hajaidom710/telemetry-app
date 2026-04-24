"""
Test to verify that dashboard updates WITHOUT scrolling.
Run this and watch the screen - it should NOT scroll, only update values in place.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ui import LiveRacingDashboard
from rich.console import Console
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_no_scroll():
    """Test that dashboard updates without scrolling."""
    console = Console()
    dashboard = LiveRacingDashboard(console)
    
    # Start dashboard with FIXED structure
    logger.info("Starting dashboard with FIXED structure...")
    dashboard.start()
    
    # Simulate session info
    session_info = {
        'track_name': 'Laguna Seca',
        'car_name': 'Porsche 911 GT3',
        'session_type': 'Practice',
        'laps_completed': 0
    }
    dashboard.update_session_info(session_info)
    dashboard.refresh()
    
    logger.info("Dashboard structure is FIXED. Now updating values only...")
    logger.info("Watch the screen - NO SCROLLING should occur\n")
    time.sleep(2)
    
    # Simulate lap completion and telemetry updates
    # KEY: Each iteration updates data then calls refresh() ONCE
    for iteration in range(20):
        # Simulate telemetry update
        telemetry = {
            'speed_kmh': 50 + (iteration * 5) % 150,
            'rpm': 4000 + (iteration * 200) % 2000,
            'gear': ((iteration // 2) % 5) + 1,
            'throttle': (iteration % 100) / 100.0,
            'brake': max(0, (50 - (iteration % 50)) / 100.0),
            'lap_time': 45 + (iteration % 30),
            'fuel_level': 15.99 - (iteration * 0.01)
        }
        
        # Update data
        dashboard.update_telemetry(telemetry)
        
        # Simulate lap completion every 5 iterations
        if iteration > 0 and iteration % 5 == 0:
            lap_num = iteration // 5
            session_info['laps_completed'] = lap_num
            dashboard.update_session_info(session_info)
            dashboard.add_lap(lap_num, 120 - (lap_num * 0.5))
        
        # CRITICAL: Call refresh() ONLY ONCE per iteration
        # This updates ALL sections at once without scrolling
        dashboard.refresh()
        
        time.sleep(0.5)  # 2Hz display rate
    
    logger.info("\nTest completed - Dashboard should have updated smoothly WITHOUT scrolling")
    logger.info("If you saw scroll, there's still an issue")
    logger.info("If screen stayed fixed and only values changed, it's working!\n")
    
    # Cleanup
    dashboard.stop()
    logger.info("Dashboard stopped")

if __name__ == '__main__':
    test_no_scroll()
