from kigit.Schema_Parser.Classes import SchemaDisplaySetting

def parse_detail_flags(arguments) -> SchemaDisplaySetting:
    """
    Parses detail flags into a SchemaDisplaySetting.
    Uppercase -> True (Full detail)
    Lowercase -> False (Collapsed detail)
    Missing   -> None (No detail)
    """
    
    if arguments.w == None and arguments.t == None and arguments.y == None and arguments.s == None and arguments.e == None:
        arguments.w = True
        arguments.t = True
        arguments.y = True
        arguments.s = True
        arguments.e = False

    return SchemaDisplaySetting(
        raw = arguments.raw,
        wire = arguments.w,
        title = arguments.t,
        symbol = arguments.y,
        subsheet = arguments.s,
        erc= arguments.e,
        
        value = True,
        reference = True,
        position = True,
        rotation = True,
        footprint = True,
        description = True,
        dnp = True,
        in_bom = True,
        on_board = True,
        added_sym = True,
        removed_sym = True
    )