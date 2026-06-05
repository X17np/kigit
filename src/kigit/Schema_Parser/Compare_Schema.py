import Get_Schematic as gc
import Symbol_Parser as sp
import Wire_Parser as wp
from Classes import Wire,Symbol

from typing import List

def get_info_from_schema(commit_hash, schema_name):
    print("Debug: ",commit_hash, schema_name)
    schema = gc.get_schema_from_commit(commit_hash, schema_name)
    #print(schema)

    symbols = sp.parse_kicad_schematic_for_symbols(schema)
    for symbol in symbols:
        print(symbol.value, symbol.reference, symbol.position)
    
    wires = wp.parse_kicad_schematic_for_wires(schema)
    for wire in wires:
        print(wire.uuid, wire.start, wire.end)

    return [symbols,wires]

def main(commit_before, commit_after, schema_name):
    # commit hash = None heißt dass er die jetzige datei nimmt
    '''
    commit1 = get_info_from_schema(commit_before, schema_name)
    commit2 = get_info_from_schema(commit_after, schema_name)
    '''
    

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
    return "Wire Changes:\n\t" + "\n\t".join(changes) + "\n"


def compare_symbols(old_symbols: List["Symbol"], new_symbols: List["Symbol"], detailed: bool = False) -> str:

    old_map = {s.reference: s for s in old_symbols}
    new_map = {s.reference: s for s in new_symbols}

    old_refs = set(old_map.keys())
    new_refs = set(new_map.keys())

    added = new_refs - old_refs
    removed = old_refs - new_refs
    common = old_refs & new_refs

    lines: List[str] = []

    # --------------------
    # ADDED
    # --------------------
    if detailed:
        for ref in added:
            s = new_map[ref]
            lines.append(f'{s.value} was added ({ref})')
    else:
        if added:
            lines.append(f"{len(added)} Symbol were added")

    # --------------------
    # REMOVED
    # --------------------
    if detailed:
        for ref in removed:
            s = old_map[ref]
            lines.append(f'{s.value} was removed ({ref})')
    else:
        if removed:
            lines.append(f"{len(removed)} Symbol were removed")

    # --------------------
    # CHANGES
    # --------------------
    value_changes = []
    position_changes = []

    for ref in common:
        old = old_map[ref]
        new = new_map[ref]

        if old.value != new.value:
            if detailed:
                lines.append(
                    f'value changed from {old.value} -> {new.value} ({ref})'
                )
            else:
                value_changes.append(ref)

        if old.position != new.position:
            if detailed:
                lines.append(
                    f'{new.value} position was changed ({ref})'
                )
            else:
                position_changes.append(ref)

    # Summary mode aggregation
    if not detailed:
        if value_changes:
            lines.append(f"{len(value_changes)} Symbol value were changed")
        if position_changes:
            lines.append(f"{len(position_changes)} Symbol position were changed")

    # --------------------
    # FINAL OUTPUT
    # --------------------
    if not lines:
        return ""

    return "Symbol Changes:\n\t" + "\n\t".join(lines)



commit1 = get_info_from_schema(None, "test")

commit2 = get_info_from_schema(None, "test2")

print(compare_wires(commit1[1],commit2[1]), end="")
print("t")
print(compare_symbols(commit1[0],commit2[0],False),end="")
print("t")
print(compare_symbols(commit1[0],commit2[0],True),end="")
print("t")
