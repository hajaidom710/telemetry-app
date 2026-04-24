# Anti-Flick Optimization Guide

## Problem Statement

Rich Live dashboard was flickering due to:

1. Multiple panel updates per cycle (header + current_stint + logs)
2. Low refresh rate vs high update frequency causing rendering conflicts
3. Logs updating every cycle even without new logs
4. No coordination between update cycles and Rich Live refresh rate

## Solutions Implemented

### 1. **Independent Update Timers**

Instead of updating all panels on the same cycle, each component has independent timing:

```python
# Timing Strategy (in main.py)
last_header_update = time.time()
last_session_update = time.time()
base_cycle_time = 0.2  # Base cycle: 5 Hz for telemetry

# Update Frequencies:
- Header: Every 1.0s (timestamp only)
- Session Data: Every 0.5s (track/car info)
- Current Stint: Every 0.2s (real-time telemetry - 5 Hz)
- Logs: Event-driven (only when new logs arrive)
- Stint History: Event-driven (only when lap completes)
```

**Result**: Fewer simultaneous updates = less flicker

### 2. **Event-Driven Log Updates**

Implemented callback system for logs:

```python
# In logging_config.py
class MemoryLogHandler(logging.Handler):
    def set_on_new_log(self, callback):
        """Register callback for new logs"""

    def emit(self, record):
        """Trigger callback when log arrives"""
        if self._on_new_log:
            self._on_new_log(msg)  # Signal new log
```

**Benefit**: Logs only update when they actually arrive, not on every cycle

### 3. **Increased Rich Refresh Rate**

Changed from 2 Hz to 10 Hz:

```python
# Before: refresh_per_second=2 (500ms between renders)
# After: refresh_per_second=10 (100ms between renders)

self._live = Live(self._layout, console=self.console, refresh_per_second=10)
```

**Benefit**: Rich can render more smoothly without being overwhelmed by rapid updates

### 4. **Conditional Update System**

Each refresh method checks before updating:

```python
def refresh_logs(self):
    """Only updates if _logs_updated flag is True"""
    if self._logs_updated:
        self._layout["logs"].update(self._create_logs_panel())
        self._logs_updated = False  # Reset flag
```

**Benefit**: Prevents unnecessary panel recreations

## Timing Diagram

```
Timeline (seconds):
0.0s  ├─ [Header] [Session] [Current Stint] [Logs callback set]
0.2s  ├─ [Current Stint] (5 Hz telemetry)
0.4s  ├─ [Current Stint] (5 Hz telemetry)
0.5s  ├─ [Session Data] [Current Stint] (5 Hz)
0.6s  ├─ [Current Stint] (5 Hz telemetry)
0.8s  ├─ [Current Stint] (5 Hz telemetry)
1.0s  ├─ [Header] [Session Data] [Current Stint] (5 Hz)
...

LOG EVENT: [Whenever log occurs] → refresh_logs() called via callback
LAP EVENT: [Whenever lap completes] → add_lap() called → stint_history updates auto
```

## Update Frequency Summary

| Component     | Frequency         | Reason                              | Timing         |
| ------------- | ----------------- | ----------------------------------- | -------------- |
| Header        | Every 1.0s        | Timestamp only changes every second | time-based     |
| Session Data  | Every 0.5s        | Track/car info rarely changes       | time-based     |
| Current Stint | Every 0.2s (5 Hz) | Real-time telemetry                 | time-based     |
| Logs          | Event-driven      | Only when new logs arrive           | callback-based |
| Stint History | Event-driven      | Only when lap completes             | callback-based |

## Time Format Change

Lap times now display in **MM:SS.mmm** format:

```python
def _format_lap_time(lap_time: float) -> str:
    """Convert seconds to MM:SS.mmm format"""
    # Example: 124.418 seconds → "02:04.418"
    minutes = int(lap_time) // 60
    seconds = int(lap_time) % 60
    milliseconds = int((lap_time - int(lap_time)) * 1000)
    return f"{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
```

Example output:

- 1 minute 45 seconds 123ms → **01:45.123**
- 2 minutes 4 seconds 418ms → **02:04.418**

## Performance Impact

**Before Optimization:**

- Updates: 3 panels per 0.5s = 6 Hz update rate
- Rich refresh: 2 Hz
- Result: Mismatch causes flicker

**After Optimization:**

- Peak updates: 4 panels at 1.0s boundary (1 Hz concentrated)
- Typical: 1-2 panels per cycle
- Rich refresh: 10 Hz (smoother rendering)
- Result: Smooth, no flicker

## Testing the Optimization

```bash
# Run the app and observe:
1. Dashboard loads without flicker
2. Telemetry updates smoothly (5 Hz)
3. Header time updates every 1 second (not every 0.2s)
4. Logs appear only when they're generated
5. No visible stuttering or screen redraws
```

## Rich Live Anti-Pattern Notes

❌ **Bad Pattern:**

```python
# Updates same panel every cycle = flicker
while True:
    panel = create_panel()  # NEW object each time
    layout["area"].update(panel)  # Rich detects structure change
    time.sleep(0.1)
```

✅ **Good Pattern (Implemented):**

```python
# Create layout ONCE, update only when necessary
layout = create_layout()  # Once
live = Live(layout, refresh_per_second=10)  # Higher refresh

while True:
    if time_to_update:
        layout["area"].update(new_content)  # Same layout object
        time.sleep(update_interval)  # Respects update timing
```

## Configuration Tuning

If you experience flicker after changes:

1. **Increase Rich refresh rate** (already at 10 Hz):

   ```python
   self._live = Live(self._layout, console=self.console, refresh_per_second=15)
   ```

2. **Adjust update intervals**:

   ```python
   base_cycle_time = 0.1  # Faster telemetry (10 Hz instead of 5 Hz)
   ```

3. **Reduce simultaneous updates** - Stagger them further:
   ```python
   # Change session update from 0.5s to 0.7s
   if current_time - last_session_update >= 0.7:
   ```

## Dependency Notes

Rich 15.0.0 features used:

- `Live.refresh_per_second` - Control rendering frequency
- `Layout` - Persistent layout objects (key to avoiding flicker)
- `sublayout.update()` - In-place content updates
- Threading support for smooth concurrent updates

No additional dependencies needed - this solution uses only Rich's built-in features.
