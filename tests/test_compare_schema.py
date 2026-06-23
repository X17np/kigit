
from kigit.Schema_Parser.Compare_Schema import *
from kigit.Schema_Parser.Classes import *

def test_compare_wires():
    # Base setup
    w1 = Wire("id1", (100, 100), (100, 200))
    w2 = Wire("id2", (200, 200), (300, 200))
    
    # Modified states
    w1_moved = Wire("id1", (150, 100), (100, 200))
    w3_new = Wire("id3", (0, 0), (50, 50))
    
    old_wires = [w1, w2]
    
    # Test case 1: No changes
    assert compare_wires(old_wires, [w1, w2]) == {
        "added": 0, "removed": 0, "moved": 0
    }
    
    # Test case 2: Wire added
    assert compare_wires(old_wires, [w1, w2, w3_new]) == {
        "added": 1, "removed": 0, "moved": 0
    }
    
    # Test case 3: Wire removed
    assert compare_wires(old_wires, [w1]) == {
        "added": 0, "removed": 1, "moved": 0
    }
    
    # Test case 4: Wire moved (same id, different coordinates)
    assert compare_wires(old_wires, [w1_moved, w2]) == {
        "added": 0, "removed": 0, "moved": 1
    }
    
    # Test case 5: Mixed changes (w1 moved, w2 removed, w3 added)
    assert compare_wires(old_wires, [w1_moved, w3_new]) == {
        "added": 1, "removed": 1, "moved": 1
    }



def test_compare_symbols():
    # Base setup (updated with new mandatory Symbol fields)
    s1 = Symbol("10k", "R1", "uuid1", (100, 100), 0.0, "R0603", "Resistor 10k")
    s2 = Symbol("1uF", "C1", "uuid2", (200, 200), 90.0, "C0805", "Capacitor 1uF")
    
    # Edge case 1: Both lists are empty
    res_empty = compare_symbols([], [])
    assert res_empty["added_count"] == 0
    assert res_empty["removed_count"] == 0
    assert len(res_empty["modified"]) == 0

    # Edge case 2: No changes at all
    res_no_change = compare_symbols([s1, s2], [s1, s2])
    assert res_no_change["added_count"] == 0
    assert res_no_change["removed_count"] == 0
    assert res_no_change["value_changes"] == 0
    assert res_no_change["position_changes"] == 0
    assert res_no_change["reference_changes"] == 0
    assert res_no_change["rotation_changes"] == 0
    assert res_no_change["footprint_changes"] == 0
    assert res_no_change["description_changes"] == 0
    assert res_no_change["in_bom_changes"] == 0
    assert res_no_change["on_board_changes"] == 0
    assert res_no_change["dnp_changes"] == 0
    assert len(res_no_change["modified"]) == 0

    # Edge case 3: Single symbol has ALL properties changed simultaneously
    s1_all_changed = Symbol(
        "22k", "R1_new", "uuid1", (150, 150), 180.0, "R0805", "New Desc", 
        in_bom=True, on_board=True, dnp=True
    )
    res_multi = compare_symbols([s1], [s1_all_changed])
    assert res_multi["value_changes"] == 1
    assert res_multi["position_changes"] == 1
    assert res_multi["reference_changes"] == 1
    assert res_multi["rotation_changes"] == 1
    assert res_multi["footprint_changes"] == 1
    assert res_multi["description_changes"] == 1
    assert res_multi["in_bom_changes"] == 1
    assert res_multi["on_board_changes"] == 1
    assert res_multi["dnp_changes"] == 1
    
    assert len(res_multi["modified"]) == 1
    assert res_multi["modified"][0]["val_changed"] is True
    assert res_multi["modified"][0]["pos_changed"] is True
    assert res_multi["modified"][0]["ref_changed"] is True
    assert res_multi["modified"][0]["rot_changed"] is True
    assert res_multi["modified"][0]["fp_changed"] is True
    assert res_multi["modified"][0]["desc_changed"] is True
    assert res_multi["modified"][0]["in_bom_changed"] is True
    assert res_multi["modified"][0]["on_board_changed"] is True
    assert res_multi["modified"][0]["dnp_changed"] is True

    # Edge case 4: Total swap (old removed, completely new added)
    s3_new = Symbol("100n", "C2", "uuid3", (300, 300), 0.0, "C0603", "Cap")
    res_swap = compare_symbols([s1], [s3_new])
    assert res_swap["added_count"] == 1
    assert res_swap["removed_count"] == 1
    assert res_swap["value_changes"] == 0
    assert len(res_swap["added"]) == 1
    assert len(res_swap["removed"]) == 1
    assert res_swap["added"][0].uuid == "uuid3"
    assert res_swap["removed"][0].uuid == "uuid1"



def test_compare_titleblocks():
    tb_base = TitleBlock("Project Alpha", "Company X", "2026-01-01", "v1.0")

    # Case 1: Normal case - No changes at all
    tb_same = TitleBlock("Project Alpha", "Company X", "2026-01-01", "v1.0")
    res_same = compare_title(tb_base, tb_same)
    assert res_same == {}

    # Case 2: Normal case - All properties changed simultaneously
    tb_all_changed = TitleBlock("Project Beta", "Company Y", "2026-06-23", "v2.0")
    res_all = compare_title(tb_base, tb_all_changed)
    assert res_all == {
        "title": "Project Beta",
        "company": "Company Y",
        "date": "2026-06-23",
        "revision": "v2.0"
    }

    # Edge case 3: Single property change (Partial update)
    tb_rev_changed = TitleBlock("Project Alpha", "Company X", "2026-01-01", "v1.1")
    res_partial = compare_title(tb_base, tb_rev_changed)
    assert res_partial == {"revision": "v1.1"}

    # Edge case 4: Empty strings as valid values
    tb_empty = TitleBlock("", "", "", "")
    res_empty = compare_title(tb_base, tb_empty)
    assert res_empty == {
        "title": "",
        "company": "",
        "date": "",
        "revision": ""
    }