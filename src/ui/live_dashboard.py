"""
Live dashboard for real-time iRacing telemetry visualization.
Updates in place without scrolling - static UI with live data updates only.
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
    """Static live dashboard that updates without scrolling - only values change, not structure."""
    
    def __init__(self, console: Optional[Console] = None):
        """Initialize the live dashboard."""
        self.console = console or Console()
        self._live: Optional[Live] = None
        self._layout: Optional[Layout] = None  # PERSISTENT layout
        self._session_info: Dict[str, Any] = {}
        self._current_lap_data: Dict[str, Any] = {}
        self._lap_history = []  # Track laps in current stint
        self._connected = False
    
    def start(self) -> Live:
        """Start the live dashboard with FIXED structure that persists."""
        # Create layout ONCE and keep it forever
        self._layout = self._create_fixed_layout()
        self._live = Live(self._layout, console=self.console, refresh_per_second=2)
        self._live.start()
        self._connected = True
        logger.info("Dashboard started - layout fixed, ready to update values")
        return self._live
    
    def stop(self):
        """Stop the live dashboard."""
        if self._live:
            self._live.stop()
            self._connected = False
    
    def update_session_info(self, session_info: Dict[str, Any]):
        """Update session information - ONLY stores data, doesn't trigger redraw."""
        self._session_info = session_info
    
    def update_telemetry(self, telemetry: Dict[str, Any]):
        """Update live telemetry data - ONLY stores data, doesn't trigger redraw."""
        self._current_lap_data = telemetry
    
    def add_lap(self, lap_number: int, lap_time: float, phase: str = ""):
        """Record a completed lap - ONLY stores data, doesn't trigger redraw."""
        self._lap_history.append({
            'lap': lap_number,
            'time': lap_time,
            'phase': phase
        })
        # Keep only last 10 laps for display
        if len(self._lap_history) > 10:
            self._lap_history.pop(0)
    
    def refresh(self):
        """Explicitly refresh the display - call this ONCE per update cycle, not on each data update.
        
        This ensures values update smoothly without rebuilding layout.
        """
        if not self._live or not self._connected or not self._layout:
            return
        
        # Update ONLY the content of fixed sublayouts - NO layout rebuild
        self._layout["header"].update(self._create_header())
        self._layout["session_data"].update(self._create_session_data())
        self._layout["stint_history"].update(self._create_stint_lap_history())
        self._layout["current_stint"].update(self._create_current_stint_telemetry())
    
    def _create_fixed_layout(self) -> Layout:
        """Create the FIXED main dashboard layout structure - ONLY called once."""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="session_data", size=6),
            Layout(name="stint_history", size=10),
            Layout(name="current_stint", size=11),
        )
        
        # Initialize with empty content
        layout["header"].update(self._create_header())
        layout["session_data"].update(self._create_session_data())
        layout["stint_history"].update(self._create_stint_lap_history())
        layout["current_stint"].update(self._create_current_stint_telemetry())
        
        return layout
    
    def _create_header(self) -> Panel:
        """Create header panel."""
        title = Text("🏁 iRACING TELEMETRY MONITOR", style="bold cyan", justify="center")
        timestamp = Text(datetime.now().strftime("%H:%M:%S"), style="dim", justify="center")
        return Panel(
            f"{title}\n{timestamp}",
            border_style="cyan",
            padding=(0, 2)
        )
    
    def _create_session_data(self) -> Panel:
        """Create SESSION DATA panel with session information."""
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Label", style="cyan", width=18)
        table.add_column("Value", style="green", width=50)
        
        # Session data with defaults
        track = self._session_info.get('track_name', '---')
        car = self._session_info.get('car_name', '---')
        session_type = self._session_info.get('session_type', '---')
        laps_completed = self._session_info.get('laps_completed', 0)
        
        # Format values
        track_display = f"[bold green]{track}[/bold green]" if track != '---' else "[dim]---[/dim]"
        car_display = f"[bold green]{car}[/bold green]" if car != '---' else "[dim]---[/dim]"
        
        table.add_row("Track", track_display)
        table.add_row("Car", car_display)
        table.add_row("Session", f"[bold magenta]{session_type}[/bold magenta]")
        table.add_row("Laps", f"[bold yellow]{laps_completed}[/bold yellow]")
        
        return Panel(table, title="📊 SESSION DATA", border_style="green", padding=(0, 1))
    
    def _create_stint_lap_history(self) -> Panel:
        """Create STINT LAP HISTORY panel with completed laps."""
        table = Table(show_header=True, box=None, padding=(0, 1))
        table.add_column("Lap", style="magenta", width=6)
        table.add_column("Time", style="cyan", width=12)
        table.add_column("Delta", style="yellow", width=12)
        table.add_column("Phase", style="green", width=20)
        
        if not self._lap_history:
            table.add_row("[dim]---[/dim]", "[dim]---[/dim]", "[dim]---[/dim]", "[dim]---[/dim]")
        else:
            # Get best lap time from valid laps
            valid_laps = [lap['time'] for lap in self._lap_history if lap['time'] > 0]
            best_lap_time = min(valid_laps) if valid_laps else 0
            
            # Show last 8 laps
            for lap_data in self._lap_history[-8:]:
                lap_num = f"[magenta]{lap_data['lap']}[/magenta]"
                lap_time = f"[cyan]{lap_data['time']:.3f}s[/cyan]"
                
                delta = lap_data['time'] - best_lap_time if best_lap_time > 0 else 0
                if best_lap_time > 0 and delta < 0.01:
                    delta_str = "[bold green]BEST[/bold green]"
                elif best_lap_time > 0:
                    delta_str = f"[yellow]+{delta:.3f}s[/yellow]"
                else:
                    delta_str = "[dim]---[/dim]"
                
                phase = f"[green]{lap_data.get('phase', '---')}[/green]"
                table.add_row(lap_num, lap_time, delta_str, phase)
        
        return Panel(table, title="🔄 STINT LAP HISTORY", border_style="magenta", padding=(0, 1))
    
    def _create_current_stint_telemetry(self) -> Panel:
        """Create CURRENT STINT panel with real-time telemetry."""
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Metric", style="cyan", width=18)
        table.add_column("Value", style="green", width=50)
        
        # Get telemetry values with defaults
        speed_kmh = self._current_lap_data.get('speed_kmh', 0)
        rpm = self._current_lap_data.get('rpm', 0)
        gear = self._current_lap_data.get('gear', 0)
        throttle = self._current_lap_data.get('throttle', 0)
        brake = self._current_lap_data.get('brake', 0)
        lap_time = self._current_lap_data.get('lap_time', 0)
        fuel_level = self._current_lap_data.get('fuel_level', 0)
        
        # Format values with colors
        speed_style = self._get_speed_style(speed_kmh)
        gear_display = self._format_gear(gear)
        
        # Lap time - handle negative values which indicate session start
        if lap_time < 0:
            lap_time_str = "[dim]---[/dim]"
        else:
            lap_time_str = f"[green]{lap_time:7.3f}s[/green]"
        
        throttle_pct = throttle * 100
        brake_pct = brake * 100
        
        table.add_row("Speed", f"[{speed_style}]{speed_kmh:6.1f} km/h[/{speed_style}]")
        table.add_row("RPM", f"[yellow]{rpm:6.0f}[/yellow]")
        table.add_row("Gear", f"[bold magenta]{gear_display}[/bold magenta]")
        table.add_row("Throttle", f"[cyan]{throttle_pct:5.1f}%[/cyan]")
        table.add_row("Brake", f"[red]{brake_pct:5.1f}%[/red]")
        table.add_row("Lap Time", lap_time_str)
        table.add_row("Fuel", f"[yellow]{fuel_level:6.2f}L[/yellow]")
        table.add_row("Delta", "[dim]---[/dim]")  # Placeholder for future delta calculation
        
        return Panel(table, title="⚡ CURRENT STINT", border_style="yellow", padding=(0, 1))
    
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
