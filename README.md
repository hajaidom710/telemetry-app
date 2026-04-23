# 🏁 iRacing Telemetry Analysis Engine

A Python-based backend system for real-time iRacing telemetry analysis and performance optimization.

## 📖 Project Purpose

This system is designed to connect to iRacing telemetry data and provide real-time insights to help drivers:

- **Analyze lap performance** in real time
- **Detect lap stabilization phases** (warmup, finding pace, stable zones)
- **Compute baseline performance metrics** per stint
- **Provide actionable recommendations** for setup adjustments (brake bias, fuel strategy, etc.)
- **Display live telemetry insights** via a Rich-based CLI interface

This is a **backend-first analysis engine** with a command-line interface, NOT a game overlay.

---

## 🎯 Current State: Phase 1 Complete - Lap Stabilization Engine Active

This repository now includes the **first real feature**:

- ✅ Directory structure and architecture foundation
- ✅ Minimal runnable entry point
- ✅ Data model placeholders
- ✅ Code standards and conventions
- ✅ **Lap Stabilization Engine** (Phase 4 completed early):
  - Real-time performance phase detection (WARMUP → FINDING_PACE → STABLE)
  - Window-based trend analysis (last 5 laps)
  - Baseline lap time calculation (stable phase only)
  - AI-driven recommendations per phase
  - Rich terminal display with color-coded phases
- ❌ No telemetry ingestion (adapter placeholder only)
- ❌ No database integration yet

---

## 🧱 Architecture Philosophy

- **Feature-based vertical slices** over layered architecture
- **Clean Architecture lite** (only when needed, not over-engineered)
- **Domain-first thinking** (business logic independent of infrastructure)
- **Adapter pattern** for infrastructure isolation
- **Minimal, pragmatic, and extensible** by design

### Key Principles

1. **Domain Logic Independence**: Core analysis must not depend on iRacing SDK or infrastructure
2. **Infrastructure as Adapter**: Telemetry ingestion, databases, UIs are interchangeable
3. **No Premature Abstraction**: Build features first, refactor patterns later
4. **Clarity Over Patterns**: Readable code > clever design patterns
5. **Composable Functions**: Small, focused, testable functions

---

## 📁 Repository Structure

```
/src
  /core                      # Future: domain logic (lap analysis, stint metrics)
  /infrastructure
    /iracing_adapter         # Telemetry ingestion and SDK integration
  /ui                        # Future: Rich-based terminal UI
  /shared
    /models                  # Base Pydantic data models
    /utils                   # Common helpers and utilities

/tests                       # Unit and integration tests

/config                      # Configuration, standards, and documentation

main.py                      # Application entry point

requirements.txt             # Python dependencies
.gitignore                   # Git exclusions
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone repository
git clone <repo-url>
cd telemetry-app

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
python main.py
```

You should see a Rich-formatted welcome message indicating the system is ready.

---

## 🔧 Development

### Code Standards

See [config/standards.md](config/standards.md) for detailed coding conventions, naming standards, and architectural principles.

### Running Tests

```bash
pytest
pytest -v              # Verbose output
pytest --cov=src       # With coverage report
```

### Adding Dependencies

```bash
pip install <package>
pip freeze > requirements.txt
```

---

## 🗺️ Future Roadmap

- [x] **Phase 1**: Core telemetry models and data validation
- [ ] **Phase 2**: iRacing SDK adapter for live data ingestion
- [x] **Phase 3**: Basic lap analysis (duration, consistency metrics)
- [x] **Phase 4**: Lap stabilization detection (warmup, finding pace, stable) ✓
- [ ] **Phase 5**: Stint baseline performance computation
- [ ] **Phase 6**: Rich terminal UI for real-time monitoring
- [ ] **Phase 7**: Setup recommendation engine
- [ ] **Phase 8**: MongoDB integration for historical data
- [ ] **Phase 9**: Advanced analytics and predictive models
- [ ] **Phase 10**: Race strategy optimizer

---

## 🧠 What This System Will Do

### Real-Time Race Telemetry Analysis

- Ingest lap-by-lap data from active iRacing sessions
- Track real-time metrics: throttle, braking, steering input, tire temps, fuel consumption
- Compute live performance baselines

### Driver Performance Coaching

- Identify consistency issues across laps
- Suggest optimal brake bias and setup changes based on telemetry
- Highlight strong vs. weak sectors within a lap
- Track stint-level fatigue and performance degradation

### Intelligent Insights

- Detect when drivers are finding pace vs. warmed up vs. stable
- Compare current lap to personal baseline
- Recommend pit strategy and fuel/tire management
- Alert on potential issues (oversteer, understeer, lockup tendency)

---

## 📚 Tech Stack

| Component         | Purpose                      |
| ----------------- | ---------------------------- |
| **Rich**          | Terminal UI rendering        |
| **Pydantic**      | Data validation and models   |
| **pytest**        | Testing framework            |
| **python-dotenv** | Environment configuration    |
| **pymongo**       | MongoDB integration (future) |

---

## 📝 License

(Add your license here)

---

## 🤝 Contributing

This is a bootstrap phase. Contributions should follow the architectural principles outlined in [config/standards.md](config/standards.md).

---

## 📞 Contact

(Add contact/issue tracker info here)
