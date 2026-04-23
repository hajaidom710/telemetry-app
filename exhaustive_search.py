import irsdk

def run():
    ir = irsdk.IRSDK()
    if not ir.startup():
        print('Connection failed')
        return
    
    # Raw SessionInfo YAML
    raw_yaml = ir.session_info_dict
    if not raw_yaml:
        # Some versions use session_info_dict, others just access via bracket
        raw_yaml = ir['SessionInfo']
        
    print("Type of SessionInfo:", type(raw_yaml))
    print("Keys found:", list(raw_yaml.keys()))
    
    # If standard keys are missing, maybe they are under a different name or the SDK version is limited
    # Let's check DriverInfo and WeekendInfo manually
    print("WeekendInfo in raw:", 'WeekendInfo' in raw_yaml)
    print("DriverInfo in raw:", 'DriverInfo' in raw_yaml)
    
    if 'WeekendInfo' in raw_yaml:
        print("WeekendInfo keys:", list(raw_yaml['WeekendInfo'].keys()))
    
    if 'DriverInfo' in raw_yaml:
        print("DriverInfo keys:", list(raw_yaml['DriverInfo'].keys()))

    ir.shutdown()

if __name__ == '__main__':
    run()
