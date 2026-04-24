#!/usr/bin/env python3
"""Test script to validate iRSDK variables availability."""

import sys
sys.path.insert(0, 'd:/development/repos/telemetry-app')

def test_iracing_connection():
    """Test iRacing connection and available telemetry variables."""
    try:
        import irsdk
        
        print("=" * 80)
        print("Testing iRSDK Connection and Variables")
        print("=" * 80)
        
        ir = irsdk.IRSDK()
        if not ir.startup():
            print("❌ iRacing SDK startup failed - iRacing may not be running")
            return
        
        if not (ir.is_initialized and ir.is_connected):
            print("❌ iRSDK initialized but not connected to iRacing")
            return
        
        print("✓ Connected to iRacing")
        print()
        
        # Test available telemetry variables
        print("📊 TELEMETRY VARIABLES TEST:")
        telemetry_vars = [
            'Throttle', 'Brake', 'BrakeBias', 'SteeringWheelAngle', 
            'Speed', 'RPM', 'Gear', 'Lap', 'LapCurrentLapTime', 'FuelLevel',
            'FrontWingDamage', 'RearWingDamage', 'BodyDamage', 
            'SuspensionDamage', 'EngineDamage', 'GearboxDamage',
            'TireWear_FL', 'TireWear_FR', 'TireWear_RL', 'TireWear_RR',
            'TireTemp_FL', 'TireTemp_FR', 'TireTemp_RL', 'TireTemp_RR'
        ]
        
        for var in telemetry_vars:
            try:
                val = ir[var]
                print(f"  ✓ {var:20s} = {val}")
            except KeyError:
                print(f"  ✗ {var:20s} = NOT FOUND")
            except Exception as e:
                print(f"  ⚠ {var:20s} = ERROR: {e}")
        
        print()
        print("📋 SESSION INFO TEST:")
        try:
            session_info = ir['SessionInfo']
            print("  ✓ SessionInfo exists")
            
            if isinstance(session_info, dict):
                # Check WeekendInfo
                weekend = session_info.get('WeekendInfo', {})
                if isinstance(weekend, dict):
                    track = weekend.get('TrackName', 'N/A')
                    print(f"  ✓ TrackName (WeekendInfo) = {track}")
                else:
                    print(f"  ⚠ WeekendInfo type: {type(weekend)}")
                
                # Check DriverInfo
                driver = session_info.get('DriverInfo', {})
                if isinstance(driver, dict):
                    car = driver.get('DriverCarName', 'N/A')
                    print(f"  ✓ DriverCarName (DriverInfo) = {car}")
                else:
                    print(f"  ⚠ DriverInfo type: {type(driver)}")
                
                # Check Sessions
                sessions = session_info.get('Sessions', [])
                if isinstance(sessions, (list, tuple)) and len(sessions) > 0:
                    sess_type = sessions[0].get('SessionType', 'N/A')
                    print(f"  ✓ SessionType (Sessions[0]) = {sess_type}")
            
        except KeyError:
            print("  ✗ SessionInfo NOT FOUND")
        except Exception as e:
            print(f"  ⚠ SessionInfo ERROR: {e}")
        
        ir.shutdown()
        print()
        print("=" * 80)
        print("Test Complete")
        print("=" * 80)
        
    except ImportError:
        print("❌ irsdk module not installed")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == '__main__':
    test_iracing_connection()
