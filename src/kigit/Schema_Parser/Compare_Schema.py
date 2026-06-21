from . import Get_Schematic as gc
from . import Symbol_Parser as sp
from . import Wire_Parser as wp
from .Classes import Wire, Symbol

from typing import List
import sys

def get_info_from_schema(commit_hash, schema_name):
    schema = gc.get_schema_from_commit(commit_hash, schema_name)
    symbols = sp.parse_kicad_schematic_for_symbols(schema)
    wires = wp.parse_kicad_schematic_for_wires(schema)
    return {"Wires":wires,"Symbols":symbols}

    


def main(commit_before, commit_after, schema_name):
    try:
        # Validate and resolve optional commit hashes
        if commit_before is None and commit_after is not None:
            raise ValueError("Commit before cannot be None if commit after is provided.")

        if commit_before is None:
            commit_before = "origin/main"
            commit_after = None

        commit1 = get_info_from_schema(commit_before, schema_name)
        commit2 = get_info_from_schema(commit_after, schema_name)

        wire_message = format_wires(compare_wires(commit1["Wires"],commit2["Wires"]))
        if wire_message != "":
            wire_message += "\n"
        symbol_message = format_symbols(compare_symbols(commit1["Symbols"],commit2["Symbols"]))

        return wire_message + symbol_message

    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)


def compare_wires(old_wires: List[Wire], new_wires: List[Wire]) -> dict:
    old_map = {w.uuid: w for w in old_wires}
    new_map = {w.uuid: w for w in new_wires}

    old_ids = set(old_map.keys())
    new_ids = set(new_map.keys())

    common = old_ids & new_ids
    moved_count = 0

    for uuid in common:
        old_wire = old_map[uuid]
        new_wire = new_map[uuid]

        if old_wire.start != new_wire.start or old_wire.end != new_wire.end:
            moved_count += 1

    return {
        "added": len(new_ids - old_ids),
        "removed": len(old_ids - new_ids),
        "moved": moved_count
    }

def format_wires(changes: dict) -> str:
    lines = []
    
    if changes.get("added"):
        lines.append(f"{changes['added']} Wire added")
    if changes.get("removed"):
        lines.append(f"{changes['removed']} Wire removed")
    if changes.get("moved"):
        lines.append(f"{changes['moved']} Wire positions changed")

    if not lines:
        return ""
        
    return "Wire Changes:\n\t" + "\n\t".join(lines)



def compare_symbols(old_symbols: List["Symbol"], new_symbols: List["Symbol"]) -> dict:
    old_map = {s.uuid: s for s in old_symbols}
    new_map = {s.uuid: s for s in new_symbols}

    old_ids = set(old_map.keys())
    new_ids = set(new_map.keys())

    added = new_ids - old_ids
    removed = old_ids - new_ids
    common = old_ids & new_ids

    value_changes = 0
    position_changes = 0
    reference_changes = 0
    modified_symbols = []

    for uid in common:
        old = old_map[uid]
        new = new_map[uid]

        val_changed = old.value != new.value
        pos_changed = old.position != new.position
        ref_changed = old.reference != new.reference

        if val_changed:
            value_changes += 1
        if pos_changed:
            position_changes += 1
        if ref_changed:
            reference_changes += 1

        if val_changed or pos_changed or ref_changed:
            modified_symbols.append({
                "old": old,
                "new": new,
                "val_changed": val_changed,
                "pos_changed": pos_changed,
                "ref_changed": ref_changed
            })

    return {
        "added_count": len(added),
        "removed_count": len(removed),
        "value_changes": value_changes,
        "position_changes": position_changes,
        "reference_changes": reference_changes,
        "added": [new_map[uid] for uid in added],
        "removed": [old_map[uid] for uid in removed],
        "modified": modified_symbols
    }

def format_symbols(changes: dict) -> str:
    lines: List[str] = []

    if changes.get("added_count"):
        lines.append(f"{changes['added_count']} Symbol added")
    if changes.get("removed_count"):
        lines.append(f"{changes['removed_count']} Symbol removed")
    if changes.get("value_changes"):
        lines.append(f"{changes['value_changes']} Symbol value changed")
    if changes.get("position_changes"):
        lines.append(f"{changes['position_changes']} Symbol position changed")
    if changes.get("reference_changes"):
        lines.append(f"{changes['reference_changes']} Symbol reference changed")

    if not lines:
        return ""

    result = "Symbol Changes:\n\t" + "\n\t".join(lines)
    detail_lines: List[str] = []

    for s in changes.get("removed", []):
        detail_lines.append(f"{s.value} ({s.reference}) was removed")

    for s in changes.get("added", []):
        detail_lines.append(f"{s.value} ({s.reference}) was added")

    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        prefix = f"{old.value} ({old.reference})"

        if mod["pos_changed"]:
            detail_lines.append(f"{prefix}'s position was changed")
        if mod["val_changed"]:
            detail_lines.append(f"{prefix}'s value was changed to {new.value}")
        if mod["ref_changed"]:
            detail_lines.append(f"{prefix}'s reference was changed to {new.reference}")

    if detail_lines:
        result += "\nSymbol Details:\n\t" + "\n\t".join(detail_lines)

    return result


