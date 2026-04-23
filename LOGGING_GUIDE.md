"""Quick reference for iRacing connection observability with logging.

Run these commands to see the logging in action:
"""

# Clean output (INFO level - production)
# python main.py
#
# Output shows:
# [HH:MM:SS] [INFO] Starting iRacing session monitor...
# [HH:MM:SS] [INFO] iRacing session detector started
# [HH:MM:SS] [INFO] ✓ iRacing session CONNECTED
# [HH:MM:SS] [INFO] Session detected - connecting telemetry client
# [HH:MM:SS] [INFO] ✓ Telemetry connection successful
#
# Developer immediately sees: ✓ All connected

# Verbose output (DEBUG level - troubleshooting)
# DEBUG=1 python main.py
#
# Output shows EVERYTHING:
# [HH:MM:SS] [DEBUG] Initializing iRSDK connection...
# [HH:MM:SS] [DEBUG] iRSDK initialized successfully
# [HH:MM:SS] [DEBUG] iRacing ready (initialized=True, connected=True)
# [HH:MM:SS] [INFO] ✓ iRacing session CONNECTED
# [HH:MM:SS] [DEBUG] Session detected - connecting telemetry client
# [HH:MM:SS] [DEBUG] Attempting to connect to iRacing telemetry...
# [HH:MM:SS] [INFO] ✓ Telemetry connection successful
#
# Developer sees exact state at each step with timestamps

# Disconnection scenario with logging:
# [HH:MM:SS] [INFO] ✓ iRacing session CONNECTED
# [HH:MM:SS] [DEBUG] iRacing ready (initialized=True, connected=True)
# ... (user closes iRacing)
# [HH:MM:SS] [DEBUG] Waiting for iRacing session...
# [HH:MM:SS] [INFO] ✗ iRacing session DISCONNECTED
# [HH:MM:SS] [INFO] Session ended - disconnecting telemetry
# [HH:MM:SS] [INFO] Telemetry disconnected
#
# Developer immediately sees: ✗ All disconnected

# This solves the problem:
# "Is iRacing connected or not right now, and what is happening with the connection?"
#
# Answer: Just read the logs. It's explicitly stated with timestamps and state.
