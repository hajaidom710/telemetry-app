# Live Dashboard Features

## Overview

The application now includes a **static live dashboard** that displays iRacing telemetry and session information in real-time without scrolling.

Once you connect to iRacing, the dashboard automatically appears and updates continuously at 2Hz.

## Dashboard Sections

### 1. 🏁 LIVE RACE MONITOR (Header)

- Real-time clock showing current time
- Static layout that updates in place

### 2. 📊 SESSION INFO

Displays current session information:

- **Track**: Name of the racing circuit
- **Car**: Model of the car being driven
- **Session Type**: Type of session (Practice, Qualifying, Race, etc.)
- **Laps Completed**: Number of completed laps in current stint

### 3. ⚡ REAL-TIME TELEMETRY

Live telemetry data updated at 60Hz from iRacing:

- **Speed**: Current speed in km/h (color-coded by speed range)
- **RPM**: Engine revolutions per minute
- **Gear**: Current gear (R/N/1-6)
- **Throttle**: Throttle pedal position (0-100%)
- **Brake**: Brake pedal pressure (0-100%)
- **Lap Time**: Current lap elapsed time in seconds
- **Fuel**: Remaining fuel level in liters

### 4. 🔄 STINT LAPS

Table showing recent laps in current stint:

- **Lap**: Lap number
- **Time**: Total lap time in MM:SS.SSS format
- **Delta**: Time difference from best lap (+X.XXXs or "BEST")
- **Phase**: Analysis phase (WARMUP, FINDING_PACE, STABLE)

## Display Features

### Color Coding

- **Speed**: Dynamic colors based on speed
  - Yellow (< 50 km/h) - Slow/braking
  - Green (50-150 km/h) - Normal driving
  - Cyan (150-200 km/h) - Fast
  - Red (> 200 km/h) - Very fast

- **Other metrics**: Color-coded by type
  - Green: Normal values
  - Yellow: RPM/Fuel/Laps
  - Magenta: Gear
  - Cyan: Speed/Throttle
  - Red: Brake

### Static Updates

- No scrolling - all content updates in place
- Smooth 2Hz refresh rate for readable updates
- Clean, professional appearance

## Normal vs Debug Mode

### Normal Mode (default)

```powershell
PS D:\path> python main.py
```

- Shows initialization only
- Quiet operation
- Dashboard appears on iRacing connection
- Professional appearance

### Debug Mode

```powershell
PS D:\path> $env:DEBUG='1'; python main.py
```

- Shows detailed connection logs
- Logs switch to INFO level during active session (less verbose)
- Still shows dashboard
- Useful for troubleshooting

## Usage

1. **Start the application:**

   ```powershell
   python main.py              # Normal mode
   $env:DEBUG='1'; python main.py  # Debug mode
   ```

2. **Start iRacing and load a session:**
   - The app automatically detects the session
   - Dashboard appears automatically
   - Data updates live

3. **Monitor real-time data:**
   - Watch speed, RPM, throttle/brake percentages
   - Track lap times and personal bests
   - See session and lap information

4. **Stop the application:**
   - Press Ctrl+C to gracefully shutdown
   - Cleanup messages appear
   - All connections properly closed

## Technical Details

### Architecture

- Dashboard uses Rich library's `Live` and `Layout` components
- Non-blocking updates via threading
- 2Hz refresh rate (0.5s between updates)
- Isolated from infrastructure logging

### Data Flow

```
iRacing SDK
    ↓
IRacingTelemetryClient (60Hz polling)
    ↓
IRacingSessionMonitor (aggregation)
    ↓
LiveRacingDashboard (visualization)
    ↓
Terminal (static display)
```

### Performance

- Minimal CPU overhead
- ~60Hz telemetry polling
- 2Hz dashboard updates
- Non-blocking main thread
