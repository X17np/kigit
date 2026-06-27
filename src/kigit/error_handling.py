import sys

def print_error(message: str) -> None:
    # Print the error message in red using ANSI escape sequences
    print(f"\033[91mError: {message}\033[0m")
    sys.exit(1)