from . import Get_Schematic as gc
from . import Symbol_Parser as sym_parser
from . import Subsheet_Parser as sub_parser
from . import Wire_Parser as wp
from . import Title_Parser as tp
from . import Format_Comparison as format
from .Classes import *
from ..ERC import erc_compare as ERC

from kigit.error_handling import *

from typing import List

def get_info_from_schema(commit_hash, schema_name):
    schema, label = gc.get_schema_from_commit(commit_hash, schema_name)
    symbols = sym_parser.parse_kicad_schematic_for_symbols(schema)
    subsheets = sub_parser.parse_kicad_schematic_for_subsheets(schema)
    wires = wp.parse_kicad_schematic_for_wires(schema)
    title = tp.parse_kicad_schematic_for_title_block(schema)
    return {"Wires": wires, "Symbols": symbols, "Subsheets": subsheets, "Title": title, "Label": label}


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
        subsheets_changes = compare_subsheets(commit1["Subsheets"], commit2["Subsheets"])
        wires_changes = compare_wires(commit1["Wires"], commit2["Wires"])
        title_changes = compare_title(commit1["Title"], commit2["Title"])
        
        format.format_comparison(schema_name,commit1['Label'],commit2['Label'],
                                 symbols_changes, subsheets_changes, wires_changes, title_changes,
                                 display_settings)

        # Run and format ERC verification if enabled
        if display_settings.erc:
            console = Console()
            with console.status("[red]Running electric rule check on the two files (This can take around 10 seconds)...[/red]"):
                erc_result = ERC.erc_compare(commit_before, commit_after, schema_name)
            
            format_erc(erc_result)

    except Exception as exc:
        print_error(f"{exc}")

def format_erc(erc_result):
    # Description: Formats and outputs the ERC check results using rich tables
    from rich.console import Console
    from rich.table import Table

    console = Console()
    if not erc_result:
        console.print("[bold green]No ERC changes or issues found.[/bold green]")
        return

    if isinstance(erc_result, dict):
        table = Table(title="ERC Comparison Results", show_header=True, header_style="bold magenta")
        table.add_column("Type", style="cyan")
        table.add_column("Message", style="white")

        def add_findings(findings, label, color):
            for f in findings:
                msg = f.get("message", str(f))
                table.add_row(f"[{color}]{label}[/{color}]", msg)

        add_findings(erc_result.get("new_errors", []), "New Error", "bold red")
        add_findings(erc_result.get("new_warnings", []), "New Warning", "yellow")
        add_findings(erc_result.get("fixed_errors", []), "Fixed Error", "bold green")
        add_findings(erc_result.get("fixed_warnings", []), "Fixed Warning", "green")

        if table.row_count > 0:
            console.print(table)
        else:
            console.print("[bold green]No ERC differences found between commits.[/bold green]")
            
    elif isinstance(erc_result, list):
        table = Table(title="ERC Findings", show_header=True, header_style="bold magenta")
        table.add_column("Severity", style="cyan")
        table.add_column("Message", style="white")

        for f in erc_result:
            severity = f.get("severity", "unknown").upper()
            color = "red" if "error" in severity.lower() else "yellow"
            msg = f.get("message", str(f))
            table.add_row(f"[{color}]{severity}[/{color}]", msg)

        if table.row_count > 0:
            console.print(table)
        else:
            console.print("[bold green]No ERC issues found.[/bold green]")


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

def compare_subsheets(old_subsheets: List["Subsheet"], new_subsheets: List["Subsheet"]) -> dict:
    old_map = {s.uuid: s for s in old_subsheets}
    new_map = {s.uuid: s for s in new_subsheets}

    old_ids = set(old_map.keys())
    new_ids = set(new_map.keys())

    added = new_ids - old_ids
    removed = old_ids - new_ids
    common = old_ids & new_ids

    name_changes = 0
    file_changes = 0
    position_changes = 0
    size_changes = 0
    modified_subsheets = []

    for uid in common:
        old = old_map[uid]
        new = new_map[uid]

        name_changed = old.sheetname != new.sheetname
        file_changed = old.sheetfile != new.sheetfile
        pos_changed = old.position != new.position
        size_changed = old.size != new.size

        if name_changed: name_changes += 1
        if file_changed: file_changes += 1
        if pos_changed: position_changes += 1
        if size_changed: size_changes += 1

        if any([name_changed, file_changed, pos_changed, size_changed]):
            modified_subsheets.append({
                "old": old,
                "new": new,
                "name_changed": name_changed,
                "file_changed": file_changed,
                "pos_changed": pos_changed,
                "size_changed": size_changed
            })

    return {
        "added_count": len(added),
        "removed_count": len(removed),
        "name_changes": name_changes,
        "file_changes": file_changes,
        "position_changes": position_changes,
        "size_changes": size_changes,
        "added": [new_map[uid] for uid in added],
        "removed": [old_map[uid] for uid in removed],
        "modified": modified_subsheets
    }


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
