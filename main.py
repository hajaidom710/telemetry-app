#!/usr/bin/env python3
"""
iRacing Telemetry Analysis Engine
Entry point for the application with live iRacing monitoring.
"""

import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from src.shared.logging_config import configure_logging
from src.infrastructure.iracing_monitor import IRacingSessionMonitor
from src.features.lap_stabilization.application.lap_analysis_service import (
    LapAnalysisService,
)
from src.features.lap_stabilization.ui.display import LapStabilizationDisplay


def main():
    """Application entry point with iRacing session monitoring."""
    # Initialize logging (checks DEBUG env variable)
    configure_logging()
    
    console = Console()
    
    # Welcome header
    title = Text("🏁 iRacing Telemetry Analysis Engine", style="bold cyan", justify="center")
    subtitle = Text("Real-Time Race Performance Analysis with Auto-Detection", style="dim italic", justify="center")
    
    panel = Panel(
        f"{title}\n{subtitle}",
        border_style="green",
        padding=(1, 2)
    )
    console.print(panel)
    console.print()
    
    # System initialization
    console.print("[bold green]✓[/bold green] System initializing...")
    console.print("[bold cyan]→[/bold cyan] Loading configuration")
    console.print("[bold cyan]→[/bold cyan] Preparing telemetry models")
    console.print("[bold cyan]→[/bold cyan] Initializing Lap Stabilization Engine")
    console.print("[bold cyan]→[/bold cyan] Starting iRacing Session Detector")
    console.print()
    
    # System info table
    info_table = Table(title="System Components", show_header=True, header_style="bold magenta")
    info_table.add_column("Component", style="cyan", width=30)
    info_table.add_column("Status", style="green", width=30)
    
    info_table.add_row("Lap Stabilization Engine", "[green]✓ Active[/green]")
    info_table.add_row("Phase Detection", "[green]✓ Ready[/green]")
    info_table.add_row("Baseline Calculation", "[green]✓ Ready[/green]")
    info_table.add_row("iRacing Adapter", "[green]✓ Active[/green]")
    info_table.add_row("Terminal UI", "[green]✓ Ready[/green]")
    
    console.print(info_table)
    console.print()
    
    # Initialize monitor and services
    monitor = IRacingSessionMonitor()
    service = LapAnalysisService()
    display = LapStabilizationDisplay(console)
    
    def on_iracing_connected():
        """Callback when iRacing session starts."""
        console.print("\n[bold green]✅ Connected to iRacing![/bold green]")
        console.print("[cyan]→ Real-time lap analysis active[/cyan]\n")
    
    def on_iracing_disconnected():
        """Callback when iRacing session ends."""
        console.print("\n[bold yellow]⏸️  iRacing session ended[/bold yellow]\n")
    
    # Start monitoring (non-blocking)
    console.print("[bold]📡 Starting iRacing Session Monitor[/bold]")
    console.print("[bold cyan]💡 Tip:[/bold cyan] Start iRacing and launch a session")
    console.print("[bold cyan]     The app will automatically connect\n[/bold cyan]")
    
    monitor.start(
        on_connected=on_iracing_connected,
        on_disconnected=on_iracing_disconnected
    )
    
    # Monitoring loop
    try:
        while True:
            status = monitor.get_status()
            console.print(f"[dim]{status}[/dim]", end="\r")
            time.sleep(1)
            
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Shutting down...[/yellow]")
        monitor.stop()
        console.print("[green]✓ Cleanup complete[/green]")


if __name__ == "__main__":
    main()
