#!/usr/bin/env python3
"""
iRacing Telemetry Analysis Engine
Entry point for the application.
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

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
    console.print("[bold cyan]→[/bold cyan] Ready for data ingestion")
    console.print()
    
    # System info table
    info_table = Table(title="System Status", show_header=True, header_style="bold magenta")
    info_table.add_column("Component", style="cyan", width=25)
    info_table.add_column("Status", style="green", width=30)
    
    info_table.add_row("Core Domain Logic", "[yellow]Placeholder[/yellow]")
    info_table.add_row("iRacing Adapter", "[yellow]Placeholder[/yellow]")
    info_table.add_row("Terminal UI", "[yellow]Placeholder[/yellow]")
    info_table.add_row("Data Models", "[green]Ready[/green]")
    info_table.add_row("Configuration", "[green]Ready[/green]")
    
    console.print(info_table)
    console.print()
    
    # Next steps
    console.print("[bold]📖 Next Steps:[/bold]")
    console.print("  • Review [cyan]config/standards.md[/cyan] for architecture principles")
    console.print("  • Explore [cyan]src/shared/models[/cyan] for data model structure")
    console.print("  • Check [cyan]README.md[/cyan] for project roadmap")
    console.print()
    
    console.print("[bold green]✓ System boot complete![/bold green]")


if __name__ == "__main__":
    main()
