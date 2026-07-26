import os
import re
from .Classes import SchemaDisplaySetting
from rich.console import Console
from rich.table import Table
from rich.box import SQUARE
from rich.markup import escape

# Zentrale Farbvariable für Modifikationen (Standard: "gold3" / Braun)
COLOR_MODIFIED = "yellow"

# Globale Console-Instanz auf max. 80 Zeichen Breite fixieren
_console = Console(width=80)




def _get_visual_len(text: str) -> int:
    """Berechnet die tatsächliche sichtbare Länge eines Strings im Terminal ohne Rich-Markup-Tags."""
    return len(re.sub(r'\[.*?\]', '', text))

def _clean_coord(coord) -> str:
    """Entfernt Klammern aus Koordinaten-Formaten."""
    return str(coord).replace("(", "").replace(")", "")


def _truncate_text(text: str, max_len: int) -> str:
    """Kürzt einen Text auf max_len und hängt ... an, falls er zu lang ist."""
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."


def _truncate_path(path: str, max_len: int) -> str:
    """
    Kürzt einen Pfad von links Ordner für Ordner. 
    Der Dateiname bleibt immer vollständig erhalten (sofern er unter max_len liegt).
    """
    if len(path) <= max_len:
        return path

    directory, filename = os.path.split(path)
    if not directory:
        return _truncate_text(filename, max_len)

    parts = directory.split(os.sep)
    # Entferne sukzessive Ordner von links
    while parts and len(os.sep.join(parts) + os.sep + filename) > max_len - 4:  # -4 für ".../"
        parts.pop(0)

    if parts:
        return "..." + os.sep + os.sep.join(parts) + os.sep + filename
    else:
        # Wenn selbst der Dateiname zu lang ist, kürze ihn wie verlangt hässlich-frei am Ende
        if len(filename) > max_len - 3:
            return "..." + filename[-(max_len - 3):]
        return "..." + os.sep + filename


def _style_diff_text(old_val: str, new_val: str, char_diff: bool = True) -> tuple[str, str]:
    """
    Compare two strings and highlight differences for Rich output.
    """
    final_old = old_val if old_val.strip() else ""
    final_new = new_val if new_val.strip() else ""
    
    if final_old == "" and final_new != "":
        return final_old, f"[green]{final_new}[/green]"
    if final_old != "" and final_new == "":
        return f"[red]{final_old}[/red]", ""
        
    if char_diff:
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
        return styled_old, styled_new
    
    return final_old, f"[{COLOR_MODIFIED}]{final_new}[/{COLOR_MODIFIED}]"


def _align_decimal_columns(rows: list, attr_col_idx: int, allowed_attrs: set, col_indices: list) -> list:
    import re
    updated_rows = [list(r) for r in rows]
    
    # Count occurrences of each clean attribute
    attr_counts = {}
    for r in updated_rows:
        if attr_col_idx >= 0:
            attr_name = str(r[attr_col_idx])
            clean_attr = re.sub(r'\[.*?\]', '', attr_name).strip()
        else:
            clean_attr = "default"
        if clean_attr in allowed_attrs or attr_col_idx < 0:
            attr_counts[clean_attr] = attr_counts.get(clean_attr, 0) + 1
            
    # Store max lengths grouped by attribute name to prevent overlap
    max_pre = {}
    max_post = {}
    has_dot = {}
    
    tokenized_all = []
    
    # Phase 1: Tokenize and find maximum lengths per attribute and number index
    for row_idx, r in enumerate(updated_rows):
        if attr_col_idx >= 0:
            attr_name = str(r[attr_col_idx])
            clean_attr = re.sub(r'\[.*?\]', '', attr_name).strip()
            if clean_attr not in allowed_attrs:
                continue
        else:
            clean_attr = "default"
            
        # Skip alignment if there is only one row for this attribute
        if attr_counts.get(clean_attr, 0) <= 1:
            continue
            
        if clean_attr not in max_pre:
            max_pre[clean_attr] = {}
            max_post[clean_attr] = {}
            has_dot[clean_attr] = {}
            
        row_tokens = {}
        for col_idx in col_indices:
            s = str(r[col_idx])
            if "swapped" in s.lower():
                row_tokens[col_idx] = [('text', s)]
                continue

            parts = re.split(r'(\[[^\]]*\])', s)
            tokens = []
            num_idx = 0
            for part in parts:
                if part.startswith('[') and part.endswith(']'):
                    tokens.append(('tag', part))
                else:
                    sub_parts = re.split(r'(-?\d+(?:\.\d+)?)', part)
                    for sub in sub_parts:
                        if sub and re.match(r'^-?\d+(?:\.\d+)?$', sub):
                            is_negative = sub.startswith('-')
                            num_str = sub[1:] if is_negative else sub
                            
                            if '.' in num_str:
                                pre, post = num_str.split('.')
                                has_dot[clean_attr][num_idx] = True
                            else:
                                pre, post = num_str, None
                                
                            pre_len = len(pre) + (1 if is_negative else 0)
                            
                            if num_idx not in max_pre[clean_attr]:
                                max_pre[clean_attr][num_idx] = 0
                                max_post[clean_attr][num_idx] = 0
                                has_dot[clean_attr][num_idx] = has_dot[clean_attr].get(num_idx, False)
                                
                            max_pre[clean_attr][num_idx] = max(max_pre[clean_attr][num_idx], pre_len)
                            if post is not None:
                                max_post[clean_attr][num_idx] = max(max_post[clean_attr][num_idx], len(post))
                            
                            tokens.append(('num', sub, num_idx))
                            num_idx += 1
                        elif sub:
                            tokens.append(('text', sub))
            row_tokens[col_idx] = tokens
        tokenized_all.append((row_idx, clean_attr, row_tokens))
        
    # Phase 2: Pad numbers dynamically based on calculated max lengths per attribute
    for row_idx, clean_attr, row_tokens in tokenized_all:
        if attr_counts.get(clean_attr, 0) <= 1:
            continue
            
        for col_idx, tokens in row_tokens.items():
            res = []
            for t in tokens:
                if t[0] == 'num':
                    val = t[1]
                    idx = t[2]
                    is_negative = val.startswith('-')
                    num_str = val[1:] if is_negative else val
                    
                    if '.' in num_str:
                        pre_raw, post_raw = num_str.split('.')
                    else:
                        pre_raw, post_raw = num_str, None
                        
                    pre_full = ('-' if is_negative else '') + pre_raw
                    pad_pre = ' ' * (max_pre[clean_attr][idx] - len(pre_full))
                    
                    # Pad decimals with trailing spaces to align subsequent characters (like commas)
                    max_post_len = max_post[clean_attr][idx]
                    if max_post_len > 0:
                        if post_raw is not None:
                            pad_post = ' ' * (max_post_len - len(post_raw))
                            res.append(pad_pre + pre_full + '.' + post_raw + pad_post)
                        else:
                            # Pad with space for the dot plus the maximum decimal places
                            pad_post = ' ' * (1 + max_post_len)
                            res.append(pad_pre + pre_full + pad_post)
                    else:
                        res.append(pad_pre + pre_full)
                else:
                    res.append(t[1])
            updated_rows[row_idx][col_idx] = "".join(res)
            
    return updated_rows


def format_comparison(schema_name, commit_label1, commit_label2, symbols_changes, subsheets_changes, wires_changes, title_changes, display_settings) -> None:
    has_symbol_changes = (symbols_changes.get("added_count", 0) + symbols_changes.get("removed_count", 0) + len(symbols_changes.get("modified", []))) > 0
    has_subsheet_changes = (subsheets_changes.get("added_count", 0) + subsheets_changes.get("removed_count", 0) + len(subsheets_changes.get("modified", []))) > 0
    has_wire_changes = (wires_changes.get("added_count", 0) + wires_changes.get("removed_count", 0) + wires_changes.get("moved_count", 0)) > 0
    has_title_changes = len(title_changes) > 0

    # Skip all printing if there are absolutely no changes
    if not (has_symbol_changes or has_subsheet_changes or has_wire_changes or has_title_changes):
        return

    # Check for raw output flag
    if getattr(display_settings, "raw", False):
        print(f"# file: {schema_name}")
        print(f"# commits: {commit_label1} (old)\t{commit_label2} (new)")
        
        # Aufrufe ohne Display-Settings
        raw_symbols(symbols_changes)
        raw_subsheets(subsheets_changes)
        raw_wires(wires_changes)
        raw_title(title_changes)
        return

    # 1. Print the single-line header table first (Rich formatting)
    header_table = Table(box=SQUARE, border_style="cyan", show_header=False)
    header_table.add_column("Summary")
    
    label1_safe = escape(commit_label1)
    label2_safe = escape(commit_label2)
    
    # Pfad dynamisch von links kürzen, damit alles inkl. Commits in 80 Zeichen passt (abzüglich Rahmen & Whitespaces)
    # 80 Zeichen gesamt - ca. 4 Zeichen für Rahmen/Leerzeichen - Länge der Commit-Labels
    available_space = 80 - 10 - len(label1_safe) - len(label2_safe)
    schema_name_truncated = _truncate_path(schema_name, max(available_space, 15))
    
    full_header_text = f"[white]{schema_name_truncated}[/white]   [grey50]{label1_safe} (old) -> {label2_safe} (new)[/grey50]"
    # Falls das gesamte Markup noch über 80 gerutscht ist (aufgrund Format-Tags), schneidet Rich im Terminal automatisch um.
    header_table.add_row(full_header_text)
    _console.print(header_table)

    # 2. Print structural tables according to display settings and calculated changes
    format_symbols(symbols_changes, display_settings)  # Pass the complete object
    format_subsheets(subsheets_changes, display_settings.subsheet)
    format_wires(wires_changes, display_settings.wire)
    format_title(title_changes, display_settings.title)


def format_symbols(changes: dict, display_settings: SchemaDisplaySetting) -> None:
    if display_settings.symbol is None:
        return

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
        return

    # Print summary header
    metrics = []
    if val_changes > 0: metrics.append(f"{val_changes} val")
    if pos_changes > 0: metrics.append(f"{pos_changes} pos")
    if ref_changes > 0: metrics.append(f"{ref_changes} ref")
    if rot_changes > 0: metrics.append(f"{rot_changes} rot")
    if fp_changes > 0: metrics.append(f"{fp_changes} footp")
    if desc_changes > 0: metrics.append(f"{desc_changes} desc")
    if attr_changes > 0: metrics.append(f"{attr_changes} status")
    
    metrics_str = f" | {', '.join(metrics)}" if metrics else ""
    header_raw = f"SYMBOLS ({total_changes} Changed: +{added_count} -{removed_count} ~{modified_count}{metrics_str})"
    
    # Kurzzusammenfassung auf maximal 80 Zeichen kürzen
    if len(header_raw) > 80:
        allowed_metrics_len = 80 - len(f"SYMBOLS ({total_changes} Changed: +{added_count} -{removed_count} ~{modified_count} | )")
        truncated_metrics = _truncate_text(', '.join(metrics), max(allowed_metrics_len, 5))
        metrics_str_trunc = f"[grey50] | [/grey50][{COLOR_MODIFIED}]{truncated_metrics}[/{COLOR_MODIFIED}]"
    else:
        metrics_str_trunc = f"[grey50] | [/grey50][{COLOR_MODIFIED}]{', '.join(metrics)}[/{COLOR_MODIFIED}]" if metrics else ""

    header_str = (
        f"[bold][white]SYMBOLS[/white][/bold][grey50] ({total_changes} Changed: [/grey50]"
        f"[green]+{added_count}[/green] "
        f"[red]-{removed_count}[/red] "
        f"[{COLOR_MODIFIED}]~{modified_count}[/{COLOR_MODIFIED}]"
        f"{metrics_str_trunc}[grey50])[/grey50]"
    )
    _console.print(header_str, end="")

    if not display_settings.symbol:
        return

    # Build the Rich Table with gray borders
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", width=3, justify="center")
    table.add_column("[grey50]ref[/grey50]")
    table.add_column("[grey50]value[/grey50]")
    table.add_column("[grey50]change[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    raw_rows = []

    # 1. Removed Symbols
    if display_settings.removed_sym:
        for s in changes.get("removed", []):
            raw_rows.append(("[red]-[/red]", f"[red]{s.reference}[/red]", f"{s.value}", "removed", "[red]old[/red]", ""))

    # 2. Added Symbols
    if display_settings.added_sym:
        for s in changes.get("added", []):
            raw_rows.append(("[green]+[/green]", f"[green]{s.reference}[/green]", f"{s.value}", "added", "", "[green]new[/green]"))

    # 3. Modified Symbols
    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        mod_list = []
        # Umbenennungen der Change-Bezeichner nach Vorgabe
        if mod.get("ref_changed") and display_settings.reference:
            mod_list.append(("ref", str(old.reference), str(new.reference)))
        if mod.get("val_changed") and display_settings.value:
            mod_list.append(("value", str(old.value), str(new.value)))
        if mod.get("pos_changed") and display_settings.position:
            mod_list.append(("pos", _clean_coord(old.position), _clean_coord(new.position)))
        if mod.get("rot_changed") and display_settings.rotation:
            old_rot = str(old.rotation)
            new_rot = str(new.rotation)
            mod_list.append(("rot", old_rot[:-2] if old_rot.endswith(".0") else old_rot, new_rot[:-2] if new_rot.endswith(".0") else new_rot))
        if mod.get("fp_changed") and display_settings.footprint:
            mod_list.append(("footp", str(old.footprint), str(new.footprint)))
        if mod.get("desc_changed") and display_settings.description:
            mod_list.append(("description", str(old.description), str(new.description)))
        if mod.get("dnp_changed") and display_settings.dnp:
            mod_list.append(("dnp", "true" if old.dnp else "false", "true" if new.dnp else "false"))
        if mod.get("in_bom_changed") and display_settings.in_bom:
            mod_list.append(("bom", "true" if old.in_bom else "false", "true" if new.in_bom else "false"))
        if mod.get("on_board_changed") and display_settings.on_board:
            mod_list.append(("board", "true" if old.on_board else "false", "true" if new.on_board else "false"))

        if not mod_list:
            continue

        for i, (ctype, old_val, new_val) in enumerate(mod_list):
            if i == 0:
                symbol_mark = f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]"
                ref_str = f"[{COLOR_MODIFIED}]{old.reference}[/{COLOR_MODIFIED}][white] ~[/white]" if mod.get("ref_changed") else f"[{COLOR_MODIFIED}]{old.reference}[/{COLOR_MODIFIED}]"
                val_str = f"[{COLOR_MODIFIED}]~ [/{COLOR_MODIFIED}][white]{new.value}[/white]" if mod.get("val_changed") else f"{old.value}"
            else:
                symbol_mark, ref_str, val_str = "", "", ""
                
            is_text_attr = ctype in ["value", "ref", "footp", "description"]
            
            # DYNAMISCHES KÜRZEN:
            # Wir berechnen das Budget anhand der VISUELLEN Breiten (ohne Rich-Tags!)
            visual_sm = _get_visual_len(symbol_mark)
            visual_ref = _get_visual_len(ref_str)
            visual_val = _get_visual_len(val_str)
            
            budget = 80 - (visual_sm + visual_ref + visual_val + len(ctype) + 15)
            
            clean_old_val = old_val
            clean_new_val = new_val
            
            if len(clean_old_val) + len(clean_new_val) > budget:
                excess = (len(clean_old_val) + len(clean_new_val)) - budget
                
                # 'old' (links) darf maximal gekürzt werden, bis nur noch 8 Zeichen übrig sind
                # (Das entspricht 5 sichtbaren Zeichen + 3 Zeichen für "...")
                max_reduction_old = max(0, len(clean_old_val) - 8)
                reduction_old = min(max_reduction_old, excess)
                
                if reduction_old > 0:
                    old_val = _truncate_text(old_val, len(clean_old_val) - reduction_old)
                    excess -= reduction_old
                
                # Erst wenn 'old' bis zum Limit (8 Zeichen) gekürzt wurde, 
                # wird das restliche 'excess' von 'new' (rechts) abgezogen.
                if excess > 0:
                    new_val = _truncate_text(new_val, max(5, len(clean_new_val) - excess))

            styled_old, styled_new = _style_diff_text(old_val, new_val, char_diff=is_text_attr)
            raw_rows.append((symbol_mark, ref_str, val_str, ctype, styled_old, styled_new))

    if raw_rows:
        # Decimal Alignment für pos/rot anwenden
        aligned_rows = _align_decimal_columns(raw_rows, 3, {"pos", "rot"}, [4, 5])
        for r in aligned_rows:
            table.add_row(*r)
        _console.print(table, end="")

def format_subsheets(changes: dict, show_subsheet: bool) -> None:
    if show_subsheet is None:
        return

    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    modified_count = len(changes.get("modified", []))
    
    name_changes = changes.get("name_changes", 0)
    file_changes = changes.get("file_changes", 0)
    pos_changes = changes.get("position_changes", 0)
    size_changes = changes.get("size_changes", 0)
    
    total_changes = added_count + removed_count + modified_count

    if total_changes == 0:
        return

    # Print summary header
    metrics = []
    if name_changes > 0: metrics.append(f"{name_changes} name")
    if file_changes > 0: metrics.append(f"{file_changes} file")
    if pos_changes > 0: metrics.append(f"{pos_changes} pos")
    if size_changes > 0: metrics.append(f"{size_changes} size")
    
    metrics_str = f" | {', '.join(metrics)}" if metrics else ""
    header_raw = f"SUBSHEETS ({total_changes} Changed: +{added_count} -{removed_count} ~{modified_count}{metrics_str})"
    
    # Kurzzusammenfassung auf maximal 80 Zeichen begrenzen
    if len(header_raw) > 80:
        allowed_metrics_len = 80 - len(f"SUBSHEETS ({total_changes} Changed: +{added_count} -{removed_count} ~{modified_count} | )")
        truncated_metrics = _truncate_text(', '.join(metrics), max(allowed_metrics_len, 5))
        metrics_str_trunc = f"[grey50] | [/grey50][{COLOR_MODIFIED}]{truncated_metrics}[/{COLOR_MODIFIED}]"
    else:
        metrics_str_trunc = f"[grey50] | [/grey50][{COLOR_MODIFIED}]{', '.join(metrics)}[/{COLOR_MODIFIED}]" if metrics else ""
    
    header_str = (
        f"[bold][white]SUBSHEETS[/white][/bold][grey50] ({total_changes} Changed: [/grey50]"
        f"[green]+{added_count}[/green] "
        f"[red]-{removed_count}[/red] "
        f"[{COLOR_MODIFIED}]~{modified_count}[/{COLOR_MODIFIED}]"
        f"{metrics_str_trunc}[grey50])[/grey50]"
    )
    _console.print(header_str, end="")

    if not show_subsheet:
        return

    # Erstellung der Tabelle mit absolutem Umbruch-Schutz (no_wrap=True)
    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", width=3, justify="center")
    table.add_column("[grey50]name[/grey50]", no_wrap=True)
    table.add_column("[grey50]file[/grey50]", no_wrap=True)
    table.add_column("[grey50]change[/grey50]", no_wrap=True)
    table.add_column("[grey50]old[/grey50]", no_wrap=True)
    table.add_column("[grey50]new[/grey50]", no_wrap=True)

    raw_rows = []

    # 1. Removed Subsheets
    for s in changes.get("removed", []):
        clean_file = s.sheetfile.replace(".kicad_sch", "")
        if len(clean_file) > 16:
            clean_file = _truncate_text(clean_file, 16)
        disp_name = s.sheetname
        if len(disp_name) > 16:
            disp_name = _truncate_text(disp_name, 16)
        raw_rows.append(("[red]-[/red]", f"[red]{disp_name}[/red]", f"{clean_file}", "removed", "[red]old[/red]", ""))

    # 2. Added Subsheets
    for s in changes.get("added", []):
        clean_file = s.sheetfile.replace(".kicad_sch", "")
        if len(clean_file) > 16:
            clean_file = _truncate_text(clean_file, 16)
        disp_name = s.sheetname
        if len(disp_name) > 16:
            disp_name = _truncate_text(disp_name, 16)
        raw_rows.append(("[green]+[/green]", f"[green]{disp_name}[/green]", f"{clean_file}", "added", "", "[green]new[/green]"))

    # 3. Modified Subsheets
    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        mod_list = []
        if mod.get("name_changed"): 
            mod_list.append(("name", str(old.sheetname), str(new.sheetname)))
        if mod.get("file_changed"): 
            mod_list.append(("file", str(old.sheetfile).replace(".kicad_sch", ""), str(new.sheetfile).replace(".kicad_sch", "")))
        if mod.get("pos_changed"): 
            mod_list.append(("pos", _clean_coord(old.position), _clean_coord(new.position)))
        if mod.get("size_changed"): 
            old_sz = old.size
            new_sz = new.size
            
            old_x = old_sz.x if hasattr(old_sz, "x") else old_sz.width if hasattr(old_sz, "width") else old_sz[0]
            old_y = old_sz.y if hasattr(old_sz, "y") else old_sz.height if hasattr(old_sz, "height") else old_sz[1]
            
            new_x = new_sz.x if hasattr(new_sz, "x") else new_sz.width if hasattr(new_sz, "width") else new_sz[0]
            new_y = new_sz.y if hasattr(new_sz, "y") else new_sz.height if hasattr(new_sz, "height") else new_sz[1]
            
            if old_x == new_y and old_y == new_x and old_x != old_y:
                mod_list.append(("size_swapped", _clean_coord(old.size), "swapped"))
            else:
                mod_list.append(("size", _clean_coord(old.size), _clean_coord(new.size)))

        if not mod_list:
            continue

        for i, (ctype, old_val, new_val) in enumerate(mod_list):
            if i == 0:
                subsheet_mark = f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]"
                
                # Begrenzung der Ausgangsdaten auf 16 Zeichen für ein stabiles Layout
                disp_name_old = old.sheetname
                if len(disp_name_old) > 16:
                    disp_name_old = _truncate_text(disp_name_old, 16)
                    
                disp_file_old = old.sheetfile.replace(".kicad_sch", "")
                if len(disp_file_old) > 16:
                    disp_file_old = _truncate_text(disp_file_old, 16)
                
                # Namensänderung -> Unterstreichen statt Tilde
                if mod.get("name_changed"):
                    name_str = f"[u][{COLOR_MODIFIED}]{disp_name_old}[/{COLOR_MODIFIED}][/u]"
                else:
                    name_str = f"[{COLOR_MODIFIED}]{disp_name_old}[/{COLOR_MODIFIED}]"
                
                # Dateiänderung -> Unterstreichen statt Tilde (zeigt den neuen Dateinamen an)
                if mod.get("file_changed"):
                    disp_file_new = new.sheetfile.replace(".kicad_sch", "")
                    if len(disp_file_new) > 16:
                        disp_file_new = _truncate_text(disp_file_new, 16)
                    file_str = f"[u][{COLOR_MODIFIED}]{disp_file_new}[/{COLOR_MODIFIED}][/u]"
                else:
                    file_str = f"{disp_file_old}"
            else:
                subsheet_mark, name_str, file_str = "", "", ""
                
            is_text_attr = ctype in ["name", "file"]
            display_ctype = "size" if ctype == "size_swapped" else ctype
            
            # DYNAMISCHES KÜRZEN:
            visual_sm = _get_visual_len(subsheet_mark)
            visual_name = _get_visual_len(name_str)
            visual_file = _get_visual_len(file_str)
            
            # Budget-Berechnung (22 Zeichen Sicherheitsmarge für Borders & Alignment-Padding)
            budget = 80 - (visual_sm + visual_name + visual_file + len(display_ctype) + 22)
            
            clean_old_val = old_val
            clean_new_val = new_val
            
            if len(clean_old_val) + len(clean_new_val) > budget:
                excess = (len(clean_old_val) + len(clean_new_val)) - budget
                
                # Zuerst 'old' (links) bis auf maximal 8 Zeichen (5 Zeichen + "...") kürzen
                max_reduction_old = max(0, len(clean_old_val) - 8)
                reduction_old = min(max_reduction_old, excess)
                
                if reduction_old > 0:
                    old_val = _truncate_text(old_val, len(clean_old_val) - reduction_old)
                    excess -= reduction_old
                
                # Falls noch immer zu lang, kürzen wir erst jetzt 'new' (rechts)
                if excess > 0:
                    new_val = _truncate_text(new_val, max(5, len(clean_new_val) - excess))
            
            if ctype == "size_swapped":
                styled_old = old_val
                styled_new = f"[{COLOR_MODIFIED}]{new_val}[/{COLOR_MODIFIED}]"
            else:
                styled_old, styled_new = _style_diff_text(old_val, new_val, char_diff=is_text_attr)
            
            raw_rows.append((subsheet_mark, name_str, file_str, display_ctype, styled_old, styled_new))

    if raw_rows:
        # Decimal Alignment für pos/size anwenden
        aligned_rows = _align_decimal_columns(raw_rows, 3, {"pos", "size"}, [4, 5])
        for r in aligned_rows:
            table.add_row(*r)
        _console.print(table, end="")


def format_wires(changes: dict, display_setting: bool) -> None:
    if not changes or display_setting is None:
        return

    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    moved_count = changes.get("moved_count", 0)
    total_changes = added_count + removed_count + moved_count

    if total_changes == 0:
        return

    # Print summary header (max. 80 chars)
    header_raw = f"WIRES ({total_changes} Changed: +{added_count} -{removed_count} ~{moved_count})"
    if len(header_raw) > 80:
        header_raw = _truncate_text(header_raw, 80)

    header_str = (
        f"[bold][white]WIRES[/white][/bold][grey50] ({total_changes} Changed: [/grey50]"
        f"[green]+{added_count}[/green] "
        f"[red]-{removed_count}[/red] "
        f"[{COLOR_MODIFIED}]~{moved_count}[/{COLOR_MODIFIED}][grey50])[/grey50]"
    )
    _console.print(header_str, end="")

    if not display_setting:
        return

    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", justify="center")
    table.add_column("[grey50]uuid[/grey50]")
    table.add_column("[grey50]position[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    def format_coord_diff(old_c, new_c):
        old_x = old_c.x if hasattr(old_c, "x") else old_c[0]
        old_y = old_c.y if hasattr(old_c, "y") else old_c[1]
        new_x = new_c.x if hasattr(new_c, "x") else new_c[0]
        new_y = new_c.y if hasattr(new_c, "y") else new_c[1]

        x_str = f"[{COLOR_MODIFIED}]{new_x}[/{COLOR_MODIFIED}]" if old_x != new_x else str(new_x)
        y_str = f"[{COLOR_MODIFIED}]{new_y}[/{COLOR_MODIFIED}]" if old_y != new_y else str(new_y)
        return f"{x_str}, {y_str}"

    raw_rows = []

    # Wir berechnen dynamisch das Zeichen-Budget pro Zeile
    # UUIDs werden im Fall von Platzmangel auf minimal 7 Zeichen gekürzt und mit "..." versehen.
    def adjust_uuid(uuid_str: str) -> str:
        # Ein Wire-Eintrag hat: '#' (3) + 'position' (8) + 'old' (ca. 15) + 'new' (ca. 15) + borders (ca. 12) = ~53 Zeichen benötigt.
        # Es verbleiben ca. 27 Zeichen für die UUID. Bei extremen UUIDs kürzen wir konsistent.
        target_len = 80 - 53
        if target_len < 7: 
            target_len = 7  # Minimal 7 Zeichen garantieren
        
        if len(uuid_str) > target_len:
            return uuid_str[:target_len] + "..."
        return uuid_str

    # 1. Removed Wires
    for w in changes.get("removed", []):
        raw_rows.append((
            "[red]-[/red]", 
            adjust_uuid(str(w.uuid)), 
            "start", 
            f"[red]{_clean_coord(w.start)}[/red]", 
            ""
        ))
        raw_rows.append((
            "[red]-[/red]", 
            adjust_uuid(str(w.uuid)), 
            "end", 
            f"[red]{_clean_coord(w.end)}[/red]", 
            ""
        ))

    # 2. Added Wires
    for w in changes.get("added", []):
        raw_rows.append((
            "[green]+[/green]", 
            adjust_uuid(str(w.uuid)), 
            "start", 
            "", 
            f"[green]{_clean_coord(w.start)}[/green]"
        ))
        raw_rows.append((
            "[green]+[/green]", 
            adjust_uuid(str(w.uuid)), 
            "end", 
            "", 
            f"[green]{_clean_coord(w.end)}[/green]"
        ))

    # 3. Moved/Modified Wires
    for old_w, new_w in changes.get("moved", []):
        old_st_coord = old_w.start
        new_st_coord = new_w.start
        old_en_coord = old_w.end
        new_en_coord = new_w.end

        def coords_equal(c1, c2):
            x1 = c1.x if hasattr(c1, "x") else c1[0]
            y1 = c1.y if hasattr(c1, "y") else c1[1]
            x2 = c2.x if hasattr(c2, "x") else c2[0]
            y2 = c2.y if hasattr(c2, "y") else c2[1]
            return x1 == x2 and y1 == y2

        start_changed = not coords_equal(old_st_coord, new_st_coord)
        end_changed = not coords_equal(old_en_coord, new_en_coord)

        if start_changed:
            old_st_str = _clean_coord(old_st_coord)
            new_st_str = format_coord_diff(old_st_coord, new_st_coord)
            raw_rows.append((
                f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]", 
                adjust_uuid(str(old_w.uuid)), 
                "start", 
                old_st_str, 
                new_st_str
            ))

        if end_changed:
            old_en_str = _clean_coord(old_en_coord)
            new_en_str = format_coord_diff(old_en_coord, new_en_coord)
            raw_rows.append((
                f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]", 
                adjust_uuid(str(old_w.uuid)), 
                "end", 
                old_en_str, 
                new_en_str
            ))

    if raw_rows:
        # Gleiche Zeilenlänge für alle UUIDs sicherstellen (damit es clean aussieht)
        all_uuids = [r[1] for r in raw_rows]
        max_uuid_len = max(len(u) for u in all_uuids) if all_uuids else 0
        
        # Jede UUID auf dieselbe maximale Länge bringen (mit Padding)
        padded_rows = []
        for r in raw_rows:
            row_list = list(r)
            row_list[1] = row_list[1].ljust(max_uuid_len)
            padded_rows.append(row_list)

        aligned_rows = _align_decimal_columns(padded_rows, 2, {"start", "end"}, [3, 4])
        for r in aligned_rows:
            table.add_row(*r)

    _console.print(table, end="")


def format_title(changes: dict, display_setting: bool) -> None:
    if not changes or display_setting is None:
        return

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
                status = "added" if not old_val and new_val else "removed" if old_val and not new_val else "modified"
                normalized_changes[attr] = {"status": status, "old": old_val, "new": new_val}

    if "comments" in changes:
        c_data = changes["comments"]
        if isinstance(c_data, dict) and "list" in c_data:
            normalized_changes["comments"] = c_data
        elif isinstance(c_data, (tuple, list)) and len(c_data) == 2:
            old_comments, new_comments = c_data
            get_comment_data = lambda item: (str(item[0]), str(item[1])) if isinstance(item, (tuple, list)) and len(item) >= 2 else (str(item), str(item))
            
            old_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (old_comments or [])}
            new_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (new_comments or [])}
            
            comment_changes = []
            added_c, removed_c, mod_c = 0, 0, 0
            
            for k in set(old_comm_map.keys()) | set(new_comm_map.keys()):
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
                    "added_count": added_c, "removed_count": removed_c, "modified_count": mod_c, "list": comment_changes
                }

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
        return

    # Header-Zusammenfassung auf max. 80 Zeichen begrenzen
    header_raw = f"TITLE ({', '.join(items)})"
    if len(header_raw) > 80:
        header_raw = _truncate_text(header_raw, 80)

    header_str = f"[bold][white]TITLE[/white][/bold][grey50] ([/grey50]{'[grey50], [/grey50]'.join(items)}[grey50])[/grey50]"
    _console.print(header_str, end="")

    if not display_setting:
        return

    table = Table(box=SQUARE, border_style="grey50")
    table.add_column("[grey50]#[/grey50]", justify="center")
    table.add_column("[grey50]property[/grey50]")
    table.add_column("[grey50]old[/grey50]")
    table.add_column("[grey50]new[/grey50]")

    status_marks = {"added": "[green]+[/green]", "removed": "[red]-[/red]", "modified": f"[{COLOR_MODIFIED}]~[/{COLOR_MODIFIED}]"}

    raw_rows = []

    for attr in ["title", "company", "date", "revision"]:
        if attr in normalized_changes:
            node = normalized_changes[attr]
            styled_old, styled_new = _style_diff_text(node["old"], node["new"], char_diff=True)
            raw_rows.append((status_marks.get(node["status"], "~"), labels[attr], styled_old, styled_new))
            
    if "comments" in normalized_changes:
        for c in normalized_changes["comments"]["list"]:
            styled_old, styled_new = _style_diff_text(c["old"], c["new"], char_diff=True)
            raw_rows.append((status_marks.get(c["status"], "~"), "comment", styled_old, styled_new))

    if raw_rows:
        for r in raw_rows:
            table.add_row(*r)

    _console.print(table, end="")

def format_erc(erc_result):
    # Description: Formats and outputs the ERC check results using a detailed rich table
    if not erc_result:
        return

    # Check if there are actually any findings to display; if not, output nothing
    if isinstance(erc_result, dict):
        has_changes = any(erc_result.get(k) for k in ["new_errors", "new_warnings", "fixed_errors", "fixed_warnings"])
        if not has_changes:
            return
    elif isinstance(erc_result, list):
        if not erc_result:
            return

    def parse_details(finding):
        # Extracts the component reference and a cleaned-up location/pin string from the finding details
        symbol_ref = finding.get("symbol_ref", "")
        details = finding.get("details", [])
        
        if not details:
            return symbol_ref or "-", "-"
            
        detail_str = details[0] if isinstance(details, list) else str(details)
        
        # Regex to extract coordinate patterns like @(127.00 mm, 66.04 mm)
        coord_match = re.search(r"@\([^)]+\)", detail_str)
        coords = coord_match.group(0) if coord_match else ""
        
        # Regex to extract pin designations like Pin 1 or Pin K
        pin_match = re.search(r"Pin\s+\w+", detail_str)
        pin = pin_match.group(0) if pin_match else ""
        
        location = f"{pin} {coords}".strip()
        return symbol_ref or "-", location or detail_str

    if isinstance(erc_result, dict):
        table = Table(
            title="ERC", 
            show_header=True, 
            header_style="bright_black", 
            width=80,
            title_justify="left",
            box=SQUARE,
            border_style="grey50"
        )
        table.add_column("status", width=15, no_wrap=True)
        table.add_column("component", width=12, no_wrap=True)
        table.add_column("message", no_wrap=True)
        table.add_column("details", style="white", no_wrap=True)

        def add_findings(findings, label, color):
            for f in findings:
                msg = f.get("message", str(f))
                comp, loc = parse_details(f)
                table.add_row(
                    f"[{color}]{label}[/{color}]", 
                    f"[{color}]{comp}[/{color}]", 
                    msg, 
                    loc
                )

        add_findings(erc_result.get("new_errors", []), "New Error", "red")
        add_findings(erc_result.get("new_warnings", []), "New Warning", "yellow")
        add_findings(erc_result.get("fixed_errors", []), "Fixed Error", "green")
        add_findings(erc_result.get("fixed_warnings", []), "Fixed Warning", "green")

        _console.print(table, end="")
            
    elif isinstance(erc_result, list):
        table = Table(
            title="erc findings", 
            show_header=True, 
            header_style="bright_black", 
            width=80,
            box=SQUARE,
            border_style="grey50"
        )
        table.add_column("severity", width=12, no_wrap=True)
        table.add_column("component", width=12, no_wrap=True)
        table.add_column("message", no_wrap=True)
        table.add_column("details", style="white", no_wrap=True)

        for f in erc_result:
            severity = f.get("severity", "unknown").upper()
            color = "red" if "error" in severity.lower() else "yellow"
            msg = f.get("message", str(f))
            comp, loc = parse_details(f)
            table.add_row(
                f"[{color}]{severity}[/{color}]", 
                f"[{color}]{comp}[/{color}]", 
                msg, 
                loc
            )

        _console.print(table, end="")



##           --- --- ---  RAW  --- --- --- 




def raw_symbols(changes: dict) -> None:
    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    modified_count = len(changes.get("modified", []))
    
    val_changes = changes.get("value_changes", 0)
    pos_changes = changes.get("position_changes", 0)
    ref_changes = changes.get("reference_changes", 0)
    rot_changes = changes.get("rotation_changes", 0)
    fp_changes = changes.get("footprint_changes", 0)
    desc_changes = changes.get("description_changes", 0)
    
    in_bom_changes = changes.get("in_bom_changes", 0)
    on_board_changes = changes.get("on_board_changes", 0)
    dnp_changes = changes.get("dnp_changes", 0)
    
    total_changes = added_count + removed_count + modified_count

    if total_changes == 0:
        return

    metrics = []
    if val_changes > 0: metrics.append(f"{val_changes} value")
    if pos_changes > 0: metrics.append(f"{pos_changes} position")
    if ref_changes > 0: metrics.append(f"{ref_changes} reference")
    if rot_changes > 0: metrics.append(f"{rot_changes} rotation")
    if fp_changes > 0: metrics.append(f"{fp_changes} footprint")
    if desc_changes > 0: metrics.append(f"{desc_changes} description")
    if in_bom_changes > 0: metrics.append(f"{in_bom_changes} in_bom")
    if on_board_changes > 0: metrics.append(f"{on_board_changes} on_board")
    if dnp_changes > 0: metrics.append(f"{dnp_changes} dnp")
    
    metrics_str = f" | {', '.join(metrics)}" if metrics else ""
    
    print("\n# table: symbols")
    print(f"# summary: {total_changes} Changed: +{added_count} -{removed_count} ~{modified_count}{metrics_str}")
    print("#\treference\tvalue\tchange_type\told\tnew")

    # Removed (Endet auf Tabulator ohne Folgewert)
    for s in changes.get("removed", []):
        print(f"-\t{s.reference}\t{s.value}\tremoved\told\t")

    # Added (Nutzt Doppel-Tabulator \t\t für das leere 'old')
    for s in changes.get("added", []):
        print(f"+\t{s.reference}\t{s.value}\tadded\t\tnew")

    # Modified
    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        mod_list = []
        if mod.get("ref_changed"):
            mod_list.append(("reference", str(old.reference), str(new.reference)))
        if mod.get("val_changed"):
            mod_list.append(("value", str(old.value), str(new.value)))
        if mod.get("pos_changed"):
            mod_list.append(("position", f"({_clean_coord(old.position)})", f"({_clean_coord(new.position)})"))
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
            mod_list.append(("in_bom", "true" if old.in_bom else "false", "true" if new.in_bom else "false"))
        if mod.get("on_board_changed"):
            mod_list.append(("on_board", "true" if old.on_board else "false", "true" if new.on_board else "false"))

        if not mod_list:
            continue

        ref_str = f"{old.reference}"
        val_str = f"{new.value}" if mod.get("val_changed") else f"{old.value}"

        for ctype, old_val, new_val in mod_list:
            print(f"~\t{ref_str}\t{val_str}\t{ctype}\t{old_val}\t{new_val}")


def raw_subsheets(changes: dict) -> None:
    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    modified_count = len(changes.get("modified", []))
    
    name_changes = changes.get("name_changes", 0)
    file_changes = changes.get("file_changes", 0)
    pos_changes = changes.get("position_changes", 0)
    size_changes = changes.get("size_changes", 0)
    
    total_changes = added_count + removed_count + modified_count
    if total_changes == 0:
        return

    metrics = []
    if name_changes > 0: metrics.append(f"{name_changes} name")
    if file_changes > 0: metrics.append(f"{file_changes} file")
    if pos_changes > 0: metrics.append(f"{pos_changes} position")
    if size_changes > 0: metrics.append(f"{size_changes} size")
    
    metrics_str = f" | {', '.join(metrics)}" if metrics else ""
    
    print("\n# table: subsheets")
    print(f"# summary: {total_changes} Changed: +{added_count} -{removed_count} ~{modified_count}{metrics_str}")
    print("#\tsheetname\tfile\tchange_type\told\tnew")

    # Removed (Endet auf Tabulator ohne Folgewert)
    for s in changes.get("removed", []):
        clean_file = s.sheetfile.replace(".kicad_sch", "")
        print(f"-\t{s.sheetname}\t{clean_file}\tremoved\told\t")

    # Added (Nutzt Doppel-Tabulator \t\t für das leere 'old')
    for s in changes.get("added", []):
        clean_file = s.sheetfile.replace(".kicad_sch", "")
        print(f"+\t{s.sheetname}\t{clean_file}\tadded\t\tnew")

    for mod in changes.get("modified", []):
        old = mod["old"]
        new = mod["new"]
        
        mod_list = []
        if mod.get("name_changed"): mod_list.append(("name", str(old.sheetname), str(new.sheetname)))
        if mod.get("file_changed"): mod_list.append(("file", str(old.sheetfile), str(new.sheetfile)))
        if mod.get("pos_changed"): mod_list.append(("position", f"({_clean_coord(old.position)})", f"({_clean_coord(new.position)})"))
        if mod.get("size_changed"): mod_list.append(("size", f"({_clean_coord(old.size)})", f"({_clean_coord(new.size)})"))

        if not mod_list:
            continue

        name_str = f"{old.sheetname}"
        clean_file = old.sheetfile.replace(".kicad_sch", "")
        file_str = f"{clean_file}"

        for ctype, old_val, new_val in mod_list:
            print(f"~\t{name_str}\t{file_str}\t{ctype}\t{old_val}\t{new_val}")

def raw_wires(changes: dict) -> None:
    if not changes:
        return

    added_count = changes.get("added_count", 0)
    removed_count = changes.get("removed_count", 0)
    moved_count = changes.get("moved_count", 0)
    total_changes = added_count + removed_count + moved_count

    if total_changes == 0:
        return

    print("\n# table: wires")
    print(f"# summary: {total_changes} Changed: +{added_count} -{removed_count} ~{moved_count}")
    print("#\tuuid\tchange_type\told\tnew")

    # Gelöschte Wires (Endet auf Tabulator ohne Folgewert)
    for w in changes.get("removed", []):
        st = _clean_coord(w.start)
        en = _clean_coord(w.end)
        print(f"-\t{w.uuid}\tremoved\t({st}), ({en})\t")

    # Hinzugefügte Wires (Nutzt Doppel-Tabulator \t\t für das leere 'old')
    for w in changes.get("added", []):
        st = _clean_coord(w.start)
        en = _clean_coord(w.end)
        print(f"+\t{w.uuid}\tadded\t\t({st}), ({en})")

    # Modifizierte/Verschobene Wires (Beide Spalten 'old' und 'new' sind belegt)
    for old_w, new_w in changes.get("moved", []):
        old_st = _clean_coord(old_w.start)
        old_en = _clean_coord(old_w.end)
        new_st = _clean_coord(new_w.start)
        new_en = _clean_coord(new_w.end)
        
        start_changed = (old_w.start != new_w.start)
        end_changed = (old_w.end != new_w.end)
        
        if start_changed:
            print(f"~\t{old_w.uuid}\tstart\t({old_st})\t({new_st})")
        if end_changed:
            print(f"~\t{old_w.uuid}\tend\t({old_en})\t({new_en})")

def raw_title(changes: dict) -> None:
    if not changes:
        return

    normalized_changes = {}
    labels = {"title": "title", "company": "company", "date": "date", "revision": "revision"}
    
    for attr in ["title", "company", "date", "revision"]:
        if attr in changes:
            val = changes[attr]
            if isinstance(val, dict):
                normalized_changes[attr] = val
            elif isinstance(val, (tuple, list)) and len(val) == 2:
                old_val = str(val[0]) if val[0] is not None else ""
                new_val = str(val[1]) if val[1] is not None else ""
                status = "added" if not old_val and new_val else "removed" if old_val and not new_val else "modified"
                normalized_changes[attr] = {"status": status, "old": old_val, "new": new_val}

    if "comments" in changes:
        c_data = changes["comments"]
        if isinstance(c_data, dict) and "list" in c_data:
            normalized_changes["comments"] = c_data
        elif isinstance(c_data, (tuple, list)) and len(c_data) == 2:
            old_comments, new_comments = c_data
            get_comment_data = lambda item: (str(item[0]), str(item[1])) if isinstance(item, (tuple, list)) and len(item) >= 2 else (str(item), str(item))
            
            old_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (old_comments or [])}
            new_comm_map = {get_comment_data(c)[0]: get_comment_data(c)[1] for c in (new_comments or [])}
            
            comment_changes = []
            added_c, removed_c, mod_c = 0, 0, 0
            
            for k in set(old_comm_map.keys()) | set(new_comm_map.keys()):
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
                    "added_count": added_c, "removed_count": removed_c, "modified_count": mod_c, "list": comment_changes
                }

    items = []
    for attr in ["title", "company", "date", "revision"]:
        if attr in normalized_changes:
            status = normalized_changes[attr]["status"]
            lbl = labels[attr]
            mark = "+" if status == "added" else "-" if status == "removed" else "~"
            items.append(f"{mark}{lbl}")
            
    if "comments" in normalized_changes:
        c_data = normalized_changes["comments"]
        items.append(f"comments: +{c_data['added_count']} -{c_data['removed_count']} ~{c_data['modified_count']}")

    if not items:
        return

    print("\n# table: title")
    print(f"# summary: {', '.join(items)}")
    print("#\tfield\told\tnew")

    for attr in ["title", "company", "date", "revision"]:
        if attr in normalized_changes:
            node = normalized_changes[attr]
            status = node["status"]
            mark = "+" if status == "added" else "-" if status == "removed" else "~"
            print(f"{mark}\t{labels[attr]}\t{node['old']}\t{node['new']}")
            
    if "comments" in normalized_changes:
        for c in normalized_changes["comments"]["list"]:
            status = c["status"]
            mark = "+" if status == "added" else "-" if status == "removed" else "~"
            print(f"{mark}\tcomment\t{c['old']}\t{c['new']}")


def raw_erc(erc_result) -> None:
    # Description: Formats and outputs the ERC check results in a tab-separated raw format for CLI processing
    if not erc_result:
        return

    def parse_details(finding):
        # Description: Extracts the component reference and location/pin string from the finding details
        symbol_ref = finding.get("symbol_ref", "")
        details = finding.get("details", [])
        
        if not details:
            return symbol_ref or "-", "-"
            
        detail_str = details[0] if isinstance(details, list) else str(details)
        
        # Regex to extract coordinate patterns like @(127.00 mm, 66.04 mm)
        coord_match = re.search(r"@\([^)]+\)", detail_str)
        coords = coord_match.group(0) if coord_match else ""
        
        # Regex to extract pin designations like Pin 1 or Pin K
        pin_match = re.search(r"Pin\s+\w+", detail_str)
        pin = pin_match.group(0) if pin_match else ""
        
        location = f"{pin} {coords}".strip()
        return symbol_ref or "-", location or detail_str

    if isinstance(erc_result, dict):
        new_err = len(erc_result.get("new_errors", []))
        new_warn = len(erc_result.get("new_warnings", []))
        fixed_err = len(erc_result.get("fixed_errors", []))
        fixed_warn = len(erc_result.get("fixed_warnings", []))
        total = new_err + new_warn + fixed_err + fixed_warn

        if total == 0:
            return

        print("\n# table: erc")
        print(f"# summary: {total} Findings: +{new_err}err, +{new_warn}warn, -{fixed_err}err, -{fixed_warn}warn")
        print("status\tcomponent\tmessage\tdetails")

        def print_findings(findings, label):
            for f in findings:
                msg = f.get("message", str(f))
                comp, loc = parse_details(f)
                print(f"{label}\t{comp}\t{msg}\t{loc}")

        print_findings(erc_result.get("new_errors", []), "new_error")
        print_findings(erc_result.get("new_warnings", []), "new_warning")
        print_findings(erc_result.get("fixed_errors", []), "fixed_error")
        print_findings(erc_result.get("fixed_warnings", []), "fixed_warning")

    elif isinstance(erc_result, list):
        if not erc_result:
            return

        total = len(erc_result)
        err_count = sum(1 for f in erc_result if "error" in f.get("severity", "").lower())
        warn_count = total - err_count

        print("\n# table: erc")
        print(f"# summary: {total} Findings: {err_count} errors, {warn_count} warnings")
        print("status\tcomponent\tmessage\tdetails")

        for f in erc_result:
            severity = f.get("severity", "unknown").lower()
            msg = f.get("message", str(f))
            comp, loc = parse_details(f)
            print(f"{severity}\t{comp}\t{msg}\t{loc}")