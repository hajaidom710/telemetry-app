"""
Core lap stabilization detection logic.

Determines performance phases based on telemetry trends
without dependencies on external frameworks.
"""

from typing import Optional, List
from enum import Enum


class Phase(str, Enum):
    """Driver performance phase"""
    WARMUP = "warmup"
    FINDING_PACE = "finding_pace"
    STABLE = "stable"


class LapStabilizationAnalyzer:
    """Analyzes lap telemetry trends to detect performance phases."""
    
    WINDOW_SIZE = 5  # Number of laps to analyze for trends
    MIN_IMPROVEMENT_PCT = 0.02  # 2% improvement threshold
    MIN_CONSISTENCY_PCT = 0.01  # 1% variance threshold (0-1 = 0-100%)
    
    def __init__(self):
        """Initialize analyzer."""
        self._lap_history: dict[str, List[float]] = {}  # session_id -> lap times
        self._best_lap_times: dict[str, float] = {}  # session_id -> best time
        self._baseline_lap_times: dict[str, float] = {}  # session_id -> baseline
        self._current_phases: dict[str, Phase] = {}  # session_id -> current phase
    
    def analyze_lap(
        self,
        session_id: str,
        lap_number: int,
        lap_time: float
    ) -> tuple[Phase, Optional[float]]:
        """
        Analyze a new lap and determine its phase.
        
        Args:
            session_id: Unique session identifier
            lap_number: Lap number in session
            lap_time: Lap duration in seconds
        
        Returns:
            Tuple of (phase, baseline_lap_time_or_none)
        """
        # Initialize session if new
        if session_id not in self._lap_history:
            self._lap_history[session_id] = []
            self._best_lap_times[session_id] = float('inf')
            self._current_phases[session_id] = Phase.WARMUP
        
        # Add lap to history
        self._lap_history[session_id].append(lap_time)
        
        # Update best lap
        if lap_time < self._best_lap_times[session_id]:
            self._best_lap_times[session_id] = lap_time
        
        # Detect phase
        phase = self._detect_phase(session_id)
        self._current_phases[session_id] = phase
        
        # Calculate baseline if in stable phase
        baseline = None
        if phase == Phase.STABLE:
            baseline = self._calculate_baseline(session_id)
            self._baseline_lap_times[session_id] = baseline
        else:
            baseline = self._baseline_lap_times.get(session_id)
        
        return phase, baseline
    
    def _detect_phase(self, session_id: str) -> Phase:
        """Detect current performance phase based on lap history."""
        history = self._lap_history[session_id]
        
        if len(history) < 2:
            return Phase.WARMUP
        
        if len(history) < self.WINDOW_SIZE:
            # Not enough data for full analysis
            return self._analyze_partial_window(history)
        
        # Analyze last WINDOW_SIZE laps
        window = history[-self.WINDOW_SIZE:]
        return self._analyze_window(window)
    
    def _analyze_partial_window(self, history: List[float]) -> Phase:
        """Analyze phase with limited history."""
        if len(history) < 2:
            return Phase.WARMUP
        
        # Check if improving
        first_lap = history[0]
        last_lap = history[-1]
        improvement = (first_lap - last_lap) / first_lap
        
        if improvement > self.MIN_IMPROVEMENT_PCT:
            return Phase.WARMUP
        
        return Phase.FINDING_PACE
    
    def _analyze_window(self, window: List[float]) -> Phase:
        """Analyze a fixed window of laps."""
        # Calculate variance coefficient
        avg_time = sum(window) / len(window)
        variance = sum((t - avg_time) ** 2 for t in window) / len(window)
        std_dev = variance ** 0.5
        cv = std_dev / avg_time if avg_time > 0 else 0  # Coefficient of variation
        
        # Check trend (improvement from first half to second half)
        mid = len(window) // 2
        first_half_avg = sum(window[:mid]) / mid
        second_half_avg = sum(window[mid:]) / (len(window) - mid)
        improvement = (first_half_avg - second_half_avg) / first_half_avg
        
        # Phase decision logic
        if cv < self.MIN_CONSISTENCY_PCT:
            # Very consistent → stable
            return Phase.STABLE
        
        if improvement > self.MIN_IMPROVEMENT_PCT:
            # Still improving → warmup or finding pace
            if improvement > self.MIN_IMPROVEMENT_PCT * 2:
                return Phase.WARMUP
            return Phase.FINDING_PACE
        
        if cv < self.MIN_CONSISTENCY_PCT * 1.5:
            # Reasonably consistent, minimal improvement
            return Phase.STABLE
        
        return Phase.FINDING_PACE
    
    def _calculate_baseline(self, session_id: str) -> float:
        """Calculate baseline lap time for stable phase."""
        history = self._lap_history[session_id]
        
        if len(history) < self.WINDOW_SIZE:
            return min(history)
        
        # Baseline = average of last WINDOW_SIZE laps when stable
        window = history[-self.WINDOW_SIZE:]
        return sum(window) / len(window)
    
    def get_best_lap(self, session_id: str) -> Optional[float]:
        """Get best lap time for session."""
        return self._best_lap_times.get(session_id)
    
    def get_baseline(self, session_id: str) -> Optional[float]:
        """Get baseline lap time for session."""
        return self._baseline_lap_times.get(session_id)
    
    def get_current_phase(self, session_id: str) -> Optional[Phase]:
        """Get current phase for session."""
        return self._current_phases.get(session_id)
    
    def reset_session(self, session_id: str) -> None:
        """Reset analyzer state for session."""
        if session_id in self._lap_history:
            del self._lap_history[session_id]
        if session_id in self._best_lap_times:
            del self._best_lap_times[session_id]
        if session_id in self._baseline_lap_times:
            del self._baseline_lap_times[session_id]
        if session_id in self._current_phases:
            del self._current_phases[session_id]
