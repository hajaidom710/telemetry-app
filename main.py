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
    
    # Start dashboard immediately with initial state
    dashboard.start()
    dashboard_active = False
    last_lap_number = -1  # Track last lap to detect new lap crossing
    
    def on_iracing_connected():
        """Callback when iRacing session starts."""
        nonlocal dashboard_active
        logger.info("🎮 iRacing SESSION CONNECTED")
        
        # Reduce log noise - switch to INFO level during active session
        logging.getLogger("src.infrastructure.iracing_adapter.session_detector").setLevel(logging.INFO)
        
        dashboard_active = True
        
        # IMPORTANT: Initialize session data ONCE when connected
        # This caches the session panel and avoids recalculation
        session_info = monitor.get_session_info()
        session_info['status'] = '🟢 Conectado'
        dashboard.init_session(session_info)
    
    def on_iracing_disconnected():
        """Callback when iRacing session ends."""
        nonlocal dashboard_active, last_lap_number
        logger.info("⏹️ iRacing session ended")
        
        dashboard_active = False
        last_lap_number = -1  # Reset lap tracking
        
        # Update dashboard to show disconnected status
        dashboard.update_session_data_live({
            'status': '❌ Desconectado',
            'track_name': '---',
            'car_name': '---',
            'session_type': '---',
            'laps_completed': 0
        })
        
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
    
    # Main monitoring loop with independent update timers
    try:
        last_header_update = time.time()
        last_session_update = time.time()
        base_cycle_time = 0.2  # Base cycle: 5 Hz (200ms) for smooth telemetry updates
        
        while True:
            if dashboard_active:
                current_time = time.time()
                
                # Get latest telemetry and session info
                telemetry = monitor.get_telemetry()
                session_info = monitor.get_session_info()
                
                # === UPDATE SESSION DATA (every 0.5s) ===
                if current_time - last_session_update >= 0.5:
                    if session_info:
                        session_info['status'] = '🟢 Conectado'
                        dashboard.update_session_data_live(session_info)
                    last_session_update = current_time
                
                # === UPDATE HEADER (every 1.0s) ===
                if current_time - last_header_update >= 1.0:
                    dashboard.refresh_header()
                    last_header_update = current_time
                
                # === DETECT LAP COMPLETION (real-time) ===
                if telemetry:
                    # Update telemetry data (only stores, no display update)
                    dashboard.update_telemetry(telemetry)
                    
                    # IMPORTANT: Detect lap completion
                    current_lap = telemetry.get('lap', -1)
                    lap_time = telemetry.get('lap_time', 0)
                    brake_bias = telemetry.get('brake_bias', 0.5)
                    
                    if current_lap > last_lap_number and lap_time > 0:
                        # New lap detected
                        logger.info(f"🏁 Lap {current_lap} completed: {lap_time:.3f}s (Brake Balance: {brake_bias*100:.1f}%)")
                        dashboard.add_lap(current_lap, lap_time, brake_bias=brake_bias, phase="RACE")
                        last_lap_number = current_lap
                
                # === UPDATE CURRENT STINT (real-time, every 0.2s) ===
                # Telemetry is always updated in real-time for smooth visualization
                dashboard.refresh_current_stint()
                
                # === UPDATE LOGS (event-driven via callback) ===
                # Logs are updated only when new ones arrive, not on every cycle
                dashboard.refresh_logs()
                
                # === SLEEP FOR SMOOTH 5Hz TELEMETRY UPDATES ===
                time.sleep(base_cycle_time)
            else:
                # Not connected - wait silently without printing to avoid spam
                time.sleep(1)
            
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Shutting down...[/yellow]")
        if dashboard_active:
            dashboard.stop()
        monitor.stop()
        console.print("[green]✓ Cleanup complete[/green]")


if __name__ == "__main__":
    main()
