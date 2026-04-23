"""
Rich CLI display for lap stabilization analysis.
"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import Optional
from ..application.models import LapAnalysisResult, PhaseEnum


class LapStabilizationDisplay:
    """Renders lap analysis results to terminal."""
    
    PHASE_COLORS = {
        PhaseEnum.WARMUP: "yellow",
        PhaseEnum.FINDING_PACE: "cyan",
        PhaseEnum.STABLE: "green",
    }
    
    def __init__(self, console: Optional[Console] = None):
        """Initialize display."""
        self.console = console or Console()
    
    def display_lap_result(self, result: LapAnalysisResult) -> None:
        """Display lap analysis result with styling."""
        phase_color = self.PHASE_COLORS.get(result.phase, "white")
        
        # Create status table
        table = Table(title=f"Lap {result.lap_number} Analysis", show_header=True)
        table.add_column("Metric", style="magenta", width=25)
        table.add_column("Value", style="cyan", width=30)
        
        # Add rows
        table.add_row("Phase", f"[{phase_color}]{result.phase.upper()}[/{phase_color}]")
        table.add_row("Current Lap", f"{result.current_lap_time:.3f}s")
        table.add_row("Best Lap", f"{result.best_lap_time:.3f}s")
        
        if result.baseline_lap_time:
            table.add_row("Baseline", f"[green]{result.baseline_lap_time:.3f}s[/green]")
        else:
            table.add_row("Baseline", "[dim]Not available[/dim]")
        
        # Display table
        self.console.print(table)
        
        # Display recommendation
        self._display_recommendation(result.recommendation, phase_color)
    
    def _display_recommendation(self, recommendation: str, color: str) -> None:
        """Display recommendation in a colored panel."""
        panel = Panel(
            Text(recommendation, style=color),
            title="💡 Recommendation",
            border_style=color
        )
        self.console.print(panel)
    
    def display_session_summary(
        self,
        session_id: str,
        best_lap: float,
        baseline: Optional[float],
        total_laps: int
    ) -> None:
        """Display session summary."""
        summary_table = Table(title="Session Summary", show_header=True)
        summary_table.add_column("Statistic", style="magenta")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Session ID", session_id)
        summary_table.add_row("Total Laps", str(total_laps))
        summary_table.add_row("Best Lap", f"{best_lap:.3f}s")
        
        if baseline:
            summary_table.add_row("Baseline", f"{baseline:.3f}s")
        
        self.console.print(summary_table)
