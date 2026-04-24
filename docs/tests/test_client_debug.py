"""Test telemetry client with detailed logging."""

import sys
import os
import logging
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Configure logging to see DEBUG messages
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from infrastructure.iracing_adapter.telemetry_client import IRacingTelemetryClient

def main():
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 80)
    logger.info("Testing IRacingTelemetryClient with detailed logging")
    logger.info("=" * 80)
    
    client = IRacingTelemetryClient()
    
    logger.info("\n[TEST 1] Attempting to connect...")
    connected = client.connect()
    logger.info(f"Connected: {connected}")
    
    if not connected:
        logger.error("Failed to connect to iRacing")
        logger.info("Make sure iRacing is running and try again")
        return
    
    logger.info("\n[TEST 2] Getting session info...")
    session_info = client.get_session_info()
    logger.info(f"Session info result: {session_info}")
    
    logger.info("\n[TEST 3] Getting telemetry (5 samples, 0.5s apart)...")
    for i in range(5):
        logger.info(f"\n--- Sample {i+1} ---")
        telemetry = client.get_telemetry()
        logger.info(f"Telemetry result:")
        for key, value in telemetry.items():
            if key == 'timestamp':
                logger.info(f"  {key}: {value}")
            else:
                logger.info(f"  {key}: {value}")
        time.sleep(0.5)
    
    logger.info("\n[TEST 4] Disconnecting...")
    client.disconnect()
    logger.info("Disconnected")
    
    logger.info("\n" + "=" * 80)
    logger.info("Test complete")
    logger.info("=" * 80)

if __name__ == '__main__':
    main()
