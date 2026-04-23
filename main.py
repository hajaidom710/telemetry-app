#!/usr/bin/env python3
"""
iRacing Telemetry Analysis Engine
Entry point for the application.
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from src.features.lap_stabilization.application.lap_analysis_service import (
    LapAnalysisService,
)
from src.features.lap_stabilization.ui.display import LapStabilizationDisplay


def main():
    """Application entry point."""
    console = Console()
    
    # Welcome header
    title = Text("🏁 iRacing Telemetry Analysis Engine", style="bold cyan", justify="center")
    subtitle = Text("Real-Time Race Performance Analysis System", style="dim italic", justify="center")
    
    panel = Panel(
        f"{title}\n{subtitle}",
        border_style="green",
        padding=(1, 2)
    )
    console.print(panel)
    
    # Status information
    console.print()
    console.print("[bold green]✓[/bold green] System initializing...")
    console.print("[bold cyan]→[/bold cyan] Loading configuration")
    console.print("[bold cyan]→[/bold cyan] Preparing telemetry models")
    console.print("[bold cyan]→[/bold cyan] Initializing Lap Stabilization Engine")
    console.print("[bold cyan]→[/bold cyan] Ready for data ingestion")
    console.print()
    
    # System info table
    info_table = Table(title="System Status", show_header=True, header_style="bold magenta")
    info_table.add_column("Component", style="cyan", width=30)
    info_table.add_column("Status", style="green", width=30)
    
    info_table.add_row("Lap Stabilization Engine", "[green]✓ Active[/green]")
    info_table.add_row("Phase Detection", "[green]✓ Ready[/green]")
    info_table.add_row("Baseline Calculation", "[green]✓ Ready[/green]")
    info_table.add_row("iRacing Adapter", "[yellow]Placeholder[/yellow]")
    info_table.add_row("Terminal UI", "[green]✓ Ready[/green]")
    info_table.add_row("Data Models", "[green]✓ Ready[/green]")
    
    console.print(info_table)
    console.print()
    
    # Demo: Lap Stabilization Engine
    console.print("[bold cyan]📊 LIVE DEMO: Lap Stabilization Analysis[/bold cyan]\n")
    
    service = LapAnalysisService()
    display = LapStabilizationDisplay(console)
    
    # Simulate a series of laps showing progression from warmup to stable
    lap_times = [
        ("Warmup phase", 125.5),
        ("Finding pace", 122.3),
        ("Improving", 119.8),
        ("Stabilizing", 118.5),
        ("Stabilizing", 118.2),
        ("Stable", 118.1),
        ("Stable", 118.3),
        ("Stable", 118.0),
    ]
    
    for desc, lap_time in lap_times:
        lap_num = lap_times.index((desc, lap_time)) + 1
        result = service.process_lap("demo_session", lap_num, lap_time)
        display.display_lap_result(result)
        console.print()
    
    # Session summary
    display.display_session_summary(
        "demo_session",
        best_lap=service._analyzer.get_best_lap("demo_session"),
        baseline=service._analyzer.get_baseline("demo_session"),
        total_laps=len(lap_times)
    )
    console.print()
    
    # Next steps
    console.print("[bold]📖 Next Steps:[/bold]")
    console.print("  • Review [cyan]config/standards.md[/cyan] for architecture principles")
    console.print("  • Explore [cyan]src/features/lap_stabilization[/cyan] for feature implementation")
    console.print("  • Check [cyan]README.md[/cyan] for project roadmap")
    console.print("  • Run tests: [cyan]pytest tests/features/lap_stabilization/ -v[/cyan]")
    console.print()
    
    console.print("[bold green]✓ System boot complete![/bold green]")


if __name__ == "__main__":
    main()
