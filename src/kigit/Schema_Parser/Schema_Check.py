import Get_Schematic as gc
import Symbol_Parser as sp
import Wire_Parser as wp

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
    


commit1 = get_info_from_schema(None, "test")
commit2 = get_info_from_schema(None, "test_after")