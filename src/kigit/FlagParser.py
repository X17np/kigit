from kigit.Schema_Parser.Classes import SchemaDisplaySetting

def parse_detail_flags(arguments) -> SchemaDisplaySetting:
    """
    Parses detail flags into a SchemaDisplaySetting.
    Uppercase -> True (Full detail)
    Lowercase -> False (Collapsed detail)
    Missing   -> None (No detail)
    """
    
    if arguments.v == True:
        verbose = True
    else:
        verbose = None
    
    if arguments.r == True:
        rawbool = True
    else:
        rawbool = False

    return SchemaDisplaySetting(
        wire = arguments.w,
        title = arguments.t,
        symbol = arguments.s,
        subsheet = verbose,
        value = verbose,
        reference = verbose,
        position = verbose,
        rotation = verbose,
        footprint = verbose,
        description = verbose,
        dnp = verbose,
        in_bom = verbose,
        on_board = verbose,
        added_sym = verbose,
        removed_sym = verbose,
        raw = rawbool
    )