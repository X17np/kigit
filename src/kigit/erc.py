import subprocess
import re
from kigit.error_handling import *

def extract_erc(file: str) -> str:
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
            return "ERC: completed successfully. No errors or warnings found.\n"

        else:
            with open(report, "r") as file:
                for line in file:
                    line = line.strip()
                    match = re.search(r'ERC messages:\s*(\d+)\s+Errors\s+(\d+)\s+Warnings\s+(\d+)', line)
                    if match:
                        result = (f"ERC:\n"
                                  f"\tTotal Messages: {int(match.group(1))}\n"
                                  f"\tErrors: {int(match.group(2))}\n"
                                  f"\tWarnings: {int(match.group(3))}\n"
                                  f"Report file created: {report}\n")
                        return result
                return ""

    except FileNotFoundError:
        print_error("kicad-cli execution failed. Please verify that it is available in your system PATH.")
        return ""

