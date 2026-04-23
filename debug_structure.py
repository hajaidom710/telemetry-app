import irsdk
import json

def run():
    ir = irsdk.IRSDK()
    if not ir.startup():
        print('Connection failed')
        return
    
    # irsdk maps the YAML to nested dicts automatically
    # Let's print the top level keys again to be sure
    data = ir['SessionInfo']
    print(f"ROOT KEYS: {list(data.keys())}")
    
    # Print the whole thing to a file for manual inspection if possible, 
    # but the terminal output usually reveals the structure.
    # In some versions of irsdk, it might be a dictionary.
    
    output = {
        'root_keys': list(data.keys())
    }
    
    for key in data:
        if isinstance(data[key], dict):
            output[key] = list(data[key].keys())
        elif isinstance(data[key], list) and len(data[key]) > 0:
            if isinstance(data[key][0], dict):
                output[f"{key}_item_0"] = list(data[key][0].keys())
    
    print(json.dumps(output, indent=2))
    ir.shutdown()

if __name__ == '__main__':
    run()
