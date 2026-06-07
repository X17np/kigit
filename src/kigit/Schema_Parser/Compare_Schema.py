from . import Get_Schematic as gc
from . import Symbol_Parser as sp
from . import Wire_Parser as wp
from .Classes import Wire, Symbol

from typing import List
import sys

def get_info_from_schema(commit_hash, schema_name):
    try:
        schema = gc.get_schema_from_commit(commit_hash, schema_name)
        #print(schema)

        symbols = sp.parse_kicad_schematic_for_symbols(schema)
        #for symbol in symbols:
            #print(symbol.value, symbol.reference, symbol.position)
        
        wires = wp.parse_kicad_schematic_for_wires(schema)
        #for wire in wires:
            #print(wire.uuid, wire.start, wire.end)

        return {"Wires":wires,"Symbols":symbols}
    
    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)


def main(commit_before, commit_after, schema_name):
    # commit hash = None heißt dass er die jetzige datei nimmt

    commit1 = get_info_from_schema(commit_before, schema_name)
    commit2 = get_info_from_schema(commit_after, schema_name)

    wire_message = compare_wires(commit1["Wires"],commit2["Wires"])
    if wire_message != "":
        wire_message += "\n"
    symbol_message = compare_symbols(commit1["Symbols"],commit2["Symbols"])

    return wire_message + symbol_message


def compare_wires(old_wires: List[Wire], new_wires: List[Wire]) -> List[str]:
    changes = []

    old_map = {w.uuid: w for w in old_wires}
    new_map = {w.uuid: w for w in new_wires}

    old_ids = set(old_map.keys())
    new_ids = set(new_map.keys())

    # Added wires
    added = new_ids - old_ids
    if added:
        changes.append(f"{len(added)} Wire added")

    # Removed wires
    removed = old_ids - new_ids
    if removed:
        changes.append(f"{len(removed)} Wire removed")

    # Potentially moved wires (exist in both)
    common = old_ids & new_ids
    moved_count = 0

    for uuid in common:
        old_wire = old_map[uuid]
        new_wire = new_map[uuid]

        if old_wire.start != new_wire.start or old_wire.end != new_wire.end:
            moved_count += 1

    if moved_count:
        changes.append(f"{moved_count} Wire positions changed")

    if not changes:
        return ""
    return "Wire Changes:\n\t" + "\n\t".join(changes)


def compare_symbols(old_symbols: List["Symbol"], new_symbols: List["Symbol"]) -> str:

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

    # --------------------
    # CHANGES
    # --------------------
    for uid in common:
        old = old_map[uid]
        new = new_map[uid]

        if old.value != new.value:
            value_changes += 1

        if old.position != new.position:
            position_changes += 1

        # reference change detection
        if old.reference != new.reference:
            reference_changes += 1

    # --------------------
    # OUTPUT
    # --------------------
    lines: List[str] = []

    if added:
        lines.append(f"{len(added)} Symbol added")

    if removed:
        lines.append(f"{len(removed)} Symbol removed")

    if value_changes:
        lines.append(f"{value_changes} Symbol value changed")

    if position_changes:
        lines.append(f"{position_changes} Symbol position changed")

    if reference_changes:
        lines.append(f"{reference_changes} Symbol reference changed")

    if not lines:
        return ""

    result = "Symbol Changes:\n\t" + "\n\t".join(lines)

    # --------------------
    # DETAIL BLOCK
    # --------------------
    detail_lines: List[str] = []

    # removed
    for uid in removed:
        s = old_map[uid]
        detail_lines.append(f"{s.value} ({s.reference}) was removed")

    # added
    for uid in added:
        s = new_map[uid]
        detail_lines.append(f"{s.value} ({s.reference}) was added")

    # modified
    for uid in common:
        old = old_map[uid]
        new = new_map[uid]

        prefix = f"{old.value} ({old.reference})"

        if old.position != new.position:
            detail_lines.append(f"{prefix}'s position was changed")

        if old.value != new.value:
            detail_lines.append(f"{prefix}'s value was changed to {new.value}")

        if old.reference != new.reference:
            detail_lines.append(f"{prefix}'s reference was changed to {new.reference}")

    if detail_lines:
        result += "\nSymbol Details:\n\t" + "\n\t".join(detail_lines)

    return result


