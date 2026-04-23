"""Quick reference for iRacing connection observability with logging.

================================
WINDOWS (PowerShell) - RECOMMENDED
================================

## Normal Mode (INFO only - clean output)
python main.py

## Debug Mode (DEBUG + INFO - full troubleshooting)
$env:DEBUG='1'; python main.py

## Easy way: Use .bat scripts
Double-click:
  - run.bat          (normal INFO mode)
  - run_debug.bat    (DEBUG mode with verbose output)

================================
WINDOWS (Command Prompt - cmd.exe)
================================

## Normal Mode
python main.py

## Debug Mode
set DEBUG=1 && python main.py

================================
LINUX/MAC (bash/zsh)
================================

## Normal Mode
python main.py

## Debug Mode  
DEBUG=1 python main.py


================================
## Normal Mode Output (INFO level - clean)

```
[16:27:14] [INFO] root: Logging initialized (DEBUG=False)
[16:27:14] [INFO] src.infrastructure.iracing_monitor: Starting iRacing session monitor...
[16:27:14] [INFO] src.infrastructure.iracing_adapter.session_detector: iRacing session detector started
[16:27:15] [INFO] src.infrastructure.iracing_adapter.session_detector: ✓ iRacing session CONNECTED
[16:27:15] [INFO] src.infrastructure.iracing_monitor: Session detected - connecting telemetry client
[16:27:15] [INFO] src.infrastructure.iracing_adapter.telemetry_client: ✓ Telemetry connection successful
```

**Developer sees immediately:** ✓ Connected and ready!

---

## Debug Mode Output (DEBUG + INFO - verbose)

```
[16:27:14] [INFO] root: Logging initialized (DEBUG=True)
[16:27:14] [DEBUG] src.infrastructure.iracing_monitor: Initializing IRacingSessionMonitor
[16:27:14] [INFO] src.infrastructure.iracing_monitor: Starting iRacing session monitor...
[16:27:14] [INFO] src.infrastructure.iracing_adapter.session_detector: iRacing session detector started (checking every 1.0s)
[16:27:15] [DEBUG] src.infrastructure.iracing_adapter.session_detector: Initializing iRSDK connection...
[16:27:15] [DEBUG] src.infrastructure.iracing_adapter.session_detector: iRSDK initialized successfully
[16:27:15] [DEBUG] src.infrastructure.iracing_adapter.session_detector: iRacing ready (initialized=True, connected=True)
[16:27:15] [INFO] src.infrastructure.iracing_adapter.session_detector: ✓ iRacing session CONNECTED
[16:27:15] [INFO] src.infrastructure.iracing_monitor: Session detected - connecting telemetry client
[16:27:15] [DEBUG] src.infrastructure.iracing_adapter.telemetry_client: Attempting to connect to iRacing telemetry...
[16:27:15] [INFO] src.infrastructure.iracing_adapter.telemetry_client: ✓ Telemetry connection successful
```

**Developer sees:** Exact state at each step with timestamps!

---

## Disconnection Scenario

```
[16:27:15] [INFO] ✓ iRacing session CONNECTED
[16:27:15] [INFO] ✓ Telemetry connection successful
... (user closes iRacing)
[16:27:20] [DEBUG] Waiting for iRacing session...
[16:27:21] [INFO] ✗ iRacing session DISCONNECTED
[16:27:21] [INFO] Session ended - disconnecting telemetry
[16:27:21] [INFO] Telemetry disconnected
```

**Developer sees immediately:** ✗ Disconnected!

---

## Solving the Core Question

**"Is iRacing connected or not right now, and what is happening with the connection?"**

**Answer:** Just read the logs. It's explicitly stated with:
- Timestamps (HH:MM:SS) for exact timing
- Checkmarks (✓) for connected / Crosses (✗) for disconnected  
- State transitions logged with timestamps
- Full visibility into initialization and errors
"""
