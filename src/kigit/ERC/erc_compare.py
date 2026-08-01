from kigit.ERC.Copy_Schema import get_schema_for_erc
from kigit.ERC.erc import extract_erc

import tempfile
import re
import os
from typing import List, Dict, Tuple


SYMBOL_REF_RE = re.compile(r"Symbol\s+(?P<ref>[#A-Za-z0-9_./+-]+)")


def _extract_symbol_ref(details: list[str]) -> str | None:
    """
    Try to extract a symbol reference from ERC detail lines.

    Examples:
        '... Symbol U1 Pin 1 [..]' -> 'U1'
        '... Symbol #PWR032 [..]'   -> '#PWR032'
    """
    for line in details:
        match = SYMBOL_REF_RE.search(line)
        if match:
            return match.group("ref")
    return None


def erc_compare(commit1: str | None, commit2: str | None, file_path: str):
    """
    If commit is None, just run ERC on the working file.
    Otherwise compare ERC results for the file at `commit` vs the working tree.
    """
    if commit1 is None:
        return extract_erc(file_path)
    if commit2 is None:
        temp_schematic = get_schema_for_erc(commit1, file_path)

        fd, temp_file_path = tempfile.mkstemp(suffix=".kicad_sch")
        os.close(fd)

        try:
            with open(temp_file_path, "w", encoding="utf-8") as f:
                f.write(temp_schematic)

            # Run ERC to generate the .erc-rpt files
            extract_erc(temp_file_path)
            extract_erc(file_path)

            old_report_path = temp_file_path.replace(".kicad_sch", "-erc.rpt")
            new_report_path = file_path.replace(".kicad_sch", "-erc.rpt")

            return compare_erc_reports(old_report_path, new_report_path)
        finally:
            try:
                os.remove(temp_file_path)
            except FileNotFoundError:
                pass
    else:
        temp_schematic1 = get_schema_for_erc(commit1, file_path)
        temp_schematic2 = get_schema_for_erc(commit2, file_path)

        fd, temp_file_path1 = tempfile.mkstemp(suffix=".kicad_sch")
        os.close(fd)

        fd, temp_file_path2 = tempfile.mkstemp(suffix=".kicad_sch")
        os.close(fd)

        try:
            with open(temp_file_path1, "w", encoding="utf-8") as f:
                f.write(temp_schematic1)

            with open(temp_file_path2, "w", encoding="utf-8") as f:
                f.write(temp_schematic2)

            extract_erc(temp_file_path1)
            extract_erc(temp_file_path2)

            old_report_path = temp_file_path1.replace(".kicad_sch", "-erc.rpt")
            new_report_path = temp_file_path2.replace(".kicad_sch", "-erc.rpt")

            return compare_erc_reports(old_report_path, new_report_path)
        finally:
            try:
                os.remove(temp_file_path1)
            except FileNotFoundError:
                pass
            try:
                os.remove(temp_file_path2)
            except FileNotFoundError:
                pass

def parse_erc_report(report_path: str) -> List[dict]:
    """
    Parse a KiCad .erc-rpt file into a list of findings.

    Each finding is returned as:
    {
        "severity": "error" | "warning",
        "rule": "power_pin_not_driven",
        "message": "Input Power pin not driven by any Output Power pins",
        "symbol_ref": "U1",
        "details": [
            "@(81.28 mm, 115.57 mm): Symbol U1 Pin 1 [V_{CCA}, Power input, Line]",
            ...
        ]
    }
    """
    findings = []
    current = None

    rule_re = re.compile(r"^\[(?P<rule>[^\]]+)\]:\s*(?P<message>.*)$")
    severity_re = re.compile(r"^\s*;\s*(?P<severity>error|warning)\s*$", re.IGNORECASE)

    with open(report_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.rstrip("\n")
            stripped = line.strip()

            if (
                not stripped
                or stripped.startswith("ERC report (")
                or stripped.startswith("Report includes:")
                or stripped.startswith("** ERC messages:")
                or stripped.startswith("** Ignored checks:")
                or stripped.startswith("- ")
                or stripped.startswith("***** Sheet")
            ):
                continue

            rule_match = rule_re.match(stripped)
            if rule_match:
                current = {
                    "severity": None,
                    "rule": rule_match.group("rule"),
                    "message": rule_match.group("message").strip(),
                    "details": [],
                    "symbol_ref": None,
                }
                findings.append(current)
                continue

            sev_match = severity_re.match(stripped)
            if sev_match and current is not None:
                current["severity"] = sev_match.group("severity").lower()
                continue

            if current is not None:
                current["details"].append(stripped)
                if current["symbol_ref"] is None:
                    current["symbol_ref"] = _extract_symbol_ref([stripped])

    findings = [f for f in findings if f.get("severity") in {"error", "warning"}]
    return findings


def _finding_key(finding: dict) -> Tuple:
    """
    Compare primarily by symbol reference, then rule/message/severity.

    This treats the same issue on the same symbol as the same finding,
    even if coordinate text shifts a little.
    """
    return (
        finding.get("symbol_ref"),
        finding["severity"],
        finding["rule"],
        finding["message"],
    )


def compare_erc_reports(old_report_path: str, new_report_path: str) -> Dict[str, List[dict]]:
    """
    Compare two KiCad ERC reports and return:
    - fixed_errors
    - fixed_warnings
    - new_errors
    - new_warnings
    """
    old_findings = parse_erc_report(old_report_path)
    new_findings = parse_erc_report(new_report_path)

    old_map = {_finding_key(f): f for f in old_findings}
    new_map = {_finding_key(f): f for f in new_findings}

    old_keys = set(old_map)
    new_keys = set(new_map)

    fixed = [old_map[k] for k in old_keys - new_keys]
    added = [new_map[k] for k in new_keys - old_keys]

    return {
        "fixed_errors": [f for f in fixed if f["severity"] == "error"],
        "fixed_warnings": [f for f in fixed if f["severity"] == "warning"],
        "new_errors": [f for f in added if f["severity"] == "error"],
        "new_warnings": [f for f in added if f["severity"] == "warning"],
    }


def format_erc_diff(diff: Dict[str, List[dict]]) -> str:
    """
    Pretty-print the ERC diff in a human-readable format.
    """
    lines = []

    def emit_section(title: str, items: List[dict]):
        lines.append(f"{title} ({len(items)}):")
        if not items:
            lines.append("  None")
            return
        for item in items:
            ref = item.get("symbol_ref")
            ref_text = f" [{ref}]" if ref else ""
            lines.append(f"  -{ref_text} [{item['rule']}] {item['message']}")
            for detail in item.get("details", []):
                lines.append(f"    {detail}")

    emit_section("Fixed errors", diff["fixed_errors"])
    emit_section("Fixed warnings", diff["fixed_warnings"])
    emit_section("New errors", diff["new_errors"])
    emit_section("New warnings", diff["new_warnings"])

    return "\n".join(lines)
