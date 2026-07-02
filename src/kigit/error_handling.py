import sys
from rich.console import Console

def print_error(message: str) -> None:
    # Print the error message in red using rich for cross-platform support
    
    console = Console(stderr=True)
    console.print(f"[bold red]Error:[/bold red] [red]{message}[/red]")
    sys.exit(1)