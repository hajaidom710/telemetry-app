# Running iRacing Telemetry on Windows

## ⚡ Quick Start (Easiest)

### Step 1: Install Dependencies (ONE TIME ONLY)

After activating your venv:

```powershell
(.venv) PS> pip install -r requirements.txt
```

This installs all required packages including **pyirsdk** (the iRacing SDK).

### Step 2: Run the Application

#### Option 1: Double-click the .bat files (simplest)

- **run.bat** - Start in normal mode (INFO logs)
- **run_debug.bat** - Start in debug mode (DEBUG + INFO logs)

### Option 2: PowerShell commands

**Normal mode:**

```powershell
python main.py
```

**Debug mode:**

```powershell
$env:DEBUG='1'; python main.py
```

### Option 3: Command Prompt (cmd.exe)

**Debug mode:**

```cmd
set DEBUG=1 && python main.py
```

---

## 📋 What You'll See

### Connected to iRacing ✅

```
[16:27:15] [INFO] ✓ iRacing session CONNECTED
[16:27:15] [INFO] ✓ Telemetry connection successful
```

### Waiting for iRacing ⏳

```
[16:27:14] [INFO] Starting iRacing session monitor...
[16:27:14] [INFO] iRacing session detector started (checking every 1.0s)
[16:27:15] [DEBUG] Waiting for iRacing session...
```

### Disconnected ❌

```
[16:27:21] [INFO] ✗ iRacing session DISCONNECTED
[16:27:21] [INFO] Session ended - disconnecting telemetry
```

---

## 🐛 Troubleshooting

### "No module named 'irsdk'"

**This means pyirsdk is not installed in your venv.**

Solution: Install dependencies in your venv:

```powershell
(.venv) PS> pip install pyirsdk
```

Or install all requirements:

```powershell
(.venv) PS> pip install -r requirements.txt
```

**Important:** Install in the **venv**, not globally. Make sure your venv is **activated** before running pip.

### "DEBUG=1 python main.py doesn't work"

**This is bash syntax.** On Windows PowerShell, use:

```powershell
$env:DEBUG='1'; python main.py
```

Or use the provided `run_debug.bat` script instead.

### "Not connecting to iRacing"

1. Make sure iRacing is **running and in a session**
2. Enable DEBUG mode to see detailed logs: `$env:DEBUG='1'; python main.py`
3. Look for this in the logs:
   - `✓ iRacing session CONNECTED` = Successfully detected
   - `Initializing iRSDK connection...` = Trying to connect
   - Debug logs will show exact errors if something fails

### "I see errors in the logs"

The DEBUG logs will show exactly what's happening:

```
[16:27:15] [DEBUG] Initializing iRSDK connection...
[16:27:15] [DEBUG] iRSDK initialized successfully
[16:27:15] [DEBUG] iRacing ready (initialized=True, connected=True)
```

If you see errors here, it means iRacing SDK isn't available or iRacing isn't running.

---

## 📚 More Info

See `LOGGING_GUIDE.md` for detailed output examples and all platforms.
