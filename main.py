#!/usr/bin/env python3
"""
iRacing Telemetry Analysis Engine
Entry point for the application with live iRacing monitoring and dashboard.
"""

import time
import logging
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

from src.shared.logging_config import configure_logging
from src.infrastructure.iracing_monitor import IRacingSessionMonitor
from src.ui import LiveRacingDashboard


def main():
    """Application entry point with iRacing session monitoring."""
    # Initialize logging (checks DEBUG env variable)
    configure_logging()
    logger = logging.getLogger(__name__)
    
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
    
    # Initialize monitor and dashboard
    monitor = IRacingSessionMonitor()
    dashboard = LiveRacingDashboard(console)
    
    dashboard_active = False
    
    def on_iracing_connected():
        """Callback when iRacing session starts."""
        nonlocal dashboard_active
        logger.info("🎮 iRacing SESSION CONNECTED")
        
        # Reduce log noise - switch to INFO level during active session
        logging.getLogger("src.infrastructure.iracing_adapter.session_detector").setLevel(logging.INFO)
        
        # Start the live dashboard
        dashboard.start()
        dashboard_active = True
    
    def on_iracing_disconnected():
        """Callback when iRacing session ends."""
        nonlocal dashboard_active
        logger.info("⏹️ iRacing session ended")
        
        # Stop dashboard and restore DEBUG logging if enabled
        dashboard.stop()
        dashboard_active = False
        
        # Restore DEBUG level if it was enabled
        if logger.level == logging.DEBUG:
            logging.getLogger("src.infrastructure.iracing_adapter.session_detector").setLevel(logging.DEBUG)
    
    # Start monitoring (non-blocking)
    console.print("[bold]📡 Starting iRacing Session Monitor[/bold]")
    console.print("[bold cyan]💡 Tip:[/bold cyan] Start iRacing and launch a session")
    console.print("[bold cyan]     The app will automatically connect\n[/bold cyan]")
    
    monitor.start(
        on_connected=on_iracing_connected,
        on_disconnected=on_iracing_disconnected
    )
    
    # Main monitoring loop
    try:
        while True:
            if dashboard_active:
                # Update dashboard with live telemetry
                telemetry = monitor.get_telemetry()
                session_info = monitor.get_session_info()
                
                if telemetry:
                    dashboard.update_telemetry(telemetry)
                if session_info:
                    dashboard.update_session_info(session_info)
                
                # IMPORTANT: Call refresh() ONCE per cycle to update display without scroll
                # Do NOT call refresh in each update_* method
                dashboard.refresh()
                
                # Update at 2Hz for smooth visuals
                time.sleep(0.5)
            else:
                # Not connected - show status line
                status = monitor.get_status()
                console.print(f"[dim]{status}[/dim]", end="\r")
                time.sleep(1)
            
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Shutting down...[/yellow]")
        if dashboard_active:
            dashboard.stop()
        monitor.stop()
        console.print("[green]✓ Cleanup complete[/green]")


if __name__ == "__main__":
    main()
