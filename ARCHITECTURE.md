# ARCHITECTURE.md - System Design Overview

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Terminal UI (Rich)                          │
│  - Renders metrics, telemetry, recommendations              │
│  - NO business logic                                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ├─── Depends On
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Core Domain Logic                           │
│  - Lap analysis, stint metrics, recommendations             │
│  - Pure business logic, NO external dependencies            │
│  - Testable in isolation                                    │
└────────────────────▲────────────────────────────────────────┘
                     │
          ┌──────────┴──────────┐
          ├─── Reads/Writes    │
          ▼                     ▼
    ┌──────────────┐    ┌──────────────────┐
    │ Shared Models│    │  Infrastructure  │
    │  (Pydantic)  │    │    Adapters      │
    │              │    │                  │
    │ - Lap        │    │ - iRacing SDK    │
    │ - Stint      │    │ - MongoDB        │
    │ - Session    │    │ - File Storage   │
    │ - Telemetry  │    │                  │
    └──────────────┘    └──────────────────┘
```

## Module Dependencies

### ✓ ALLOWED Dependencies

```
UI                  →  Core, Shared Models
Core                →  Shared Models, Core (other modules)
Infrastructure      →  Shared Models
Shared Models       →  (None - pure data)
```

### ✗ FORBIDDEN Dependencies

```
Core  ✗→ Infrastructure  (domain must not know about iRacing SDK, DB, etc)
Core  ✗→ UI             (domain must not know about Rich or UI)
Shared Models ✗→ Anything external
```

## Feature Example: Lap Consistency Analysis

```
Flow: Ingest Telemetry → Analyze Lap → Display Results

1. INFRASTRUCTURE (iracing_adapter)
   Input:  iRacing SDK raw telemetry
   Output: Lap model (domain format)
   └─> Calls adapter.ingest_lap()

2. CORE (lap_analysis)
   Input:  Lap model
   Output: consistency_score (0-100)
   └─> Calls analyzer.calculate_consistency(lap)

3. UI (terminal display)
   Input:  Lap, consistency_score
   Output: Rendered terminal display
   └─> Calls renderer.display_lap_metrics(lap, score)
```

## Data Flow Example

```
iRacing Session
    ↓
[iRacing Adapter]
    └─→ Convert raw telemetry → Lap model
    ↓
[Lap Model] (immutable contract)
    ↓
[Core Analysis]
    └─→ Calculate lap time
    └─→ Calculate consistency
    └─→ Detect lap phase (warmup/finding pace/stable)
    ↓
[Results] (metrics, recommendations)
    ↓
[Terminal UI]
    └─→ Render live dashboard
```

## Key Design Patterns

### 1. Adapter Pattern (Infrastructure)

- iRacing SDK → Domain Models (Lap, Stint, etc)
- MongoDB → Domain Models
- File system → Domain Models
- All adapters are replaceable without core logic changes

### 2. Vertical Slices (Feature Organization)

- Feature = UI + Core + Adapters needed for that feature
- Example: `lap_consistency_check` feature needs:
  - UI: display_lap_metrics()
  - Core: calculate_consistency()
  - Adapter: ingest_lap()

### 3. Dependency Injection

- Domain functions receive dependencies as parameters
- Enables testing without mocks
- Makes adapters swappable

Example:

```python
def calculate_lap_time(telemetry_samples):
    # Domain logic receives data, doesn't fetch it
    return sum(s.time_delta for s in telemetry_samples)
```

## Future Phases & Dependencies

### Phase 1: Data Models ✓ (CURRENT)

- Define Lap, Stint, Session models
- Add telemetry data structures
- No logic, pure data contracts

### Phase 2: iRacing Adapter

- Implement IRacingTelemetryAdapter
- Depends on: Shared Models
- Used by: UI (for demo), Core (for analysis)

### Phase 3: Core Analysis

- Implement lap analysis functions
- Depends on: Shared Models
- Used by: UI, Infrastructure (feedback loop)

### Phase 4: Terminal UI

- Implement Rich-based dashboard
- Depends on: Shared Models, Core
- Calls: Core functions, displays results

### Phase 5: Data Persistence

- Implement MongoDB adapter
- Depends on: Shared Models
- Used by: Infrastructure layer

### Phase 6: Advanced Analytics

- Setup recommendations
- Race strategy optimization
- Trend detection
