"""Debug script to inspect iRSDK object and telemetry data."""

import logging
import sys
import json
import time

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('debug_iracing.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Fix for Windows console encoding
if sys.stdout.encoding and 'cp1252' in sys.stdout.encoding.lower():
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def debug_irsdk_object():
    """Debug iRSDK object structure and available attributes."""
    
    logger.info("=" * 80)
    logger.info("Starting iRSDK Debug")
    logger.info("=" * 80)
    
    try:
        import irsdk
        logger.info("[OK] irsdk module imported successfully")
    except ImportError as e:
        logger.error(f"[ERROR] Failed to import irsdk: {e}")
        return
    
    try:
        # Create iRSDK instance
        logger.info("\n[STEP 1] Creating iRSDK instance...")
        ir = irsdk.IRSDK()
        logger.info(f"    Type: {type(ir)}")
        logger.info(f"    Module: {ir.__class__.__module__}")
        
        # Show available methods and attributes
        logger.info("\n[STEP 2] iRSDK object key attributes and methods:")
        attrs = [attr for attr in dir(ir) if not attr.startswith('_')]
        for attr in sorted(attrs)[:15]:  # First 15
            try:
                obj = getattr(ir, attr)
                obj_type = type(obj).__name__
                logger.info(f"    - {attr}: {obj_type}")
            except Exception as e:
                logger.debug(f"    - {attr}: Error getting type - {e}")
        logger.info(f"    ... and {len(attrs) - 15} more attributes")
        
        # Startup iRSDK
        logger.info("\n[STEP 3] Starting iRSDK connection...")
        try:
            startup_result = ir.startup()
            logger.info(f"    startup() returned: {startup_result}")
        except Exception as e:
            logger.warning(f"    startup() failed: {type(e).__name__}: {e}")
            startup_result = False
        
        # Check connection status
        logger.info("\n[STEP 4] Connection status:")
        logger.info(f"    is_initialized: {ir.is_initialized}")
        logger.info(f"    is_connected: {ir.is_connected}")
        
        if not ir.is_initialized:
            logger.warning("    [WAIT] iRRacing not initialized - waiting 2 seconds and retrying...")
            time.sleep(2)
            logger.info(f"    After wait - is_initialized: {ir.is_initialized}")
        
        if not (ir.is_initialized and ir.is_connected):
            logger.error("    [ERROR] iRacing not connected/initialized!")
            logger.warning("    Please start iRacing and reconnect, or press any key to continue...")
            try:
                input("Press Enter to try again...")
            except:
                pass
            ir.shutdown()
            return
        
        logger.info("    [OK] Connected successfully")
        
        # Check data object
        logger.info("\n[STEP 5] Checking ir.data object:")
        try:
            if hasattr(ir, 'data'):
                data = ir.data
                logger.info(f"    ir.data type: {type(data)}")
                if data is None:
                    logger.warning("    ir.data is None!")
                else:
                    logger.info(f"    ir.data is not None: {data}")
            else:
                logger.warning("    ir.data attribute not found")
        except Exception as e:
            logger.error(f"    Error checking ir.data: {type(e).__name__}: {e}")
        
        # Try dictionary-style access (raw way)
        logger.info("\n[STEP 6] Testing dictionary-style access:")
        
        telemetry_vars = [
            'Speed', 'Throttle', 'Brake', 'Gear', 'RPM', 'Lap', 
            'LapCurrentLapTime', 'FuelLevel', 'SteeringWheelAngle'
        ]
        
        success_count = 0
        for var_name in telemetry_vars:
            try:
                value = ir[var_name]
                logger.info(f"    [OK] ir['{var_name}'] = {value} (type: {type(value).__name__})")
                success_count += 1
            except KeyError:
                logger.warning(f"    [MISSING] ir['{var_name}'] - KeyError (variable not available)")
            except AttributeError as e:
                logger.error(f"    [ATTR_ERROR] ir['{var_name}'] - {e}")
            except Exception as e:
                logger.error(f"    [ERROR] ir['{var_name}'] - {type(e).__name__}: {e}")
        
        logger.info(f"    Summary: {success_count}/{len(telemetry_vars)} telemetry variables accessible")
        
        # Raw data structure
        logger.info("\n[STEP 7] Complete telemetry snapshot:")
        snapshot = {}
        for var_name in telemetry_vars:
            try:
                snapshot[var_name] = ir[var_name]
            except:
                snapshot[var_name] = None
        
        logger.info(f"    {json.dumps(snapshot, indent=2, default=str)}")
        
        # SessionInfo access
        logger.info("\n[STEP 8] Testing SessionInfo access:")
        try:
            session_info = ir['SessionInfo']
            logger.info(f"    [OK] SessionInfo retrieved")
            logger.info(f"    Type: {type(session_info)}")
            if isinstance(session_info, dict):
                keys = list(session_info.keys())[:10]
                logger.info(f"    First keys: {keys}")
                logger.info(f"    Total keys: {len(session_info)}")
        except Exception as e:
            logger.warning(f"    [ERROR] Failed to get SessionInfo: {type(e).__name__}: {e}")
        
        # Shutdown
        logger.info("\n[STEP 9] Shutting down iRSDK...")
        try:
            ir.shutdown()
            logger.info("    [OK] Shutdown complete")
        except Exception as e:
            logger.warning(f"    Shutdown error: {e}")
        
    except Exception as e:
        logger.exception(f"[FATAL] Unexpected error: {type(e).__name__}: {e}")
    
    logger.info("\n" + "=" * 80)
    logger.info("Debug complete - check debug_iracing.log for full details")
    logger.info("=" * 80)


if __name__ == '__main__':
    debug_irsdk_object()
