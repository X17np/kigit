import subprocess
import re
import shutil
import os
from kigit.error_handling import *

def extract_erc(file: str) -> str:
    try:
        assert isinstance(file, str), "input for function extract_erc must be a string"

        if file.endswith(".kicad_sch"):
            schema = os.path.abspath(file)
            # Remove the last 10 characters (".kicad_sch") and append "-erc.rpt"
            report = os.path.abspath(file[:-10] + "-erc.rpt")
        else:
            schema = os.path.abspath(file + ".kicad_sch")
            report = os.path.abspath(file + "-erc.rpt")

        if shutil.which("kicad-cli"):
            base_cmd = ["kicad-cli"]
        elif shutil.which("flatpak"):
            base_cmd = ["flatpak", "run", "--filesystem=host", "--command=kicad-cli", "org.kicad.KiCad"]
        else:
            print_error("Neither 'kicad-cli' nor 'flatpak' were found. Please verify KiCad is installed and in your PATH.")
            return ""

        cmd = base_cmd + [
            "sch",
            "erc",
            "--exit-code-violations",
            "--output", report,
            schema
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            return "ERC: completed successfully. No errors or warnings found.\n"
        else:
            if not os.path.exists(report):
                if "flatpak" in base_cmd and (result.returncode == 2 or "not installed" in result.stderr.lower()):
                    print_error("Flatpak is installed, but org.kicad.KiCad was not found.")
                else:
                    print_error(f"ERC failed to run or generate a report. Error:\n{result.stderr}")
                return ""
            with open(report, "r") as report_file:
                for line in report_file:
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

    except Exception as e:
        print_error(f"ERC failed unexpectedly: {str(e)}")
        return ""

