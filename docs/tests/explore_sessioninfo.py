#!/usr/bin/env python3
"""
Deep exploration of SessionInfo structure from iRacing SDK.
"""

import json
import sys


def explore_session_info():
    """Explore the complete SessionInfo structure."""
    try:
        import irsdk
        ir = irsdk.IRSDK()
        if not ir.startup() or not (ir.is_initialized and ir.is_connected):
            print("✗ Not connected to iRacing")
            return
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return
    
    print("✓ Connected to iRacing\n")
    
    try:
        session_info = ir['SessionInfo']
    except Exception as e:
        print(f"✗ Cannot get SessionInfo: {e}")
        return
    
    # Helper function to convert objects to JSON-serializable format
    def make_serializable(obj, depth=0, max_depth=4):
        """Convert object to JSON-serializable format."""
        if depth > max_depth:
            return str(type(obj).__name__)
        
        if isinstance(obj, dict):
            return {k: make_serializable(v, depth + 1, max_depth) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [make_serializable(item, depth + 1, max_depth) for item in obj[:5]]  # First 5 items
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            return str(type(obj).__name__)
    
    # Convert and print
    serializable = make_serializable(session_info)
    
    print("=" * 80)
    print("SESSIONINFO FULL STRUCTURE (depth 4)")
    print("=" * 80)
    print(json.dumps(serializable, indent=2))
    
    print("\n" + "=" * 80)
    print("KEY PATHS TO CHECK")
    print("=" * 80)
    
    # Define paths to check
    paths_to_check = [
        ['WeekendInfo', 'TrackName'],
        ['Sessions', 0, 'TrackName'],
        ['Sessions', 0, 'Track'],
        ['TrackName'],
        ['DriverInfo', 'Drivers', 0, 'CarPath'],
        ['DriverInfo', 'DriverCarName'],
    ]
    
    def get_path(data, path):
        """Safely traverse a path in nested dict/list."""
        current = data
        for key in path:
            try:
                if isinstance(key, int):
                    current = current[key]
                else:
                    current = current[key]
            except (KeyError, IndexError, TypeError):
                return None
        return current
    
    for path in paths_to_check:
        value = get_path(session_info, path)
        path_str = " > ".join(str(p) for p in path)
        if value is not None:
            print(f"✓ {path_str:<50} = {value}")
        else:
            print(f"✗ {path_str:<50} = [NOT FOUND]")
    
    ir.shutdown()


if __name__ == "__main__":
    explore_session_info()
