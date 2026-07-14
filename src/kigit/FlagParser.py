from kigit.Schema_Parser.Classes import SchemaDisplaySetting

def parse_detail_flags(arguments) -> SchemaDisplaySetting:
    """
    Parses detail flags into a SchemaDisplaySetting.
    Uppercase -> True (Full detail)
    Lowercase -> False (Collapsed detail)
    Missing   -> None (No detail)
    """
    # Safety fallback in case flags_str is somehow None or empty
    if not flags_str:
        flags_str = "WTY" #"WyDtS"
    
    if arguments.v == True:
        verbose = True
    else:
        verbose = None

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
        removed_sym = verbose
    )