# Code Standards & Architectural Principles

This document outlines the coding conventions, architectural patterns, and design philosophy for the iRacing Telemetry Analysis Engine.

---

## 🎯 Core Philosophy

### 1. **Domain-First Thinking**

- Business logic and domain concepts come FIRST
- Infrastructure and frameworks are SERVANTS to the domain
- Ask "What does the system DO?" before "How do we implement it?"

### 2. **Clean Architecture Lite**

- No over-engineering with full CQRS, DDD, or microservices at this stage
- Use patterns only when they solve a real problem
- Prefer clarity and simplicity over clever design

### 3. **Vertical Slices Over Layers**

- Organize by features, not by technical layers
- Each feature contains its own models, logic, tests
- Example: `/features/lap_analysis/` > `/controllers/`, `/services/`, `/models/`

### 4. **Infrastructure as Adapter**

- iRacing SDK, MongoDB, Rich UI are all interchangeable adapters
- Core domain must NOT depend on any specific framework or library
- Use dependency injection for flexibility

### 5. **Pragmatic Extensibility**

- Build only what's needed now
- Design for change, but don't architect for hypothetical futures
- Refactor when patterns emerge, not before

---

## 📝 Naming Conventions

### Python Files & Modules

```
snake_case  # Always lowercase with underscores
✓ lap_analyzer.py
✓ iracing_adapter.py
✗ LapAnalyzer.py
✗ IRacingAdapter.py
```

### Classes

```
PascalCase  # Used for classes and types only
✓ class LapAnalyzer:
✓ class IRacingSession:
✗ class lap_analyzer:
```

### Functions & Methods

```
snake_case  # Always lowercase with underscores
✓ def calculate_lap_time():
✓ def get_brake_bias_recommendation():
✗ def CalculateLapTime():
✗ def GetBrakeBiasRecommendation():
```

### Constants

```
UPPER_SNAKE_CASE  # All caps with underscores
✓ MAX_THROTTLE_INPUT = 1.0
✓ MIN_LAP_DURATION_SECONDS = 30
✗ max_throttle_input = 1.0
✗ MaxThrottleInput = 1.0
```

### Private/Internal

```
_leading_underscore  # For internal-only methods and attributes
✓ def _normalize_telemetry_data():
✓ self._cache = {}
✗ def normalize_telemetry_data():  # (if internal-only)
```

### Boolean Methods/Variables

```
is_/has_/can_ prefix  # Makes intent clear
✓ is_warmed_up
✓ has_valid_session
✓ can_recommend_change
✗ warmed_up
✗ valid_session
✗ recommend_change
```

---

## 🏗️ Architecture Patterns

### Domain Logic (Core)

- **Location**: `/src/core/`
- **Rules**:
  - Pure business logic, NO external dependencies
  - No imports from `infrastructure`, `ui`, or external libraries
  - Only depends on `/src/shared/models` and other core modules
  - Testable in isolation without mocks or fixtures

**Example**:

```python
# src/core/lap_analysis/lap_analyzer.py
class LapAnalyzer:
    """Pure domain logic - no iRacing SDK or DB dependencies"""

    def calculate_consistency_metric(self, lap_times: list[float]) -> float:
        """Compute lap-to-lap consistency"""
        # Business logic only
        pass
```

### Shared Models (Contracts)

- **Location**: `/src/shared/models/`
- **Rules**:
  - Pydantic models defining data contracts
  - No business logic
  - Infrastructure and domain both import from here
  - Source of truth for data shapes

**Example**:

```python
# src/shared/models/lap.py
from pydantic import BaseModel

class Lap(BaseModel):
    """Telemetry data for a single lap"""
    session_id: str
    lap_number: int
    duration_seconds: float
    # ... other fields
```

### Infrastructure & Adapters

- **Location**: `/src/infrastructure/`
- **Rules**:
  - Convert external data to domain models
  - Never expose SDK/library-specific types to domain
  - Each adapter should be replaceable

**Example**:

```python
# src/infrastructure/iracing_adapter/telemetry_ingester.py
class IRacingTelemetryAdapter:
    """Adapts iRacing SDK telemetry to domain models"""

    def ingest_lap(self, iracing_lap_data) -> Lap:
        """Convert iRacing format -> Domain Lap model"""
        return Lap(
            session_id=iracing_lap_data.session_id,
            lap_number=iracing_lap_data.lap_num,
            # ... map all fields
        )
```

### UI Layer

- **Location**: `/src/ui/`
- **Rules**:
  - Display layer only
  - Gets data from domain/core
  - No business logic in UI
  - Call domain functions to get data to display

**Example**:

```python
# src/ui/terminal/lap_display.py
from src.core.lap_analysis import LapAnalyzer

class LapTerminalDisplay:
    def render_lap_summary(self, lap: Lap):
        """Display lap data using Rich"""
        analyzer = LapAnalyzer()
        consistency = analyzer.calculate_consistency_metric([...])
        # Render with Rich
```

---

## 📐 Function Design

### Keep Functions Small & Focused

```python
# ✓ Good: Single responsibility
def calculate_lap_time(telemetry_samples: list[TelemetrySample]) -> float:
    """Calculate total lap duration from telemetry samples"""
    return sum(s.time_delta for s in telemetry_samples)

# ✗ Bad: Doing too much
def process_lap(telemetry, session, driver, track, weather, ...):
    """Processes lap and does everything"""
    pass
```

### Use Type Hints

```python
# ✓ Good: Clear contracts
def find_stable_laps(
    laps: list[Lap],
    variance_threshold: float
) -> list[Lap]:
    """Return laps with consistency above threshold"""
    pass

# ✗ Bad: Unclear types
def find_stable_laps(laps, threshold):
    """Return stable laps"""
    pass
```

### Compose Over Inheritance

```python
# ✓ Good: Composition
class LapAnalyzer:
    def __init__(self, consistency_calculator, trend_detector):
        self.consistency_calculator = consistency_calculator
        self.trend_detector = trend_detector

# ✗ Bad: Deep inheritance
class AdvancedLapAnalyzer(LapAnalyzer, ConsistencyMixin, TrendMixin):
    pass
```

### Prefer Data Classes Over Setters/Getters

```python
# ✓ Good: Pydantic model (immutable by default)
class Session(BaseModel):
    session_id: str
    driver_name: str

session = Session(session_id="123", driver_name="John")

# ✗ Bad: Verbose Java-style
class Session:
    def __init__(self):
        self._session_id = None

    def set_session_id(self, id):
        self._session_id = id

    def get_session_id(self):
        return self._session_id
```

---

## 🧪 Testing Philosophy

### Test Organization

```
/tests
  /unit
    /core
      test_lap_analyzer.py
    /shared
      test_lap_model.py
  /integration
    test_iracing_adapter.py
```

### Unit Tests: Domain Logic

- Test pure functions in isolation
- NO mocks for domain code
- Minimal fixtures

```python
# tests/unit/core/test_lap_analyzer.py
def test_calculate_lap_time():
    analyzer = LapAnalyzer()
    samples = [
        TelemetrySample(time_delta=1.0),
        TelemetrySample(time_delta=2.0),
    ]
    assert analyzer.calculate_lap_time(samples) == 3.0
```

### Integration Tests: Adapters

- Test adapter conversion logic
- Mock external systems
- Verify contract compliance

```python
# tests/integration/test_iracing_adapter.py
def test_iracing_adapter_converts_to_domain_model(iracing_mock):
    adapter = IRacingTelemetryAdapter()
    lap = adapter.ingest_lap(iracing_mock.get_lap())
    assert isinstance(lap, Lap)
```

---

## 🚫 Anti-Patterns to Avoid

### ❌ God Objects

```python
# Bad: One class doing everything
class TelemetrySystem:
    def ingest_data(self): ...
    def analyze_lap(self): ...
    def display_ui(self): ...
    def save_to_db(self): ...
```

### ❌ Circular Dependencies

```python
# Bad: core imports from infrastructure
from src.infrastructure import IRacingAdapter
class LapAnalyzer:
    def __init__(self):
        self.adapter = IRacingAdapter()  # Domain depends on infrastructure!
```

### ❌ Magic Numbers

```python
# Bad: Unclear constants
if lap_time < 120:  # What is 120? Seconds? Milliseconds?
    ...

# Good: Named constants
MIN_LAP_TIME_SECONDS = 120
if lap_time < MIN_LAP_TIME_SECONDS:
    ...
```

### ❌ Over-Engineering

```python
# Bad: Premature abstraction
class TelemetryRepository:
    def get(self): ...
class TelemetryRepositoryFactory:
    def create(self): ...
class TelemetryRepositoryCache:
    def __init__(self, repo: TelemetryRepository): ...

# Good: Simple concrete implementation
def load_telemetry(session_id: str) -> Telemetry:
    ...
```

### ❌ Mixing Concerns

```python
# Bad: Data access + business logic
class Lap(BaseModel):
    def save_to_db(self):  # Mixing data + persistence
        ...
    def calculate_consistency(self):  # Mixing data + logic
        ...

# Good: Separation
class Lap(BaseModel):
    # Data only
    pass

def save_lap(lap: Lap, db: Database):
    # Persistence concern
    pass

def calculate_lap_consistency(lap: Lap) -> float:
    # Analysis concern
    pass
```

---

## 📦 Dependency Injection

### For Flexibility & Testability

```python
# ✓ Good: Dependencies passed in
class LapAnalyzer:
    def __init__(self, consistency_calc, trend_detector):
        self.consistency_calc = consistency_calc
        self.trend_detector = trend_detector

analyzer = LapAnalyzer(
    ConsistencyCalculator(),
    TrendDetector()
)

# ✗ Bad: Hard-coded dependencies
class LapAnalyzer:
    def __init__(self):
        self.consistency_calc = ConsistencyCalculator()  # Can't swap for testing
        self.trend_detector = TrendDetector()
```

---

## 🔄 Module Import Guidelines

### Correct Import Order

```python
# 1. Standard library
import os
import sys
from pathlib import Path

# 2. Third-party (rich, pydantic, etc)
from rich.console import Console
from pydantic import BaseModel

# 3. Local imports (src.*)
from src.shared.models import Lap
from src.core.analyzer import LapAnalyzer
```

### Avoid Circular Imports

```
src/core/analyzer.py should NOT import from src/infrastructure/
src/infrastructure/adapter.py CAN import from src/core/ (depends on it)
```

---

## 📋 Summary Checklist

Before committing code:

- [ ] Function has single responsibility
- [ ] Type hints on all functions
- [ ] Docstrings for public functions
- [ ] No business logic in UI or infrastructure
- [ ] Domain code has zero external dependencies
- [ ] Naming follows conventions (snake_case for functions, PascalCase for classes)
- [ ] Imports organized correctly (std lib → 3rd party → local)
- [ ] No circular dependencies
- [ ] Code is testable in isolation
- [ ] No premature abstractions
- [ ] Functions are small and composable
