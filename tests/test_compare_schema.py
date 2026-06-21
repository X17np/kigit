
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
    # Base setup
    s1 = Symbol("10k", "R1", "uuid1", (100, 100))
    s2 = Symbol("1uF", "C1", "uuid2", (200, 200))
    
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
    assert len(res_no_change["modified"]) == 0

    # Edge case 3: Single symbol has ALL properties changed simultaneously
    s1_all_changed = Symbol("22k", "R1_new", "uuid1", (150, 150))
    res_multi = compare_symbols([s1], [s1_all_changed])
    assert res_multi["value_changes"] == 1
    assert res_multi["position_changes"] == 1
    assert res_multi["reference_changes"] == 1
    assert len(res_multi["modified"]) == 1
    assert res_multi["modified"][0]["val_changed"] is True
    assert res_multi["modified"][0]["pos_changed"] is True
    assert res_multi["modified"][0]["ref_changed"] is True

    # Edge case 4: Total swap (old removed, completely new added)
    s3_new = Symbol("100n", "C2", "uuid3", (300, 300))
    res_swap = compare_symbols([s1], [s3_new])
    assert res_swap["added_count"] == 1
    assert res_swap["removed_count"] == 1
    assert res_swap["value_changes"] == 0
    assert len(res_swap["added"]) == 1
    assert len(res_swap["removed"]) == 1
    assert res_swap["added"][0].uuid == "uuid3"
    assert res_swap["removed"][0].uuid == "uuid1"