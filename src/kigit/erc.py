import subprocess
import re
from kigit.error_handling import *

def extract_erc(file: str) -> dict:
    try:
        assert type(file) == str, "input for function extract_erc must be a string"

        schema = file + ".kicad_sch"
        report = file + "-erc.rpt"

        cmd = [
            "kicad-cli",
            "sch",
            "erc",
            "--exit-code-violations",
            schema
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)


        if result.returncode == 0:
            return {
                "total_messages": 0,
                "error_count": 0,
                "warning_count": 0
            }

        else:
            with open(report, "r") as file:
                for line in file:
                    line = line.strip()
                    match = re.search(r'ERC messages:\s*(\d+)\s+Errors\s+(\d+)\s+Warnings\s+(\d+)', line)
                    if match:
                        return {
                            "total_messages": int(match.group(1)),
                            "error_count": int(match.group(2)),
                            "warning_count": int(match.group(3))
                        }
                return {}
    
    except FileNotFoundError:
        print_error("kicad-cli execution failed. Please verify that it is available in your system PATH.")
        return ""

    