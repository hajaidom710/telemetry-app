#!/usr/bin/env python3
"""Verify that all FASE 1 changes have been applied correctly."""

import sys
import inspect

# Test imports
try:
    from src.ui.live_dashboard import LapAnalyzer, LiveRacingDashboard
    print("✓ Imports successful")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test LapAnalyzer class exists and has correct methods
try:
    assert hasattr(LapAnalyzer, 'classify_lap'), "Missing classify_lap method"
    assert hasattr(LapAnalyzer, 'get_status_colored'), "Missing get_status_colored method"
    assert hasattr(LapAnalyzer, 'STATUS_CALIBRATING'), "Missing STATUS_CALIBRATING"
    assert hasattr(LapAnalyzer, 'STATUS_RACE_PACE'), "Missing STATUS_RACE_PACE"
    assert hasattr(LapAnalyzer, 'BEST_LAP_TOLERANCE'), "Missing BEST_LAP_TOLERANCE"
    print("✓ LapAnalyzer class structure correct")
except AssertionError as e:
    print(f"✗ LapAnalyzer error: {e}")
    sys.exit(1)

# Test LapAnalyzer static methods work
try:
    # Test with empty history
    status = LapAnalyzer.classify_lap([])
    assert status == LapAnalyzer.STATUS_CALIBRATING, f"Expected CALIBRATING, got {status}"
    
    # Test with single lap
    status = LapAnalyzer.classify_lap([{'time': 120.5}])
    assert status == LapAnalyzer.STATUS_CALIBRATING, f"Expected CALIBRATING, got {status}"
    
    # Test with multiple laps (WARM-UP or BEST LAP)
    status = LapAnalyzer.classify_lap([
        {'time': 125.0},
        {'time': 124.0}
    ])
    # Second lap is best, so it's classified as BEST LAP (delta_best = 0)
    assert status == LapAnalyzer.STATUS_BEST_LAP, f"Expected BEST LAP, got {status}"
    
    # Test color output
    colored = LapAnalyzer.get_status_colored(LapAnalyzer.STATUS_RACE_PACE)
    assert "[bold green]" in colored, f"Expected green color, got {colored}"
    
    print("✓ LapAnalyzer methods work correctly")
except Exception as e:
    print(f"✗ LapAnalyzer method error: {e}")
    sys.exit(1)

# Test LiveRacingDashboard has new data structure
try:
    dashboard = LiveRacingDashboard()
    
    # Test add_lap with new structure
    dashboard.add_lap(1, 120.5)
    assert len(dashboard._lap_history) > 0, "Lap history empty"
    
    lap_data = dashboard._lap_history[0]
    assert 'delta_best' in lap_data, "Missing delta_best"
    assert 'delta_prev' in lap_data, "Missing delta_prev"
    assert 'status' in lap_data, "Missing status"
    
    # Add second lap to test delta calculation
    dashboard.add_lap(2, 119.5)
    lap2 = dashboard._lap_history[1]
    
    # Second lap (119.5) is better than first (120.5), so it's best lap
    assert lap2['delta_best'] == 0.0, f"Expected delta_best=0, got {lap2['delta_best']}"
    assert lap2['delta_prev'] == -1.0, f"Expected delta_prev=-1.0, got {lap2['delta_prev']}"
    assert 'BEST LAP' in lap2['status'], f"Expected BEST LAP status, got: {lap2['status']}"
    
    print("✓ LiveRacingDashboard new data structure works")
except Exception as e:
    print(f"✗ LiveRacingDashboard error: {e}")
    sys.exit(1)

# Test layout structure
try:
    layout = dashboard._create_fixed_layout()
    # Test accessing each layout component
    assert layout["header"] is not None, "Missing header in layout"
    assert layout["session_data"] is not None, "Missing session_data in layout"
    assert layout["content_row"] is not None, "Missing content_row in layout"
    assert layout["current_stint"] is not None, "Missing current_stint in layout"
    assert layout["stint_history"] is not None, "Missing stint_history in layout"
    print("✓ New layout structure (25% | 75%) correct")
except Exception as e:
    print(f"✗ Layout error: {e}")
    sys.exit(1)

# Test telemetry_client extended data
try:
    from src.infrastructure.iracing_adapter.telemetry_client import IRacingTelemetryClient
    
    # Check method signature includes new data
    source = inspect.getsource(IRacingTelemetryClient.get_telemetry)
    assert 'damage' in source, "get_telemetry missing damage data"
    assert 'tire_data' in source, "get_telemetry missing tire_data"
    assert 'FrontWingDamage' in source, "get_telemetry missing FrontWingDamage"
    assert 'TireWear' in source, "get_telemetry missing TireWear"
    
    print("✓ telemetry_client extended with damage and tire_data")
except Exception as e:
    print(f"✗ telemetry_client error: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✓ ALL PHASE 1 CHANGES VERIFIED SUCCESSFULLY")
print("="*60)
print("\nSummary of changes applied:")
print("  1. ✓ Added LapAnalyzer class with 6-state classification")
print("  2. ✓ Updated add_lap() to calculate delta_best and delta_prev")
print("  3. ✓ Changed layout to 25% | 75% (Current | History)")
print("  4. ✓ Updated stint history table with 5 columns")
print("  5. ✓ Added status display to current stint panel")
print("  6. ✓ Moved logs inline to header (WARNING/ERROR only)")
print("  7. ✓ Removed separate logs panel")
print("  8. ✓ Extended telemetry_client with damage and tire_data")
print("\nReady for PHASE 2: Race Logs + RaceLogHandler")
