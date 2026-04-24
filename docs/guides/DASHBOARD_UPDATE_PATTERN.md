# Dashboard Update Pattern - No Scroll Fix

## The Problem

Previously, the dashboard was calling `_update_display()` inside each `update_telemetry()`, `update_session_info()`, and `add_lap()` method. This caused the UI to be regenerated **4 times per cycle** (header, session_data, stint_history, current_stint), resulting in:

- ❌ Multiple redraws per update cycle
- ❌ Visual scroll/flicker on screen
- ❌ Inefficient rendering
- ❌ Unnecessary CPU usage

```python
# BAD PATTERN (old code):
def update_telemetry(self, data):
    self._current_lap_data = data
    self._update_display()  # ← Triggers FULL redraw immediately

def update_session_info(self, data):
    self._session_info = data
    self._update_display()  # ← Triggers FULL redraw immediately

def add_lap(self, lap_num, time):
    self._lap_history.append(...)
    self._update_display()  # ← Triggers FULL redraw immediately
```

Result: **Multiple full redraws per cycle** → Scroll/flicker

---

## The Solution

Separate **data updates** from **display updates**:

1. **Data Update Methods**: Store data ONLY, don't trigger redraw
2. **Explicit Refresh**: Call `dashboard.refresh()` ONCE per cycle

```python
# GOOD PATTERN (new code):
def update_telemetry(self, data):
    self._current_lap_data = data
    # NO _update_display() call here!

def update_session_info(self, data):
    self._session_info = data
    # NO _update_display() call here!

def add_lap(self, lap_num, time):
    self._lap_history.append(...)
    # NO _update_display() call here!

def refresh(self):
    """Call this ONCE per cycle to update the display"""
    self._update_display()
```

---

## Usage Pattern in main.py

```python
# Main monitoring loop
while True:
    if dashboard_active:
        # Step 1: Get data
        telemetry = monitor.get_telemetry()
        session_info = monitor.get_session_info()

        # Step 2: Update dashboard data (NO display refresh)
        if telemetry:
            dashboard.update_telemetry(telemetry)
        if session_info:
            dashboard.update_session_info(session_info)

        # Step 3: ONCE per cycle - refresh display
        dashboard.refresh()  # ← SINGLE redraw with all new data

        time.sleep(0.5)  # 2Hz update rate
```

---

## Why This Works

- **One Layout Update Per Cycle**: Instead of 4 partial updates, we do 1 complete update
- **No Scroll**: Rich Live handles a single layout change smoothly
- **Cleaner Code**: Clear separation between data and presentation
- **Better Performance**: Fewer rendering operations
- **Explicit Control**: You control when display updates happen

---

## Key Points

### ✅ DO:

- Call `update_telemetry()`, `update_session_info()`, `add_lap()` as much as you need
- Call `refresh()` **ONCE per update cycle** after all data is updated
- Update dashboard data continuously, refresh display at controlled rate

### ❌ DON'T:

- Call `refresh()` multiple times per cycle
- Call `_update_display()` directly - it's internal
- Expect display to update automatically - call `refresh()`
- Mix multiple calls to `refresh()` in a single iteration

---

## Example: Correct Usage

```python
dashboard = LiveRacingDashboard(console)
dashboard.start()

# Simulate telemetry updates
for i in range(100):
    # Get multiple data points (could be from different sources)
    data1 = get_telemetry()
    data2 = get_session_info()
    lap_info = check_for_completed_lap()

    # Update dashboard data (fast, no redraw)
    dashboard.update_telemetry(data1)
    dashboard.update_session_info(data2)
    if lap_info:
        dashboard.add_lap(...)

    # Refresh display ONCE (single redraw)
    dashboard.refresh()

    time.sleep(0.5)

dashboard.stop()
```

---

## Performance Comparison

| Metric              | Old Pattern | New Pattern |
| ------------------- | ----------- | ----------- |
| Redraws per cycle   | 4           | 1           |
| Scroll/Flicker      | Yes ❌      | No ✅       |
| CPU Usage           | Higher      | Lower ✅    |
| Data Latency        | Same        | Same        |
| Display Update Rate | 2Hz         | 2Hz         |

---

## Migration Guide

If you have custom code using the dashboard:

### Before:

```python
dashboard.update_telemetry(data)  # Auto-refreshes
dashboard.update_session_info(info)  # Auto-refreshes
```

### After:

```python
dashboard.update_telemetry(data)  # No auto-refresh
dashboard.update_session_info(info)  # No auto-refresh
dashboard.refresh()  # Manual single refresh
```

---

## Implementation Details

- `update_*()` methods: Only update internal state variables
- `refresh()`: Calls `_update_display()` which rebuilds entire layout and calls `self._live.update()`
- `_update_display()`: Rebuilds all Panels/Tables with current data, updates Live ONCE
- Layout structure: Fixed at start, not changed during updates

This ensures smooth, scroll-free display updates with minimal CPU overhead.
