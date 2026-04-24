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
from typing import Optional, Dict, Any, List
from src.shared.logging_config import get_memory_handler

logger = logging.getLogger(__name__)


class LapAnalyzer:
    """Analyzes lap performance and classifies lap status based on consistency."""
    
    STATUS_CALIBRATING = "🟦 CALIBRATING"
    STATUS_WARM_UP = "🔵 WARM-UP"
    STATUS_RACE_PACE = "🟢 RACE PACE"
    STATUS_RECOVERING = "🟡 RECOVERING"
    STATUS_PACE_DROP = "🔴 PACE DROP"
    STATUS_BEST_LAP = "⭐ BEST LAP"
    
    RACE_PACE_THRESHOLD = 1.0
    PACE_DROP_THRESHOLD = 3.0
    RECOVERING_THRESHOLD = 1.5
    BEST_LAP_TOLERANCE = 0.05
    
    @staticmethod
    def classify_lap(lap_history: List[Dict[str, Any]]) -> str:
        """Classify current lap status based on lap history."""
        if not lap_history or len(lap_history) < 2:
            return LapAnalyzer.STATUS_CALIBRATING
        
        valid_laps = [lap['time'] for lap in lap_history[-3:] if lap['time'] > 0]
        if len(valid_laps) < 2:
            return LapAnalyzer.STATUS_CALIBRATING
        
        current_lap_time = lap_history[-1]['time']
        all_times = [lap['time'] for lap in lap_history if lap['time'] > 0]
        best_time = min(all_times) if all_times else 0
        variability = max(valid_laps) - min(valid_laps)
        delta_best = current_lap_time - best_time
        
        if delta_best <= LapAnalyzer.BEST_LAP_TOLERANCE:
            return LapAnalyzer.STATUS_BEST_LAP
        if delta_best > LapAnalyzer.PACE_DROP_THRESHOLD:
            return LapAnalyzer.STATUS_PACE_DROP
        if (delta_best > LapAnalyzer.RECOVERING_THRESHOLD and 
            variability > LapAnalyzer.RACE_PACE_THRESHOLD):
            return LapAnalyzer.STATUS_RECOVERING
        if len(valid_laps) >= 3 and variability < LapAnalyzer.RACE_PACE_THRESHOLD:
            return LapAnalyzer.STATUS_RACE_PACE
        return LapAnalyzer.STATUS_WARM_UP
    
    @staticmethod
    def get_status_colored(status: str) -> str:
        """Return status with color codes for Rich terminal."""
        if "BEST" in status:
            return f"[bold yellow]{status}[/bold yellow]"
        elif "RACE PACE" in status:
            return f"[bold green]{status}[/bold green]"
        elif "PACE DROP" in status:
            return f"[bold red]{status}[/bold red]"
        elif "RECOVERING" in status:
            return f"[bold yellow]{status}[/bold yellow]"
        elif "WARM-UP" in status:
            return f"[bold blue]{status}[/bold blue]"
        else:
            return f"[dim]{status}[/dim]"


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
        
        self._cached_session_data_panel: Optional[Panel] = None
    
    def start(self) -> Live:
        """Start the live dashboard with FIXED structure that persists."""
        self._layout = self._create_fixed_layout()
        self._live = Live(self._layout, console=self.console, refresh_per_second=10)
        self._live.start()
        self._connected = True
        
        logger.info("Dashboard started - layout fixed, refresh rate 10Hz")
        return self._live
    
    def _on_new_log_event(self, log_message: str):
        """Deprecated - no longer needed."""
        pass
    
    def stop(self):
        """Stop the live dashboard."""
        if self._live:
            self._live.stop()
            self._connected = False
        self._cached_session_data_panel = None
    
    def init_session(self, session_info: Dict[str, Any]):
        """Initialize session data - called ONCE when session starts.
        
        This generates and CACHES the session data panel to avoid recalculation.
        """
        self._session_info = session_info
        # Cache the panel for the entire session
        self._cached_session_data_panel = self._create_session_data()
        
        # Update immediately
        if self._layout and self._connected:
            self._layout["session_data"].update(self._cached_session_data_panel)
            logger.info(f"Session initialized: {session_info}")
    
    def update_session_data_live(self, session_info: Dict[str, Any]):
        """Update session data and refresh display immediately.
        
        This is used to update status and other session info without caching,
        allowing real-time status changes (e.g., connecting, disconnecting).
        """
        self._session_info = session_info
        # Update immediately without caching
        if self._layout and self._connected:
            self._layout["session_data"].update(self._create_session_data())
    
    def update_session_info(self, session_info: Dict[str, Any]):
        """Update session information - ONLY stores data, doesn't trigger redraw."""
        self._session_info = session_info
    
    def update_telemetry(self, telemetry: Dict[str, Any]):
        """Update live telemetry data - ONLY stores data, doesn't trigger redraw."""
        self._current_lap_data = telemetry
    
    def add_lap(self, lap_number: int, lap_time: float, brake_bias: float = 0.5, phase: str = ""):
        """Record a completed lap with deltas, brake balance, and automatic classification.
        
        Args:
            lap_number: The lap number
            lap_time: Time for the lap in seconds
            brake_bias: Brake balance percentage (0.0-1.0)
            phase: Optional phase information
        """
        delta_prev = 0.0
        if self._lap_history:
            delta_prev = lap_time - self._lap_history[-1]['time']
        
        temp_history = self._lap_history + [{'time': lap_time}]
        all_times = [lap['time'] for lap in temp_history if lap['time'] > 0]
        best_time = min(all_times) if all_times else 0
        delta_best = lap_time - best_time
        status = LapAnalyzer.classify_lap(temp_history)
        
        self._lap_history.append({
            'lap': lap_number,
            'time': lap_time,
            'delta_best': delta_best,
            'delta_prev': delta_prev,
            'brake_bias': brake_bias,
            'status': status,
            'phase': phase
        })
        
        if len(self._lap_history) > 10:
            self._lap_history.pop(0)
        
        self.refresh_stint_history()
    
    def refresh_header(self):
        """Refresh ONLY header section (updates timestamp)."""
        if not self._live or not self._connected or not self._layout:
            return
        
        self._layout["header"].update(self._create_header())
    
    def refresh_current_stint(self):
        """Refresh ONLY current stint telemetry section.
        
        Call this every 0.5s in main loop to update live telemetry values.
        """
        if not self._live or not self._connected or not self._layout:
            return
        
        self._layout["current_stint"].update(self._create_current_stint_telemetry())
    
    def refresh_stint_history(self):
        """Refresh ONLY stint lap history section.
        
        Call this when lap is completed to update history.
        Typically triggered by add_lap() automatically.
        """
        if not self._live or not self._connected or not self._layout:
            return
        
        self._layout["stint_history"].update(self._create_stint_lap_history())
    
    def refresh_logs(self):
        """Deprecated - logs now update automatically via header.
        
        This method is kept for backward compatibility but does nothing.
        Logs are now displayed inline in the header panel.
        """
        pass
    
    def refresh_logs_footer(self):
        """Refresh ONLY logs footer section.
        
        Call this when new logs arrive to update logs display at bottom.
        """
        if not self._live or not self._connected or not self._layout:
            return
        
        self._layout["logs_footer"].update(self._create_logs_footer())
    
    def refresh(self):
        """Refresh all sections - for backward compatibility and full updates.
        
        DEPRECATED: Use specific refresh_* methods for independent updates.
        Kept for backward compatibility with existing code.
        """
        self.refresh_header()
        self.refresh_current_stint()
        self.refresh_logs_footer()
        # Note: Stint history is NOT refreshed here to avoid recalculating on every cycle
        # It's only refreshed when add_lap() is called
    
    def _create_fixed_layout(self) -> Layout:
        """Create FIXED layout: Header | Session | (Current 30% | History 70%) | Logs Footer"""
        layout = Layout()
        
        # 4-level column: header and session fixed, content flexible, logs fixed
        layout.split_column(
            Layout(name="header", size=4),
            Layout(name="session_data", size=6),
            Layout(name="content_row"),  # Flexible - expands to fill available space
            Layout(name="logs_footer", size=8)     # Fixed height for logs
        )
        
        # Split content row proportionally: Current Stint | Stint History
        # Don't use size, let Rich auto-distribute, then we'll adjust column widths in tables
        layout["content_row"].split_row(
            Layout(name="current_stint"),
            Layout(name="stint_history")
        )
        
        # Initialize all panels
        layout["header"].update(self._create_header())
        layout["session_data"].update(self._create_session_data())
        layout["current_stint"].update(self._create_current_stint_telemetry())
        layout["stint_history"].update(self._create_stint_lap_history())
        layout["logs_footer"].update(self._create_logs_footer())
        
        return layout
    
    def _create_header(self) -> Panel:
        """Create header with title, timestamp, and last WARNING/ERROR logs."""
        title = Text("🏁 iRACING TELEMETRY MONITOR", style="bold cyan", justify="center")
        timestamp = Text(datetime.now().strftime("%H:%M:%S"), style="dim", justify="center")
        
        # Filtrar solo WARNING y ERROR logs
        memory_handler = get_memory_handler()
        all_logs = memory_handler.get_logs()
        warnings_errors = [log for log in all_logs if '[WARNING]' in log or '[ERROR]' in log]
        
        # Construir contenido del header
        if warnings_errors:
            # Mostrar últimos 2 logs, truncados a 100 caracteres
            log_text = " | ".join(warnings_errors[-2:])
            if len(log_text) > 100:
                log_text = log_text[:97] + "..."
            header_content = f"{title}\n{timestamp}\n{log_text}"
        else:
            header_content = f"{title}\n{timestamp}"
        
        return Panel(
            header_content,
            border_style="cyan",
            padding=(0, 2)
        )
    
    def _create_session_data(self) -> Panel:
        """Create SESSION DATA panel with session information."""
        table = Table(show_header=False, box=None, padding=(0, 1), expand=True)
        table.add_column("Label", style="cyan")
        table.add_column("Value", style="green")
        
        # Session data with defaults
        status = self._session_info.get('status', '⏳ Esperando conexión...')
        track = self._session_info.get('track_name', '---')
        car = self._session_info.get('car_name', '---')
        driver = self._session_info.get('driver_name', '---')
        session_type = self._session_info.get('session_type', '---')
        laps_completed = self._session_info.get('laps_completed', 0)
        
        # Format values
        status_display = f"[bold cyan]{status}[/bold cyan]"
        track_display = f"[bold green]{track}[/bold green]" if track != '---' else "[dim]---[/dim]"
        car_display = f"[bold green]{car}[/bold green]" if car != '---' else "[dim]---[/dim]"
        driver_display = f"[bold blue]{driver}[/bold blue]" if driver != '---' else "[dim]---[/dim]"
        
        # Add rows in order: status first, then other data
        table.add_row("Status", status_display)
        table.add_row("Track", track_display)
        table.add_row("Car", car_display)
        table.add_row("Driver", driver_display)
        table.add_row("Session", f"[bold magenta]{session_type}[/bold magenta]")
        table.add_row("Laps", f"[bold yellow]{laps_completed}[/bold yellow]")
        
        return Panel(table, title="📊 SESSION DATA", border_style="green", padding=(0, 1))
    
    def _create_stint_lap_history(self) -> Panel:
        """Create STINT HISTORY with columns: Lap | Time | Δ Best | Δ Anterior | Brake Balance | Status"""
        table = Table(show_header=True, box=None, padding=(0, 1), expand=True)
        
        # No fixed widths - let Rich expand to fill available space
        table.add_column("Lap", style="magenta")
        table.add_column("Time", style="cyan")
        table.add_column("Δ Best", style="yellow")
        table.add_column("Δ Ant", style="white")
        table.add_column("Brake %", style="red")
        table.add_column("Status", style="green")
        
        if not self._lap_history:
            table.add_row("[dim]---[/dim]", "[dim]---[/dim]", "[dim]---[/dim]", 
                         "[dim]---[/dim]", "[dim]---[/dim]", "[dim]---[/dim]")
        else:
            for lap_data in self._lap_history[-8:]:
                lap_num = f"[magenta]{lap_data['lap']}[/magenta]"
                
                time_str = self._format_lap_time(lap_data['time'])
                lap_time = f"[cyan]{time_str}[/cyan]"
                
                delta_best = lap_data.get('delta_best', 0)
                if delta_best <= 0.05:
                    delta_best_str = "[bold green]BEST[/bold green]"
                else:
                    delta_best_str = f"[yellow]+{self._format_lap_time(delta_best)}[/yellow]"
                
                delta_prev = lap_data.get('delta_prev', 0)
                if delta_prev == 0:
                    delta_prev_str = "[dim]---[/dim]"
                elif delta_prev < 0:
                    delta_prev_str = f"[green]{self._format_lap_time(abs(delta_prev))}[/green]"
                else:
                    delta_prev_str = f"[red]+{self._format_lap_time(delta_prev)}[/red]"
                
                brake_bias = lap_data.get('brake_bias', 0.5) * 100
                brake_bias_str = f"[magenta]{brake_bias:5.1f}%[/magenta]"
                
                status = lap_data.get('status', LapAnalyzer.STATUS_WARM_UP)
                status_str = LapAnalyzer.get_status_colored(status)
                
                table.add_row(lap_num, lap_time, delta_best_str, delta_prev_str, brake_bias_str, status_str)
        
        return Panel(table, title="🔄 STINT HISTORY (MM:SS.mmm)", 
                     border_style="magenta", padding=(0, 1))
    
    def _create_current_stint_telemetry(self) -> Panel:
        """Create CURRENT STINT panel showing real-time telemetry and current status."""
        table = Table(show_header=False, box=None, padding=(0, 1), expand=True)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        speed_kmh = self._current_lap_data.get('speed_kmh', 0)
        rpm = self._current_lap_data.get('rpm', 0)
        gear = self._current_lap_data.get('gear', 0)
        throttle = self._current_lap_data.get('throttle', 0) * 100
        brake = self._current_lap_data.get('brake', 0) * 100
        brake_bias = self._current_lap_data.get('brake_bias', 0.5) * 100  # Convert to percentage
        lap_time = self._current_lap_data.get('lap_time', -1)
        fuel_level = self._current_lap_data.get('fuel_level', 0)
        
        current_status = LapAnalyzer.STATUS_WARM_UP
        if self._lap_history:
            current_status = self._lap_history[-1].get('status', LapAnalyzer.STATUS_WARM_UP)
        
        speed_style = self._get_speed_style(speed_kmh)
        gear_display = self._format_gear(gear)
        
        if lap_time < 0:
            lap_time_str = "[dim]---[/dim]"
        else:
            lap_time_str = f"[green]{self._format_lap_time(lap_time)}[/green]"
        
        table.add_row("Speed", f"[{speed_style}]{speed_kmh:6.1f} km/h[/{speed_style}]")
        table.add_row("RPM", f"[yellow]{rpm:6.0f}[/yellow]")
        table.add_row("Gear", f"[bold magenta]{gear_display}[/bold magenta]")
        table.add_row("Throttle", f"[cyan]{throttle:5.1f}%[/cyan]")
        table.add_row("Brake", f"[red]{brake:5.1f}%[/red]")
        table.add_row("Brake Balance", f"[magenta]{brake_bias:5.1f}%[/magenta]")
        table.add_row("Lap Time", lap_time_str)
        table.add_row("Fuel", f"[yellow]{fuel_level:6.2f}L[/yellow]")
        table.add_row("---", "---")
        table.add_row("Status", LapAnalyzer.get_status_colored(current_status))
        
        return Panel(table, title="⚡ CURRENT STINT", border_style="yellow", padding=(0, 1))
    
    @staticmethod
    def _format_lap_time(lap_time: float) -> str:
        """Format lap time as MM:SS.mmm.
        
        Args:
            lap_time: Lap time in seconds (can be negative or float)
        
        Returns:
            Formatted string like "02:04.418"
        """
        if lap_time < 0:
            return "---"
        
        minutes = int(lap_time) // 60
        seconds = int(lap_time) % 60
        milliseconds = int((lap_time - int(lap_time)) * 1000)
        
        return f"{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
    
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
    
    def _create_logs_footer(self) -> Panel:
        """Create logs footer panel showing latest WARNING/ERROR entries."""
        memory_handler = get_memory_handler()
        all_logs = memory_handler.get_logs()
        warnings_errors = [log for log in all_logs if '[WARNING]' in log or '[ERROR]' in log]
        
        table = Table(show_header=False, box=None, padding=(0, 1), expand=True)
        table.add_column("Log", style="dim")
        
        if not warnings_errors:
            table.add_row("[dim]No alerts[/dim]")
        else:
            # Show last 5 WARNING/ERROR logs (truncate if needed during display)
            for log in warnings_errors[-5:]:
                table.add_row(log)
        
        return Panel(table, title="📋 SYSTEM LOGS", border_style="blue", padding=(0, 1))
