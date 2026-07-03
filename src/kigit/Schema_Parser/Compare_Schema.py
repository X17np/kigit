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

# Zentrale Farbvariable für Modifikationen (Standard: "gold3" / Braun)
COLOR_MODIFIED = "yellow"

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

        # Pre-calculate changes to check if anything has changed globally
        symbols_changes = compare_symbols(commit1["Symbols"], commit2["Symbols"])
        wires_changes = compare_wires(commit1["Wires"], commit2["Wires"])
        title_changes = compare_title(commit1["Title"], commit2["Title"])

        has_symbol_changes = (symbols_changes.get("added_count", 0) + symbols_changes.get("removed_count", 0) + len(symbols_changes.get("modified", []))) > 0
        has_wire_changes = (wires_changes.get("added_count", 0) + wires_changes.get("removed_count", 0) + wires_changes.get("moved_count", 0)) > 0
        has_title_changes = len(title_changes) > 0

        # Skip all printing if there are absolutely no changes
        if not (has_symbol_changes or has_wire_changes or has_title_changes):
            return

        # 1. Print the single-line header table first
        console = Console()
        header_table = Table(box=SQUARE, border_style="cyan", show_header=False)
        header_table.add_column("Summary")
        
        # Combine everything into a single line within one cell
        label1_safe = escape(commit1['Label'])
        label2_safe = escape(commit2['Label'])
        
        full_header_text = f"[white]{schema_name}[/white]   [grey50]{label1_safe} (old) -> {label2_safe} (new)[/grey50]"
        header_table.add_row(full_header_text)
        console.print(header_table)

        # 2. Print structural tables according to display settings and calculated changes
        format_symbols(symbols_changes, display_settings)  # Übergibt jetzt das komplette Objekt
        format_wires(wires_changes, display_settings.wire)
        format_title(title_changes, display_settings.title)

    except Exception as exc:
        print_error(f"{exc}")


def compare_wires(old_wires: List[Wire], new_wires: List[Wire]) -> dict:
    old_map = {w.uuid: w for w in old_wires}
    new_map = {w.uuid: w for w in new_wires}

    old_ids = set(old_map.keys())
    new_ids = set(new_map.keys())

    added = [new_map[uuid] for uuid in (new_ids - old_ids)]
    removed = [old_map[uuid] for uuid in (old_ids - new_ids)]
    moved = []

    for uuid in (old_ids & new_ids):
        old_wire = old_map[uuid]
        new_wire = new_map[uuid]
        if old_wire.start != new_wire.start or old_wire.end != new_wire.end:
            moved.append((old_wire, new_wire))

    return {
        "added_count": len(added),
        "removed_count": len(removed),
        "moved_count": len(moved),
        "added": added,
        "removed": removed,
        "moved": moved
    }

def format_wires(changes: dict, display_setting: bool) -> str:
    if not changes or display_setting is None:
        return ""

    console = Console()
    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    moved_count = changes.get("moved_count", 0)
    total_changes = added_count + removed_count + moved_count

    if total_changes == 0:
        return ""

    # Print summary header
    header_str = (
        f"[bold][white]WIRES[/white][/bold][grey50] ({added_count+removed_count+moved_count} Changed: [/grey50]"
        f"[green]+{added_count}[/green] "
        f"[red]-{removed_count}[/red] "
        f"[{COLOR_MODIFIED}]~{moved_count}[/{COLOR_MODIFIED}][grey50])[/grey50]"
    )
    console.print(header_str)

    # Return early if detailed view is collapsed
    if not display_setting:
        return ""

    # Build detailed wires table with '#' column
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", justify="center")
    table.add_column("[grey50]uuid[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    # Helper to clean brackets from position formats
    def clean_coord(coord):
        return str(coord).replace("(", "").replace(")", "")

    # Helper to highlight only the modified parts (X or Y) of a coordinate tuple
    def format_coord_diff(old_c, new_c):
        # Extract x and y components safely supporting properties or index access
        old_x = old_c.x if hasattr(old_c, "x") else old_c[0]
        old_y = old_c.y if hasattr(old_c, "y") else old_c[1]
        new_x = new_c.x if hasattr(new_c, "x") else new_c[0]
        new_y = new_c.y if hasattr(new_c, "y") else new_c[1]

        x_str = f"[{COLOR_MODIFIED}]{new_x}[/{COLOR_MODIFIED}]" if old_x != new_x else str(new_x)
        y_str = f"[{COLOR_MODIFIED}]{new_y}[/{COLOR_MODIFIED}]" if old_y != new_y else str(new_y)
        return f"{x_str}, {y_str}"

    # 1. Removed Wires (Arrow stays white, old coordinates red)
    for w in changes.get("removed", []):
        st = clean_coord(w.start)
        en = clean_coord(w.end)
        table.add_row("[red]-[/red]", str(w.uuid), f"[red]{st}[/red] -> [red]{en}[/red]", "-")

    # 2. Added Wires (Arrow stays white, new coordinates green)
    for w in changes.get("added", []):
        st = clean_coord(w.start)
        en = clean_coord(w.end)
        table.add_row("[green]+[/green]", str(w.uuid), "-", f"[green]{st}[/green] -> [green]{en}[/green]")

    # 3. Moved Wires (Only changed coordinate components styled on 'new' side)
    for old_w, new_w in changes.get("moved", []):
        old_st = clean_coord(old_w.start)
        old_en = clean_coord(old_w.end)
        
        # Compare and highlight components dynamically
        new_st = format_coord_diff(old_w.start, new_w.start)
        new_en = format_coord_diff(old_w.end, new_w.end)
        
        arrow = " -> "

        old_str = f"{old_st}{arrow}{old_en}"
        new_str = f"{new_st}{arrow}{new_en}"

        table.add_row(f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]", str(old_w.uuid), old_str, new_str)

    console.print(table)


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

def format_symbols(changes: dict, display_settings: SchemaDisplaySetting) -> str:
    if display_settings is None:
        return ""

    console = Console()

    # Calculate metrics for the header (Bleibt ungefiltert für den globalen Overview)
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

    if total_changes == 0:
        return ""

    # Print summary header
    metrics = []
    if val_changes > 0: metrics.append(f"{val_changes} val")
    if pos_changes > 0: metrics.append(f"{pos_changes} pos")
    if ref_changes > 0: metrics.append(f"{ref_changes} ref")
    if rot_changes > 0: metrics.append(f"{rot_changes} rot")
    if fp_changes > 0: metrics.append(f"{fp_changes} footp")
    if desc_changes > 0: metrics.append(f"{desc_changes} desc")
    if attr_changes > 0: metrics.append(f"{attr_changes} status")
    
    metrics_str = f"[grey50] | [/grey50][{COLOR_MODIFIED}]{', '.join(metrics)}[/{COLOR_MODIFIED}]" if metrics else ""
    
    header_str = (
        f"[bold][white]SYMBOLS[/white][/bold][grey50] ({total_changes} Changed: [/grey50]"
        f"[green]+{added_count}[/green] "
        f"[red]-{removed_count}[/red] "
        f"[{COLOR_MODIFIED}]~{modified_count}[/{COLOR_MODIFIED}]"
        f"{metrics_str}[grey50])[/grey50]"
    )
    console.print(header_str)

    # Return early if detailed view is collapsed
    if not display_settings.symbol:
        return ""

    # Build the Rich Table with gray borders
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", width=3, justify="center")
    table.add_column("[grey50]Ref[/grey50]")
    table.add_column("[grey50]Value[/grey50]")
    table.add_column("[grey50]Change[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    has_rows = False

    # 1. Removed Symbols (Gefiltert über removed_sym)
    if display_settings.removed_sym:
        for s in changes.get("removed", []):
            table.add_row(
                "[red]-[/red]", 
                f"[red]{s.reference}[/red]", 
                f"{s.value}", 
                "removed",
                "[red]old[/red]", 
                "-"
            )
            has_rows = True

    # 2. Added Symbols (Gefiltert über added_sym)
    if display_settings.added_sym:
        for s in changes.get("added", []):
            table.add_row(
                "[green]+[/green]", 
                f"[green]{s.reference}[/green]", 
                f"{s.value}", 
                "added",
                "-", 
                "[green]new[/green]"
            )
            has_rows = True

    # 3. Modified Symbols (Gefiltert nach spezifischen Attributen)
    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        # Collect individual changes for this component based on display settings
        mod_list = []
        
        if mod.get("ref_changed") and display_settings.reference:
            mod_list.append(("reference", str(old.reference), str(new.reference)))
        if mod.get("val_changed") and display_settings.value:
            mod_list.append(("value", str(old.value), str(new.value)))
        if mod.get("pos_changed") and display_settings.position:
            mod_list.append(("position", str(old.position).replace("(", "").replace(")", ""), str(new.position).replace("(", "").replace(")", "")))
        if mod.get("rot_changed") and display_settings.rotation:
            old_rot = str(old.rotation)
            new_rot = str(new.rotation)
            mod_list.append(("rotation", old_rot[:-2] if old_rot.endswith(".0") else old_rot, new_rot[:-2] if new_rot.endswith(".0") else new_rot))
        if mod.get("fp_changed") and display_settings.footprint:
            mod_list.append(("footprint", str(old.footprint), str(new.footprint)))
        if mod.get("desc_changed") and display_settings.description:
            mod_list.append(("description", str(old.description), str(new.description)))
        if mod.get("dnp_changed") and display_settings.dnp:
            mod_list.append(("dnp", "true" if old.dnp else "false", "true" if new.dnp else "false"))
        if mod.get("in_bom_changed") and display_settings.in_bom:
            mod_list.append(("in bom", "true" if old.in_bom else "false", "true" if new.in_bom else "false"))
        if mod.get("on_board_changed") and display_settings.on_board:
            mod_list.append(("on board", "true" if old.on_board else "false", "true" if new.on_board else "false"))

        # Wenn für dieses Bauteil alle Modifikationen ausgeblendet werden sollen, überspringen
        if not mod_list:
            continue

        # Add rows for each changed attribute
        for i, (ctype, old_val, new_val) in enumerate(mod_list):
            if i == 0:
                symbol_mark = f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]"
                ref_str = f"[italic][{COLOR_MODIFIED}]~{new.reference}[/{COLOR_MODIFIED}][/italic]" if mod.get("ref_changed") else f"[{COLOR_MODIFIED}]{old.reference}[/{COLOR_MODIFIED}]"
                val_str = f"[italic][{COLOR_MODIFIED}]~{new.value}[/{COLOR_MODIFIED}][/italic]" if mod.get("val_changed") else f"{old.value}"
            else:
                symbol_mark = ""
                ref_str = ""
                val_str = ""
                
            final_old_val = old_val if old_val.strip() else "-"
            final_new_val = new_val if new_val.strip() else "-"
            
            if final_old_val == "-" and final_new_val != "-":
                styled_old = final_old_val
                styled_new = f"[green]{final_new_val}[/green]"
            elif final_old_val != "-" and final_new_val == "-":
                styled_old = f"[red]{final_old_val}[/red]"
                styled_new = f"[white]{final_new_val}[/white]"
            else:
                if ctype in ["value", "reference", "footprint", "description"]:
                    diff_idx = 0
                    min_len = min(len(final_old_val), len(final_new_val))
                    while diff_idx < min_len and final_old_val[diff_idx] == final_new_val[diff_idx]:
                        diff_idx += 1
                    
                    if diff_idx < len(final_new_val):
                        styled_new = f"{final_new_val[:diff_idx]}[{COLOR_MODIFIED}]{final_new_val[diff_idx:]}[/{COLOR_MODIFIED}]"
                        styled_old = final_old_val
                    else:
                        styled_new = final_new_val
                        if diff_idx < len(final_old_val):
                            styled_old = f"{final_old_val[:diff_idx]}[red]{final_old_val[diff_idx:]}[/red]"
                        else:
                            styled_old = final_old_val
                else:
                    styled_old = final_old_val
                    styled_new = f"[{COLOR_MODIFIED}]{final_new_val}[/{COLOR_MODIFIED}]"
            
            table.add_row(
                symbol_mark, 
                ref_str, 
                val_str, 
                ctype, 
                styled_old, 
                styled_new
            )
            has_rows = True

    # Nur ausgeben, wenn nach der Filterung tatsächlich Einträge existieren
    if has_rows:
        console.print(table)


def compare_title(old_tb, new_tb) -> dict:
    changes = {}
    
    # Compare standard string attributes
    for attr in ["title", "company", "date", "revision"]:
        old_val = getattr(old_tb, attr, None) if old_tb else None
        new_val = getattr(new_tb, attr, None) if new_tb else None
        if old_val != new_val:
            status = "modified"
            if not old_val and new_val:
                status = "added"
            elif old_val and not new_val:
                status = "removed"
            changes[attr] = {
                "status": status,
                "old": str(old_val) if old_val is not None else "",
                "new": str(new_val) if new_val is not None else ""
            }
            
    # Compare comments list attribute
    old_comments = old_tb.comments if (old_tb and old_tb.comments) else []
    new_comments = new_tb.comments if (new_tb and new_tb.comments) else []
    
    # Helper to extract identifier and text safely
    def get_comment_data(item):
        if isinstance(item, (tuple, list)) and len(item) >= 2:
            return str(item[0]), str(item[1])
        return str(item), str(item)

    old_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in old_comments}
    new_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in new_comments}
    
    comment_changes = []
    added_c = 0
    removed_c = 0
    mod_c = 0
    
    all_keys = set(old_comm_map.keys()) | set(new_comm_map.keys())
    for k in all_keys:
        if k in new_comm_map and k not in old_comm_map:
            added_c += 1
            comment_changes.append({"status": "added", "old": "", "new": new_comm_map[k]}) 
        elif k in old_comm_map and k not in new_comm_map:
            removed_c += 1
            comment_changes.append({"status": "removed", "old": old_comm_map[k], "new": ""}) 
        elif old_comm_map[k] != new_comm_map[k]:
            mod_c += 1
            comment_changes.append({"status": "modified", "old": old_comm_map[k], "new": new_comm_map[k]}) 
            
    if comment_changes:
        changes["comments"] = {
            "added_count": added_c,
            "removed_count": removed_c,
            "modified_count": mod_c,
            "list": comment_changes
        }
        
    return changes

def format_title(changes: dict, display_setting: bool) -> str:
    if not changes or display_setting is None:
        return ""

    console = Console()
    
    # ----------------------------------------------------------------
    # Robust Normalization Layer (Handles both old Tuple and new Dict formats)
    # ----------------------------------------------------------------
    normalized_changes = {}
    labels = {"title": "title", "company": "company", "date": "date", "revision": "rev"}
    
    for attr in ["title", "company", "date", "revision"]:
        if attr in changes:
            val = changes[attr]
            if isinstance(val, dict):
                normalized_changes[attr] = val
            elif isinstance(val, (tuple, list)) and len(val) == 2:
                old_val = str(val[0]) if val[0] is not None else ""
                new_val = str(val[1]) if val[1] is not None else ""
                if not old_val and new_val: status = "added"
                elif old_val and not new_val: status = "removed"
                else: status = "modified"
                normalized_changes[attr] = {"status": status, "old": old_val, "new": new_val}

    if "comments" in changes:
        c_data = changes["comments"]
        if isinstance(c_data, dict) and "list" in c_data:
            normalized_changes["comments"] = c_data
        elif isinstance(c_data, (tuple, list)) and len(c_data) == 2:
            old_comments, new_comments = c_data
            def get_comment_data(item):
                if isinstance(item, (tuple, list)) and len(item) >= 2:
                    return str(item[0]), str(item[1])
                return str(item), str(item)
            
            old_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (old_comments or [])}
            new_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (new_comments or [])}
            
            comment_changes = []
            added_c, removed_c, mod_c = 0, 0, 0
            
            all_keys = set(old_comm_map.keys()) | set(new_comm_map.keys())
            for k in all_keys:
                if k in new_comm_map and k not in old_comm_map:
                    added_c += 1
                    comment_changes.append({"status": "added", "old": "", "new": new_comm_map[k]})
                elif k in old_comm_map and k not in new_comm_map:
                    removed_c += 1
                    comment_changes.append({"status": "removed", "old": old_comm_map[k], "new": ""})
                elif old_comm_map[k] != new_comm_map[k]:
                    mod_c += 1
                    comment_changes.append({"status": "modified", "old": old_comm_map[k], "new": new_comm_map[k]})
            
            if comment_changes:
                normalized_changes["comments"] = {
                    "added_count": added_c,
                    "removed_count": removed_c,
                    "modified_count": mod_c,
                    "list": comment_changes
                }

    # ----------------------------------------------------------------
    # Header Generation
    # ----------------------------------------------------------------
    items = []
    for attr in ["title", "company", "date", "revision"]:
        if attr in normalized_changes:
            status = normalized_changes[attr]["status"]
            lbl = labels[attr]
            if status == "added": items.append(f"[green]{lbl}[/green]")
            elif status == "removed": items.append(f"[red]{lbl}[/red]")
            else: items.append(f"[{COLOR_MODIFIED}]{lbl}[/{COLOR_MODIFIED}]")
                
    if "comments" in normalized_changes:
        c_data = normalized_changes["comments"]
        items.append(f"[grey50]comments:[/grey50] [green]+{c_data['added_count']}[/green] [red]-{c_data['removed_count']}[/red] [{COLOR_MODIFIED}]~{c_data['modified_count']}[/{COLOR_MODIFIED}]")

    if not items:
        return ""

    header_str = f"[bold][white]TITLE[/white][/bold][grey50] ([/grey50]{'[grey50], [/grey50]'.join(items)}[grey50])[/grey50]"
    console.print(header_str)

    # Return early if detailed view is collapsed
    if not display_setting:
        return ""

    # ----------------------------------------------------------------
    # Build Detailed Table
    # ----------------------------------------------------------------
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", justify="center")
    table.add_column("[grey50]properties[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    status_marks = {"added": "[green]+[/green]", "removed": "[red]-[/red]", "modified": f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]"}

    def add_diff_row(status, attr_name, old_val, new_val):
        mark = status_marks.get(status, f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]")
        final_old = old_val if old_val.strip() else "-"
        final_new = new_val if new_val.strip() else "-"
        
        if final_old == "-" and final_new != "-":
            styled_old = final_old
            styled_new = f"[green]{final_new}[/green]"
        elif final_old != "-" and final_new == "-":
            styled_old = f"[red]{final_old}[/red]"
            styled_new = "-"
        else:
            diff_idx = 0
            min_len = min(len(final_old), len(final_new))
            while diff_idx < min_len and final_old[diff_idx] == final_new[diff_idx]:
                diff_idx += 1
            
            if diff_idx < len(final_new):
                styled_new = f"{final_new[:diff_idx]}[{COLOR_MODIFIED}]{final_new[diff_idx:]}[/{COLOR_MODIFIED}]"
                styled_old = final_old
            else:
                styled_new = final_new
                if diff_idx < len(final_old):
                    styled_old = f"{final_old[:diff_idx]}[red]{final_old[diff_idx:]}[/red]"
                else:
                    styled_old = final_old
                    
        table.add_row(mark, attr_name, styled_old, styled_new)

    for attr in ["title", "company", "date", "revision"]:
        if attr in normalized_changes:
            add_diff_row(normalized_changes[attr]["status"], labels[attr], normalized_changes[attr]["old"], normalized_changes[attr]["new"])
            
    if "comments" in normalized_changes:
        for c in normalized_changes["comments"]["list"]:
            add_diff_row(c["status"], "comment", c["old"], c["new"])

    console.print(table)