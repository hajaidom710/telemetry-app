#!/usr/bin/env python3
"""
Validation script to check available iRacing SDK variables.
This helps diagnose data extraction issues.
"""

import time
import sys
from typing import Any


def validate_iracing_connection():
    """Test iRacing SDK connection and list available variables."""
    try:
        import irsdk
        print("\n✓ irsdk module imported successfully")
    except ImportError as e:
        print(f"\n✗ Failed to import irsdk: {e}")
        sys.exit(1)
    
    # Initialize SDK
    try:
        ir = irsdk.IRSDK()
        print("✓ IRSDK instance created")
    except Exception as e:
        print(f"✗ Failed to create IRSDK instance: {e}")
        sys.exit(1)
    
    # Startup
    try:
        if not ir.startup():
            print("✗ iRSDK startup failed - is iRacing running?")
            return
        print("✓ iRSDK startup successful")
    except Exception as e:
        print(f"✗ Startup error: {e}")
        return
    
    # Check connection status
    print(f"\nConnection Status:")
    print(f"  is_initialized: {ir.is_initialized}")
    print(f"  is_connected: {ir.is_connected}")
    
    if not (ir.is_initialized and ir.is_connected):
        print("\n✗ Not connected to active iRacing session")
        return
    
    print("\n✓ Connected to active iRacing session\n")
    
    # List all available variables
    print("=" * 60)
    print("AVAILABLE VARIABLES AND VALUES")
    print("=" * 60)
    
    # Key variables we care about
    key_vars = [
        # Telemetry
        'Throttle', 'Brake', 'SteeringWheelAngle', 'Speed', 'RPM', 'Gear',
        'Lap', 'LapCurrentLapTime', 'FuelLevel',
        # Session info
        'SessionNum', 'SessionTime', 'SessionState',
        # Car info
        'PlayerCarIdx',
        # Track surface
        'IsOnTrack', 'OnPitRoad',
        # Lap times
        'LapBestLapTime', 'LapLastLapTime',
        # Position
        'LapDistPct',
    ]
    
    print("\n[TELEMETRY - CURRENT VALUES]")
    for var in key_vars:
        try:
            value = ir[var]
            # Format value nicely
            if isinstance(value, float):
                display_value = f"{value:.3f}"
            else:
                display_value = str(value)
            print(f"  {var:30} = {display_value}")
        except KeyError:
            print(f"  {var:30} = [NOT AVAILABLE]")
        except Exception as e:
            print(f"  {var:30} = [ERROR: {str(e)[:30]}]")
    
    # Try to get SessionInfo (nested structure)
    print("\n[SESSION INFO - STRUCTURE]")
    try:
        session_info = ir['SessionInfo']
        if isinstance(session_info, dict):
            print(f"  SessionInfo type: dict")
            print(f"  SessionInfo keys: {list(session_info.keys())}")
            
            # Explore structure
            def explore_dict(d: dict, prefix: str = "  ", max_depth: int = 3, current_depth: int = 0):
                """Recursively explore dictionary structure."""
                if current_depth >= max_depth:
                    return
                for key, value in list(d.items())[:10]:  # Show first 10 items
                    if isinstance(value, dict):
                        print(f"{prefix}{key}: [dict with {len(value)} keys]")
                        explore_dict(value, prefix + "  ", max_depth, current_depth + 1)
                    elif isinstance(value, (list, tuple)):
                        print(f"{prefix}{key}: [list with {len(value)} items]")
                        if value and current_depth < max_depth - 1:
                            if isinstance(value[0], dict):
                                explore_dict(value[0], prefix + "  ", max_depth, current_depth + 1)
                    else:
                        print(f"{prefix}{key}: {type(value).__name__}")
            
            print("\n  Structure:")
            explore_dict(session_info)
            
            # Try to find track name by exploring
            print("\n  Track Name search:")
            if 'WeekendInfo' in session_info:
                weekend = session_info['WeekendInfo']
                if isinstance(weekend, dict) and 'TrackName' in weekend:
                    print(f"    Found: {weekend['TrackName']}")
                else:
                    print(f"    WeekendInfo keys: {list(weekend.keys()) if isinstance(weekend, dict) else type(weekend)}")
            else:
                print(f"    WeekendInfo not found")
                
        else:
            print(f"  SessionInfo type: {type(session_info).__name__}")
    except Exception as e:
        print(f"  SessionInfo: [ERROR: {str(e)[:50]}]")
    
    # Show all available keys
    print("\n[ALL AVAILABLE VARIABLES]")
    try:
        all_vars = list(ir._irdll_dict.keys())
        print(f"Total variables: {len(all_vars)}")
        print(f"Sample (first 20): {all_vars[:20]}")
        print(f"\nFull list:\n{', '.join(sorted(all_vars))}")
    except Exception as e:
        # If that doesn't work, try to get dict keys
        try:
            all_vars = list(ir.keys())
            print(f"Total variables: {len(all_vars)}")
            print(f"Sample (first 20): {all_vars[:20]}")
        except Exception as e2:
            print(f"Could not enumerate variables: {e2}")
    
    print("\n" + "=" * 60)
    print("NOTES:")
    print("- Throttle, Brake: 0.0 to 1.0 (percentage)")
    print("- SteeringWheelAngle: in radians (divide by ~450 to normalize)")
    print("- Speed: in m/s (multiply by 3.6 for km/h)")
    print("- RPM: engine revolutions per minute")
    print("- Gear: -1=R, 0=N, 1+=gear number")
    print("- FuelLevel: in liters")
    print("- LapCurrentLapTime: can be negative if not started")
    print("=" * 60)
    
    # Keep connection open a bit to verify live updates
    print("\nMonitoring for 3 seconds...")
    initial_speed = ir['Speed']
    time.sleep(3)
    final_speed = ir['Speed']
    
    if initial_speed != final_speed:
        print(f"✓ Live updates confirmed (Speed changed: {initial_speed:.1f} → {final_speed:.1f} m/s)")
    else:
        print(f"⚠ Speed unchanged during 3 sec (may be stationary or data not updating)")
    
    # Cleanup
    try:
        ir.shutdown()
        print("✓ iRSDK shutdown complete\n")
    except Exception as e:
        print(f"⚠ Shutdown error: {e}\n")


if __name__ == "__main__":
    validate_iracing_connection()
