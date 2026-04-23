"""
Live dashboard for real-time iRacing telemetry visualization.
Updates in place without scrolling - static UI with live data updates.
"""

import logging
from datetime import datetime
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class LiveRacingDashboard:
    """Static live dashboard that updates without scrolling."""
    
    def __init__(self, console: Optional[Console] = None):
        """Initialize the live dashboard."""
        self.console = console or Console()
        self._live: Optional[Live] = None
        self._session_info: Dict[str, Any] = {}
        self._current_lap_data: Dict[str, Any] = {}
        self._lap_history = []  # Track laps in current stint
        self._connected = False
    
    def start(self) -> Live:
        """Start the live dashboard."""
        layout = self._create_layout()
        self._live = Live(layout, console=self.console, refresh_per_second=2)
        self._live.start()
        self._connected = True
        return self._live
    
    def stop(self):
        """Stop the live dashboard."""
        if self._live:
            self._live.stop()
            self._connected = False
    
    def update_session_info(self, session_info: Dict[str, Any]):
        """Update session information."""
        self._session_info = session_info
        self._update_display()
    
    def update_telemetry(self, telemetry: Dict[str, Any]):
        """Update live telemetry data."""
        self._current_lap_data = telemetry
        self._update_display()
    
    def add_lap(self, lap_number: int, lap_time: float, phase: str = ""):
        """Record a completed lap."""
        self._lap_history.append({
            'lap': lap_number,
            'time': lap_time,
            'phase': phase
        })
        # Keep only last 10 laps for display
        if len(self._lap_history) > 10:
            self._lap_history.pop(0)
        self._update_display()
    
    def _update_display(self):
        """Update the live display."""
        if not self._live or not self._connected:
            return
        
        layout = self._create_layout()
        self._live.update(layout)
    
    def _create_layout(self) -> Layout:
        """Create the main dashboard layout."""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="session_info", size=8),
            Layout(name="telemetry", size=10),
            Layout(name="laps", size=12),
        )
        
        layout["header"].update(self._create_header())
        layout["session_info"].update(self._create_session_table())
        layout["telemetry"].update(self._create_telemetry_display())
        layout["laps"].update(self._create_laps_table())
        
        return layout
    
    def _create_header(self) -> Panel:
        """Create header panel."""
        title = Text("🏁 LIVE RACE MONITOR", style="bold cyan", justify="center")
        timestamp = Text(datetime.now().strftime("%H:%M:%S"), style="dim", justify="center")
        return Panel(
            f"{title}\n{timestamp}",
            border_style="cyan",
            padding=(0, 2)
        )
    
    def _create_session_table(self) -> Table:
        """Create session information table."""
        table = Table(title="📊 SESSION INFO", show_header=False, box=None)
        table.add_column("Label", style="cyan", width=20)
        table.add_column("Value", style="green", width=40)
        
        # Session data with defaults
        track = self._session_info.get('track_name', '---')
        car = self._session_info.get('car_name', '---')
        session_type = self._session_info.get('session_type', '---')
        laps_completed = self._session_info.get('laps_completed', 0)
        
        # Format track name
        track_display = f"[bold green]{track}[/bold green]" if track != '---' else "[dim]---[/dim]"
        car_display = f"[bold green]{car}[/bold green]" if car != '---' else "[dim]---[/dim]"
        
        table.add_row("Track", track_display)
        table.add_row("Car", car_display)
        table.add_row("Session Type", f"[bold magenta]{session_type}[/bold magenta]")
        table.add_row("Laps Completed", f"[bold yellow]{laps_completed:>3}[/bold yellow]")
        
        return table
    
    def _create_telemetry_display(self) -> Table:
        """Create real-time telemetry display."""
        table = Table(title="⚡ REAL-TIME TELEMETRY", show_header=False, box=None)
        table.add_column("Metric", style="cyan", width=20)
        table.add_column("Value", style="green", width=40)
        
        # Get telemetry values with defaults
        speed_kmh = self._current_lap_data.get('speed_kmh', 0)
        rpm = self._current_lap_data.get('rpm', 0)
        gear = self._current_lap_data.get('gear', 0)
        throttle = self._current_lap_data.get('throttle', 0)
        brake = self._current_lap_data.get('brake', 0)
        lap_time = self._current_lap_data.get('lap_time', 0)
        fuel_level = self._current_lap_data.get('fuel_level', 0)
        
        # Format values
        speed_style = self._get_speed_style(speed_kmh)
        gear_display = self._format_gear(gear)
        
        # Lap time - handle negative values which indicate session start
        if lap_time < 0:
            lap_time_str = "[dim]---[/dim]"
        else:
            lap_time_str = f"[green]{lap_time:7.3f}s[/green]"
        
        table.add_row("Speed", f"[{speed_style}]{speed_kmh:6.1f} km/h[/{speed_style}]")
        table.add_row("RPM", f"[yellow]{rpm:6.0f}[/yellow]")
        table.add_row("Gear", f"[bold magenta]{gear_display}[/bold magenta]")
        table.add_row("Throttle", f"[cyan]{throttle * 100:5.1f}%[/cyan]")
        table.add_row("Brake", f"[red]{brake * 100:5.1f}%[/red]")
        table.add_row("Lap Time", lap_time_str)
        table.add_row("Fuel", f"[yellow]{fuel_level:6.2f}L[/yellow]")
        
        return table
    
    def _create_laps_table(self) -> Table:
        """Create laps history table."""
        table = Table(title="🔄 STINT LAPS", show_header=True)
        table.add_column("Lap", style="magenta", width=8)
        table.add_column("Time", style="cyan", width=12)
        table.add_column("Delta", style="yellow", width=12)
        table.add_column("Phase", style="green", width=15)
        
        if not self._lap_history:
            table.add_row("---", "---", "---", "---")
        else:
            best_lap_time = min(lap['time'] for lap in self._lap_history)
            
            for lap_data in self._lap_history[-8:]:  # Show last 8 laps
                lap_num = str(lap_data['lap'])
                lap_time = f"{lap_data['time']:.3f}s"
                delta = lap_data['time'] - best_lap_time
                delta_str = f"+{delta:.3f}s" if delta > 0.01 else "BEST"
                phase = lap_data.get('phase', '---')
                
                table.add_row(lap_num, lap_time, delta_str, phase)
        
        return table
    
    @staticmethod
    def _get_speed_style(speed: float) -> str:
        """Get style color based on speed."""
        if speed < 50:
            return "yellow"
        elif speed < 150:
            return "green"
        elif speed < 200:
            return "cyan"
        else:
            return "bold red"
    
    @staticmethod
    def _format_gear(gear: int) -> str:
        """Format gear display."""
        if gear == 0:
            return "R"
        elif gear == -1:
            return "N"
        else:
            return str(gear)
