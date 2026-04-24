#!/usr/bin/env python3
"""
Test the improved telemetry client methods.
"""

import sys
import json
import time


def test_telemetry_client():
    """Test the IRacingTelemetryClient with live iRacing data."""
    
    # Import the client
    try:
        from src.infrastructure.iracing_adapter.telemetry_client import IRacingTelemetryClient
        print("✓ IRacingTelemetryClient imported")
    except ImportError as e:
        print(f"✗ Failed to import: {e}")
        sys.exit(1)
    
    # Create client and connect
    client = IRacingTelemetryClient()
    
    print("\nConnecting to iRacing...")
    if not client.connect():
        print("✗ Failed to connect to iRacing")
        print("  Make sure iRacing is running with an active session")
        sys.exit(1)
    
    print("✓ Connected to iRacing\n")
    
    # Get data multiple times to verify live updates
    print("=" * 70)
    print("TELEMETRY DATA (5 samples, 1 second apart)")
    print("=" * 70)
    
    for sample in range(5):
        telemetry = client.get_telemetry()
        
        if not telemetry:
            print(f"Sample {sample+1}: [NO DATA]")
            continue
        
        print(f"\nSample {sample+1}:")
        print(f"  Speed:     {telemetry.get('speed_kmh', 0):7.1f} km/h")
        print(f"  RPM:       {telemetry.get('rpm', 0):7.0f}")
        print(f"  Gear:      {telemetry.get('gear', 0)}")
        print(f"  Throttle:  {telemetry.get('throttle', 0)*100:5.1f}%")
        print(f"  Brake:     {telemetry.get('brake', 0)*100:5.1f}%")
        print(f"  Steering:  {telemetry.get('steering', 0):6.2f}°")
        print(f"  Lap:       {telemetry.get('lap', 0)}")
        print(f"  Lap Time:  {telemetry.get('lap_time', -1):7.3f}s")
        print(f"  Fuel:      {telemetry.get('fuel_level', 0):6.2f}L")
        
        time.sleep(1)
    
    print("\n" + "=" * 70)
    print("SESSION INFO")
    print("=" * 70)
    
    session_info = client.get_session_info()
    
    if not session_info:
        print("No session info available (empty dict)")
    else:
        print(f"Track:          {session_info.get('track_name', '---')}")
        print(f"Car:            {session_info.get('car_name', '---')}")
        print(f"Session Type:   {session_info.get('session_type', '---')}")
        print(f"Laps Completed: {session_info.get('laps_completed', 0)}")
    
    # Display raw response
    print("\n" + "=" * 70)
    print("RAW RESPONSE FORMATS")
    print("=" * 70)
    
    print("\nTelemetry dict:")
    last_telemetry = client.get_telemetry()
    if last_telemetry:
        # Show formatted JSON
        display_data = {k: (f"{v:.3f}" if isinstance(v, float) else v) 
                       for k, v in last_telemetry.items() if k != 'timestamp'}
        print(json.dumps(display_data, indent=2))
    
    print("\nSession info dict (return value):")
    session_return = client.get_session_info()
    print(json.dumps(session_return, indent=2))
    
    # Cleanup
    print("\n" + "=" * 70)
    client.disconnect()
    print("✓ Disconnected")


if __name__ == "__main__":
    test_telemetry_client()
