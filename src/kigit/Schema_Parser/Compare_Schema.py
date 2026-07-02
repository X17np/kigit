from . import Get_Schematic as gc
from . import Symbol_Parser as sp
from . import Wire_Parser as wp
from . import Title_Parser as tp
from .Classes import Wire, Symbol, SchemaDisplaySetting

from kigit.error_handling import *

from typing import List

def get_info_from_schema(commit_hash, schema_name):
    schema, label = gc.get_schema_from_commit(commit_hash, schema_name)
    symbols = sp.parse_kicad_schematic_for_symbols(schema)
    wires = wp.parse_kicad_schematic_for_wires(schema)
    title = tp.parse_kicad_schematic_for_title_block(schema)
    return {"Wires": wires, "Symbols": symbols, "Title": title, "Label": label}



def main(commit_before, commit_after, schema_name, display_settings: SchemaDisplaySetting):
    try:
        # Validate and resolve optional commit hashes
        if commit_before is None and commit_after is not None:
            raise ValueError("Commit before cannot be None if commit after is provided.")

        # Default to HEAD vs Working Directory if no commits are specified
        if commit_before is None:
            commit_before = "HEAD"
            commit_after = None

        commit1 = get_info_from_schema(commit_before, schema_name)
        commit2 = get_info_from_schema(commit_after, schema_name)

        # TODO: Implement future schema flag logic here (display_settings.schema)

        messages = [
            format_wires(compare_wires(commit1["Wires"], commit2["Wires"]), display_settings.wire),
            format_symbols(compare_symbols(commit1["Symbols"], commit2["Symbols"]), display_settings.symbol, display_settings.symbol_details),
            format_title(compare_title(commit1["Title"], commit2["Title"]), display_settings.title)
        ]

        # Filter out empty messages and strings that only contain whitespaces
        valid_messages = [msg for msg in messages if msg and msg.strip()]
        
        # Print the comparison summary before returning
        # Temporarily even though nothing is printed MOVE WHEN REPLACING OUTPUT
        print(f"#### {commit1['Label']} vs {commit2['Label']}\n", end="")


        if not valid_messages:
            return ""

        
        valid_messages.insert(0, f"#### File: {schema_name}")

        return "\n".join(valid_messages) + "\n"

    except Exception as exc:
        print_error(f"{exc}")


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

def format_wires(changes: dict, display_setting: bool) -> str:
    if display_setting is None:
        return ""

    lines = []
    
    if changes.get("added"):
        lines.append(f"{changes['added']} Wire added")
    if changes.get("removed"):
        lines.append(f"{changes['removed']} Wire removed")
    if changes.get("moved"):
        lines.append(f"{changes['moved']} Wire positions changed")

    if not lines:
        return ""

    if display_setting is False:
        total_changes = changes.get("added", 0) + changes.get("removed", 0) + changes.get("moved", 0)
        return f"Wire Changes ({total_changes})"
        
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
    rotation_changes = 0
    footprint_changes = 0
    description_changes = 0
    in_bom_changes = 0
    on_board_changes = 0
    dnp_changes = 0
    modified_symbols = []

    for uid in common:
        old = old_map[uid]
        new = new_map[uid]

        val_changed = old.value != new.value
        pos_changed = old.position != new.position
        ref_changed = old.reference != new.reference
        rot_changed = old.rotation != new.rotation
        fp_changed = old.footprint != new.footprint
        desc_changed = old.description != new.description
        in_bom_changed = old.in_bom != new.in_bom
        on_board_changed = old.on_board != new.on_board
        dnp_changed = old.dnp != new.dnp

        if val_changed: value_changes += 1
        if pos_changed: position_changes += 1
        if ref_changed: reference_changes += 1
        if rot_changed: rotation_changes += 1
        if fp_changed: footprint_changes += 1
        if desc_changed: description_changes += 1
        if in_bom_changed: in_bom_changes += 1
        if on_board_changed: on_board_changes += 1
        if dnp_changed: dnp_changes += 1

        if any([
            val_changed, pos_changed, ref_changed, rot_changed, 
            fp_changed, desc_changed, in_bom_changed, 
            on_board_changed, dnp_changed
        ]):
            modified_symbols.append({
                "old": old,
                "new": new,
                "val_changed": val_changed,
                "pos_changed": pos_changed,
                "ref_changed": ref_changed,
                "rot_changed": rot_changed,
                "fp_changed": fp_changed,
                "desc_changed": desc_changed,
                "in_bom_changed": in_bom_changed,
                "on_board_changed": on_board_changed,
                "dnp_changed": dnp_changed
            })

    return {
        "added_count": len(added),
        "removed_count": len(removed),
        "value_changes": value_changes,
        "position_changes": position_changes,
        "reference_changes": reference_changes,
        "rotation_changes": rotation_changes,
        "footprint_changes": footprint_changes,
        "description_changes": description_changes,
        "in_bom_changes": in_bom_changes,
        "on_board_changes": on_board_changes,
        "dnp_changes": dnp_changes,
        "added": [new_map[uid] for uid in added],
        "removed": [old_map[uid] for uid in removed],
        "modified": modified_symbols
    }

def format_symbols(changes: dict, display_summary: bool, display_details: bool) -> str:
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
    if changes.get("rotation_changes"):
        lines.append(f"{changes['rotation_changes']} Symbol rotation changed")
    if changes.get("footprint_changes"):
        lines.append(f"{changes['footprint_changes']} Symbol footprint changed")
    if changes.get("description_changes"):
        lines.append(f"{changes['description_changes']} Symbol description changed")
    if changes.get("in_bom_changes"):
        lines.append(f"{changes['in_bom_changes']} Symbol in_bom status changed")
    if changes.get("on_board_changes"):
        lines.append(f"{changes['on_board_changes']} Symbol on_board status changed")
    if changes.get("dnp_changes"):
        lines.append(f"{changes['dnp_changes']} Symbol dnp status changed")

    detail_lines: List[str] = []

    for s in changes.get("removed", []):
        detail_lines.append(f"{s.value} ({s.reference}) was removed")

    for s in changes.get("added", []):
        detail_lines.append(f"{s.value} ({s.reference}) was added")

    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        prefix = f"{old.value} ({old.reference})"

        if mod.get("pos_changed"):
            detail_lines.append(f"{prefix}'s position was changed")
        if mod.get("val_changed"):
            detail_lines.append(f"{prefix}'s value was changed to {new.value}")
        if mod.get("ref_changed"):
            detail_lines.append(f"{prefix}'s reference was changed to {new.reference}")
        if mod.get("rot_changed"):
            detail_lines.append(f"{prefix}'s rotation was changed to {new.rotation}")
        if mod.get("fp_changed"):
            detail_lines.append(f"{prefix}'s footprint was changed to {new.footprint}")
        if mod.get("desc_changed"):
            detail_lines.append(f"{prefix}'s description was changed to {new.description}")
        if mod.get("in_bom_changed"):
            detail_lines.append(f"{prefix}'s in_bom status was changed to {new.in_bom}")
        if mod.get("on_board_changed"):
            detail_lines.append(f"{prefix}'s on_board status was changed to {new.on_board}")
        if mod.get("dnp_changed"):
            detail_lines.append(f"{prefix}'s dnp status was changed to {new.dnp}")

    result_parts = []
    
    if lines and display_summary is not None:
        if display_summary is False:
            total_changes = (
                changes.get("added_count", 0) + 
                changes.get("removed_count", 0) + 
                changes.get("value_changes", 0) + 
                changes.get("position_changes", 0) + 
                changes.get("reference_changes", 0) + 
                changes.get("rotation_changes", 0) + 
                changes.get("footprint_changes", 0) + 
                changes.get("description_changes", 0) + 
                changes.get("in_bom_changes", 0) + 
                changes.get("on_board_changes", 0) + 
                changes.get("dnp_changes", 0)
            )
            result_parts.append(f"Symbol Changes ({total_changes})")
        else:
            result_parts.append("Symbol Changes:\n\t" + "\n\t".join(lines))

    if detail_lines and display_details is not None:
        if display_details is False:
            result_parts.append(f"Symbol Details ({len(detail_lines)})")
        else:
            result_parts.append("Symbol Details:\n\t" + "\n\t".join(detail_lines))

    return "\n".join(result_parts)


def compare_title(old_tb, new_tb) -> dict:
    changes = {}
    
    # Compare standard string attributes
    for attr in ["title", "company", "date", "revision"]:
        old_val = getattr(old_tb, attr, None) if old_tb else None
        new_val = getattr(new_tb, attr, None) if new_tb else None
        if old_val != new_val:
            changes[attr] = (old_val, new_val)
            
    # Compare comments list attribute
    old_comments = old_tb.comments if (old_tb and old_tb.comments) else []
    new_comments = new_tb.comments if (new_tb and new_tb.comments) else []
    if old_comments != new_comments:
        changes["comments"] = (old_comments, new_comments)
        
    return changes

def format_title(changes: dict, display_setting: bool) -> str:
    if display_setting is None or not changes:
        return ""

    detail_lines = []
    fields = [
        ("title", "Title", False),
        ("company", "Company", False),
        ("date", "Date", False),
        ("revision", "Revision", False),
        ("comments", "Comments", True)
    ]
    
    for field, label, is_list in fields:
        if field in changes:
            old_val, new_val = changes[field]
            
            if field == "comments":
                if not new_val:
                    for item in old_val:
                        ident = item[0] if isinstance(item, (tuple, list)) else item
                        detail_lines.append(f"Comment {ident} was removed")
                elif not old_val:
                    for item in new_val:
                        if isinstance(item, (tuple, list)) and len(item) >= 2:
                            detail_lines.append(f"Comment{item[0]} was added: {item[1]}")
                        else:
                            detail_lines.append(f"Comment was added: {item}")
                else:
                    detail_lines.append("Comments were changed to:")
                    for item in new_val:
                        if isinstance(item, (tuple, list)) and len(item) >= 2:
                            detail_lines.append(f"\tComment {item[0]}: {item[1]}")
                        else:
                            detail_lines.append(f"\tComment: {item}")
            else:
                if new_val is None:
                    detail_lines.append(f"{label} was removed")
                elif old_val is None:
                    detail_lines.append(f"{label} was added: {new_val}")
                else:
                    detail_lines.append(f"{label} was changed to {new_val}")

    if not detail_lines:
        return ""

    if display_setting is False:
        return f"Titleblock Changes ({len(detail_lines)})"

    return "Titleblock Changes:\n\t" + "\n\t".join(detail_lines)