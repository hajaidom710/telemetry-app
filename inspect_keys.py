import irsdk
import json

def run():
    ir = irsdk.IRSDK()
    if not ir.startup():
        print("Failed to start")
        return
    
    info = ir['SessionInfo']
    if not info:
        print("No info")
    else:
        # Full dump of keys
        print("Keys at root:", list(info.keys()))
        for key in info:
            if isinstance(info[key], dict):
                print(f"Keys in {key}:", list(info[key].keys()))
            elif isinstance(info[key], list):
                print(f"Keys in first {key}:", list(info[key][0].keys()) if info[key] else "Empty")
        
        # Look specifically for Track and Car
        print("\nSearching for Track and Car info...")
        if 'WeekendInfo' in info:
            print("WeekendInfo.TrackName:", info['WeekendInfo'].get('TrackName'))
            print("WeekendInfo.TrackDisplayShortName:", info['WeekendInfo'].get('TrackDisplayShortName'))
        
        if 'DriverInfo' in info:
            driver_info = info['DriverInfo']
            print("DriverInfo.DriverCarName:", driver_info.get('DriverCarName'))
            if 'Drivers' in driver_info:
                drivers = driver_info['Drivers']
                user_id = driver_info.get('DriverCarIdx', 0)
                for d in drivers:
                    if d.get('CarIdx') == user_id:
                        print(f"Driver {user_id} CarScreenName:", d.get('CarScreenName'))
                        print(f"Driver {user_id} CarShortName:", d.get('CarShortName'))
                        print(f"Driver {user_id} CarPath:", d.get('CarPath'))

    ir.shutdown()

if __name__ == '__main__':
    run()
