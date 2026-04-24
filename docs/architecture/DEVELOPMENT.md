# Development Guide

## Getting Started

### 1. Set Up Environment

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
```

### 2. Verify Installation

```bash
python main.py
```

You should see the Rich-formatted welcome screen.

### 3. Understand the Structure

Read these files in order:

1. [README.md](README.md) - Project overview
2. [ARCHITECTURE.md](ARCHITECTURE.md) - System design
3. [config/standards.md](config/standards.md) - Coding standards

### 4. Explore Core Concepts

Key files to understand:

- [src/shared/models/**init**.py](src/shared/models/__init__.py) - Data models
- [config/settings.py](config/settings.py) - Configuration

---

## Development Workflow

### Running Tests

```bash
pytest                 # Run all tests
pytest -v              # Verbose
pytest --cov=src       # With coverage
pytest tests/test_models.py  # Specific test file
```

### Adding a New Feature

Example: Add lap stability score calculation

1. **Add to core domain** (`src/core/`)

   ```python
   def calculate_stability_score(laps: list[Lap]) -> float:
       """Calculate lap-to-lap consistency"""
       # Pure business logic
   ```

2. **Add tests** (`tests/`)

   ```python
   def test_stability_score():
       laps = [...]
       score = calculate_stability_score(laps)
       assert 0 <= score <= 100
   ```

3. **Add to UI** (`src/ui/`)

   ```python
   def render_stability(laps):
       score = calculate_stability_score(laps)
       console.print(f"Stability: {score}%")
   ```

4. **Update models if needed** (`src/shared/models/`)

### Code Review Checklist

- [ ] Follows naming conventions
- [ ] Has type hints
- [ ] Has docstrings
- [ ] Core logic isolated from infrastructure
- [ ] Tests pass: `pytest`
- [ ] Code follows standards: [config/standards.md](config/standards.md)

---

## Project Structure Reference

```
telemetry-app/
├── README.md                    # Project overview
├── ARCHITECTURE.md              # System design
├── main.py                      # Entry point
├── requirements.txt             # Dependencies
├── .gitignore
├── .env.example                 # Environment template
│
├── src/
│   ├── core/                    # Domain logic (NO external deps)
│   │   ├── __init__.py
│   │   └── (future: lap_analysis/, stint_metrics/, etc)
│   │
│   ├── infrastructure/          # Adapters (iRacing, DB, files)
│   │   ├── __init__.py
│   │   └── iracing_adapter/     # iRacing SDK adapter
│   │       └── __init__.py
│   │
│   ├── ui/                      # Terminal UI (Rich-based)
│   │   ├── __init__.py
│   │   └── (future: dashboard/, displays/)
│   │
│   └── shared/                  # Shared across all layers
│       ├── models/              # Pydantic data models
│       │   └── __init__.py      # Lap, Stint, Session, etc
│       └── utils/               # Common helpers
│           └── __init__.py
│
├── tests/
│   ├── __init__.py
│   ├── test_models.py           # Example: test data models
│   ├── unit/                    # (future) Unit tests
│   └── integration/             # (future) Integration tests
│
└── config/
    ├── __init__.py
    ├── standards.md             # Coding standards
    ├── settings.py              # Configuration
    └── (future: logging.py, etc)
```

---

## Common Tasks

### Add a New Data Model

1. Edit `src/shared/models/__init__.py`
2. Add Pydantic model
3. Add tests in `tests/test_models.py`

### Add Core Analysis Function

1. Create module in `src/core/` (e.g., `src/core/lap_analyzer.py`)
2. Write pure domain logic
3. Add unit tests in `tests/unit/`

### Add Infrastructure Adapter

1. Create module in `src/infrastructure/`
2. Implement adapter that converts external data → domain models
3. Add integration tests in `tests/integration/`

### Add UI Component

1. Create module in `src/ui/`
2. Import from core (for data)
3. Use Rich for rendering
4. No business logic

---

## Debugging

### Print Current Configuration

```python
from config.settings import APP_NAME, DEBUG, LOG_LEVEL
print(f"App: {APP_NAME}, Debug: {DEBUG}, LogLevel: {LOG_LEVEL}")
```

### Run with Debug Logging

```bash
DEBUG=true python main.py
```

### Run Specific Test with Output

```bash
pytest tests/test_models.py -v -s
```

---

## Next Steps

1. Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
2. Study [config/standards.md](config/standards.md) for coding patterns
3. Look at `tests/test_models.py` for testing examples
4. Start implementing Phase 2 (iRacing Adapter)
