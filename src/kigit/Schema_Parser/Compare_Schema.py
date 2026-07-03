from . import Get_Schematic as gc
from . import Symbol_Parser as sp
from . import Wire_Parser as wp
from . import Title_Parser as tp
from .Classes import Wire, Symbol, SchemaDisplaySetting

from kigit.error_handling import *

from typing import List

from rich.console import Console
from rich.table import Table
from rich.box import SQUARE
from rich.markup import escape

def get_info_from_schema(commit_hash, schema_name):
    schema, label = gc.get_schema_from_commit(commit_hash, schema_name)
    symbols = sp.parse_kicad_schematic_for_symbols(schema)
    wires = wp.parse_kicad_schematic_for_wires(schema)
    title = tp.parse_kicad_schematic_for_title_block(schema)
    return {"Wires": wires, "Symbols": symbols, "Title": title, "Label": label}



def compare_commits(commit_before, commit_after, schema_name, display_settings: SchemaDisplaySetting):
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

        # 1. Print the single-line header table first
        from rich.box import SQUARE
        console = Console()
        header_table = Table(box=SQUARE, border_style="cyan", show_header=False)
        header_table.add_column("Summary")
        
        # Combine everything into a single line within one cell
        label1_safe = escape(commit1['Label'])
        label2_safe = escape(commit2['Label'])
        
        full_header_text = f"[white]{schema_name}[/white]   [grey50]{label1_safe} (old) -> {label2_safe} (new)[/grey50]"
        header_table.add_row(full_header_text)
        console.print(header_table)

        # 2. Print the symbols table right after the info table
        format_symbols(compare_symbols(commit1["Symbols"], commit2["Symbols"]), display_settings.symbol, display_settings.symbol_details)

        # 3. Process the remaining regular output modules
        messages = [
            format_wires(compare_wires(commit1["Wires"], commit2["Wires"]), display_settings.wire),
            format_title(compare_title(commit1["Title"], commit2["Title"]), display_settings.title)
        ]

        # Filter out empty messages and strings that only contain whitespaces
        valid_messages = [msg for msg in messages if msg and msg.strip()]
        
        if not valid_messages:
            return "" # end without output

        valid_messages.insert(0, f"#### File: {schema_name}")

        print("\n".join(valid_messages), end="\n")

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
    console = Console()

    # Calculate metrics for the header
    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    modified_count = len(changes.get("modified", []))
    
    val_changes = changes.get("value_changes", 0)
    pos_changes = changes.get("position_changes", 0)
    ref_changes = changes.get("reference_changes", 0)
    rot_changes = changes.get("rotation_changes", 0)
    fp_changes = changes.get("footprint_changes", 0)
    desc_changes = changes.get("description_changes", 0)
    
    attr_changes = (
        changes.get("in_bom_changes", 0) + 
        changes.get("on_board_changes", 0) + 
        changes.get("dnp_changes", 0)
    )
    
    total_changes = added_count + removed_count + modified_count

    # Print summary header
    if total_changes > 0:
        metrics = []
        if val_changes > 0: metrics.append(f"{val_changes} val")
        if pos_changes > 0: metrics.append(f"{pos_changes} pos")
        if ref_changes > 0: metrics.append(f"{ref_changes} ref")
        if rot_changes > 0: metrics.append(f"{rot_changes} rot")
        if fp_changes > 0: metrics.append(f"{fp_changes} footp")
        if desc_changes > 0: metrics.append(f"{desc_changes} desc")
        if attr_changes > 0: metrics.append(f"{attr_changes} status")
        
        metrics_str = f"[grey50], [/grey50][gold3]{', '.join(metrics)}[/gold3]" if metrics else ""
        
        header_str = (
            f"[bold][white]SYMBOLS[/white][/bold][grey50] ({total_changes} Changed: [/grey50]"
            f"[green]+{added_count}[/green] "
            f"[red]-{removed_count}[/red] "
            f"[gold3]~{modified_count}[/gold3]"
            f"{metrics_str}[grey50])[/grey50]"
        )
        console.print(header_str)

    if not display_details or total_changes == 0:
        return ""

    # Build the Rich Table with gray borders
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", width=3, justify="center")
    table.add_column("[grey50]Ref[/grey50]")
    table.add_column("[grey50]Value[/grey50]")
    table.add_column("[grey50]Change[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    # 1. Removed Symbols
    for s in changes.get("removed", []):
        table.add_row(
            "[red]-[/red]", 
            f"[red]{s.reference}[/red]", 
            f"{s.value}", 
            "removed",
            "[red]old[/red]", 
            "-"
        )

    # 2. Added Symbols
    for s in changes.get("added", []):
        table.add_row(
            "[green]+[/green]", 
            f"[green]{s.reference}[/green]", 
            f"{s.value}", 
            "added",
            "-", 
            "[green]new[/green]"
        )

    # 3. Modified Symbols
    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        # Collect individual changes for this component
        mod_list = []
        
        if mod.get("ref_changed"):
            mod_list.append(("reference", str(old.reference), str(new.reference)))
        if mod.get("val_changed"):
            mod_list.append(("value", str(old.value), str(new.value)))
        if mod.get("pos_changed"):
            mod_list.append(("position", str(old.position).replace("(", "").replace(")", ""), str(new.position).replace("(", "").replace(")", "")))
        if mod.get("rot_changed"):
            old_rot = str(old.rotation)
            new_rot = str(new.rotation)
            mod_list.append(("rotation", old_rot[:-2] if old_rot.endswith(".0") else old_rot, new_rot[:-2] if new_rot.endswith(".0") else new_rot))
        if mod.get("fp_changed"):
            mod_list.append(("footprint", str(old.footprint), str(new.footprint)))
        if mod.get("desc_changed"):
            mod_list.append(("description", str(old.description), str(new.description)))
        if mod.get("dnp_changed"):
            mod_list.append(("dnp", "true" if old.dnp else "false", "true" if new.dnp else "false"))
        if mod.get("in_bom_changed"):
            mod_list.append(("in bom", "true" if old.in_bom else "false", "true" if new.in_bom else "false"))
        if mod.get("on_board_changed"):
            mod_list.append(("on board", "true" if old.on_board else "false", "true" if new.on_board else "false"))

        # Add rows for each changed attribute
        for i, (ctype, old_val, new_val) in enumerate(mod_list):
            # Only display general info on the first row of a component's changes
            if i == 0:
                symbol_mark = "[gold3]~[/gold3]"
                ref_str = f"[italic][gold3]~{new.reference}[/gold3][/italic]" if mod.get("ref_changed") else f"[gold3]{old.reference}[/gold3]"
                val_str = f"[italic][gold3]~{new.value}[/gold3][/italic]" if mod.get("val_changed") else f"{old.value}"
            else:
                symbol_mark = ""
                ref_str = ""
                val_str = ""
                
            # Formatting Old State (white/default) and New State (brown/gold3)
            # Ensure empty attributes are explicitly marked with "-"
            final_old_val = old_val if old_val.strip() else "-"
            final_new_val = new_val if new_val.strip() else "-"
            
            # Apply specific colors for added/removed values in modified lines
            if final_old_val == "-" and final_new_val != "-":
                styled_old = final_old_val
                styled_new = f"[green]{final_new_val}[/green]"
            elif final_old_val != "-" and final_new_val == "-":
                styled_old = f"[red]{final_old_val}[/red]"
                styled_new = f"[white]{final_new_val}[/white]"
            else:
                # Compare string changes for specific properties
                if ctype in ["value", "reference", "footprint", "description"]:
                    diff_idx = 0
                    min_len = min(len(final_old_val), len(final_new_val))
                    while diff_idx < min_len and final_old_val[diff_idx] == final_new_val[diff_idx]:
                        diff_idx += 1
                    
                    if diff_idx < len(final_new_val):
                        # If there is new text, color it brown and keep old text completely white
                        styled_new = f"{final_new_val[:diff_idx]}[gold3]{final_new_val[diff_idx:]}[/gold3]"
                        styled_old = final_old_val
                    else:
                        # If there is no new text but missing old text, color the missing part red
                        styled_new = final_new_val
                        if diff_idx < len(final_old_val):
                            styled_old = f"{final_old_val[:diff_idx]}[red]{final_old_val[diff_idx:]}[/red]"
                        else:
                            styled_old = final_old_val
                else:
                    styled_old = final_old_val
                    styled_new = f"[gold3]{final_new_val}[/gold3]"
            
            table.add_row(
                symbol_mark, 
                ref_str, 
                val_str, 
                ctype, 
                styled_old, 
                styled_new
            )

    console.print(table)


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