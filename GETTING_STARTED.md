# Getting Started with iRacing Telemetry Analysis Engine

## 🚀 First Time Setup (Windows)

### 1️⃣ Activate Virtual Environment

Open PowerShell in the project directory and run:

```powershell
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the start of your prompt:

```
(.venv) PS D:\development\repos\telemetry-app>
```

### 2️⃣ Install Dependencies

**Important:** Only do this ONCE. Your venv will be activated with all packages.

```powershell
(.venv) PS> pip install -r requirements.txt
```

Wait for it to finish. You should see:

```
Successfully installed pyirsdk-1.3.5 PyYAML-6.0.3 rich-13.0.0 ... (other packages)
```

### 3️⃣ Verify Installation

Check that irsdk is installed:

```powershell
(.venv) PS> python -c "import irsdk; print('✓ irsdk ready')"
```

Should output: `✓ irsdk ready`

---

## ▶️ Run the Application

### Normal Mode (INFO logs - clean output)

```powershell
(.venv) PS> python main.py
```

### Debug Mode (DEBUG + INFO logs - verbose)

```powershell
(.venv) PS> $env:DEBUG='1'; python main.py
```

### Easy Way: Double-click

- `run.bat` - Normal mode
- `run_debug.bat` - Debug mode

---

## ✅ Expected Output

When running successfully:

```
[16:31:26] [INFO] root: Logging initialized (DEBUG=True)
🏁 iRacing Telemetry Analysis Engine
...
[16:31:26] [INFO] src.infrastructure.iracing_adapter.session_detector: iRacing session detector started
[16:31:26] [INFO] src.infrastructure.iracing_adapter.session_detector: ✓ iRacing session CONNECTED
[16:31:26] [INFO] src.infrastructure.iracing_adapter.telemetry_client: ✓ Telemetry connection successful
✅ Connected to iRacing!
```

---

## ❌ Common Issues

### "No module named 'irsdk'"

**Problem:** pyirsdk not installed in venv.

**Fix:**

```powershell
(.venv) PS> pip install pyirsdk
```

### "DEBUG=1 python main.py doesn't work"

**Problem:** Bash syntax in PowerShell.

**Fix:** Use PowerShell syntax:

```powershell
(.venv) PS> $env:DEBUG='1'; python main.py
```

Or use `run_debug.bat` instead.

### "The term '.\.venv\Scripts\Activate.ps1' is not recognized"

**Problem:** PowerShell execution policy.

**Fix:** Run once:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

---

## 📚 More Information

- See `WINDOWS_README.md` for detailed Windows-specific guide
- See `LOGGING_GUIDE.md` for all platforms and output examples
- See `ARCHITECTURE.md` for system design
- See `README.md` for project overview

---

## 🧪 Run Tests

```powershell
(.venv) PS> python -m pytest tests/features/lap_stabilization/ -v
```

Should show: `9 passed in 0.16s`

---

**Everything working? Great! Now the app will detect iRacing automatically when you start a session.** 🏁
