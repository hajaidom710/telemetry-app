# Dashboard Layout - New 3-Section Design

## Overview

The dashboard has been redesigned with a **fixed, non-scrolling layout** that displays telemetry in **3 clear sections**. Only values update - the structure remains completely static.

## Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│                    🏁 iRACING TELEMETRY MONITOR             │  (Header)
│                          HH:MM:SS                            │
├─────────────────────────────────────────────────────────────┤
│ 📊 SESSION DATA                                             │
│  Track:  Laguna Seca         │  Car:    Porsche 911 GT3     │
│  Session: Offline Testing    │  Laps:   5                   │
├─────────────────────────────────────────────────────────────┤
│ 🔄 STINT LAP HISTORY                                        │
│ Lap  │ Time     │ Delta      │ Phase                         │
│ 1    │ 120.523s │ +2.289s    │ warm-up                       │
│ 2    │ 119.847s │ +1.613s    │ improving                     │
│ 3    │ 118.234s │ +0.000s    │ BEST                          │
│ 4    │ 117.912s │ improving  │                               │
│ 5    │ 118.456s │ +0.222s    │                               │
├─────────────────────────────────────────────────────────────┤
│ ⚡ CURRENT STINT                                            │
│ Speed:    125.3 km/h  │  RPM:     4850                      │
│ Gear:     4           │  Throttle: 85.3%                   │
│ Brake:    12.5%       │  Fuel:     15.45L                  │
│ Lap Time: 45.234s     │  Delta:    ---                     │
├─────────────────────────────────────────────────────────────┘
```

## Section Details

### 1. 📊 SESSION DATA (6 rows)

**Purpose**: Session-level information that rarely changes

**Fields**:

- **Track**: Circuit name (e.g., "Laguna Seca", "---" if unavailable)
- **Car**: Vehicle name (e.g., "Porsche 911 GT3", "---" if unavailable)
- **Session**: Session type (e.g., "Offline Testing", "Practice", "Qualifying", "Race")
- **Laps**: Total laps completed in current stint

**Updates**: When session info changes (rare)

---

### 2. 🔄 STINT LAP HISTORY (10 rows)

**Purpose**: Track lap performance throughout the stint

**Columns**:

- **Lap**: Lap number (colored magenta)
- **Time**: Lap time in seconds (formatted: XXX.XXXs)
- **Delta**: Time difference vs best lap
  - `BEST` (green bold) = Personal best lap
  - `+X.XXXs` (yellow) = Slower than best
  - `---` (dim) = No best lap yet
- **Phase**: Optional lap categorization (e.g., "warm-up", "improving", "cool-down")

**Display**: Shows last 8 laps (scrolls within history)

**Updates**: When a lap is completed

---

### 3. ⚡ CURRENT STINT (8 rows)

**Purpose**: Real-time telemetry from the current lap

**Fields**:

- **Speed**: Current vehicle speed in km/h
  - <50 km/h: 🟡 Yellow
  - 50-150 km/h: 🟢 Green
  - 150-200 km/h: 🔵 Cyan
  - > 200 km/h: 🔴 Red (bold)

- **RPM**: Engine revolutions per minute (yellow)

- **Gear**: Current gear (magenta bold)
  - `R` = Reverse (-1)
  - `N` = Neutral (0)
  - `1-6` = Forward gears

- **Throttle**: Throttle percentage (0-100%)
  - Cyan colored
  - Format: 0.0% to 100.0%

- **Brake**: Brake application percentage (0-100%)
  - Red colored
  - Format: 0.0% to 100.0%

- **Lap Time**: Time elapsed in current lap
  - Green: Valid lap time
  - Dim `---`: Session just started (negative value)

- **Fuel**: Fuel remaining in liters
  - Yellow colored
  - Format: XX.XXL

- **Delta**: Time difference vs best lap
  - Placeholder for future delta calculation

**Updates**: Every 0.5 seconds (2Hz refresh rate)

---

## Key Improvements

### ✅ No Layout Flicker

- The layout structure is created **once** on `start()`
- Only the **content** of each section updates
- No redrawing of panels, borders, or table structures
- Results in smooth, flicker-free updates

### ✅ Fixed Size Allocation

- Header: 3 rows
- Session Data: 6 rows
- Stint Lap History: 10 rows
- Current Stint: 11 rows
- **Total: ~30 rows** - fits on most terminal windows

### ✅ Clear Visual Separation

- Each section has distinct borders and colors
- Green border: Session Data
- Magenta border: Stint Lap History
- Yellow border: Current Stint
- Cyan border: Header

### ✅ Performance

- No Python table recreation on each update
- Direct content replacement
- Minimal CPU usage
- Responsive telemetry display

---

## Usage

### In Application

The dashboard automatically starts when iRacing connects:

```python
dashboard = LiveRacingDashboard(console)
dashboard.start()

# Update data continuously
dashboard.update_session_info(session_info)
dashboard.update_telemetry(telemetry)
dashboard.add_lap(lap_number, lap_time, phase)

# Stop when done
dashboard.stop()
```

### Test Layout

To see the dashboard layout without iRacing:

```bash
python test_dashboard_layout.py
```

This runs a 12-second simulation with sample data updating smoothly.

---

## Color Scheme

| Element       | Color      | Meaning     |
| ------------- | ---------- | ----------- |
| Speed <50     | Yellow     | Slow        |
| Speed 50-150  | Green      | Optimal     |
| Speed 150-200 | Cyan       | High        |
| Speed >200    | Red Bold   | Danger      |
| Track/Car     | Green      | Available   |
| Best Lap      | Green Bold | Best        |
| Delta         | Yellow     | Time loss   |
| RPM           | Yellow     | Active      |
| Throttle      | Cyan       | Input       |
| Brake         | Red        | Braking     |
| Fuel          | Yellow     | Consumption |

---

## Future Enhancements

1. **Delta Calculation**: Implement real delta vs best lap
2. **Sector Times**: Add intermediate sector timings
3. **Tire Temps**: Display tire temperature data
4. **Tyre Wear**: Show tire wear percentage
5. **G-Forces**: Display lateral/longitudinal G readings
6. **Weather**: Add track temperature, weather conditions
7. **Comparing Laps**: Side-by-side lap analysis
