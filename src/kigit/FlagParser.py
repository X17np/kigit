from kigit.Schema_Parser.Classes import SchemaDisplaySetting

def parse_detail_flags(arguments) -> SchemaDisplaySetting:
    """
    Parses detail flags into a SchemaDisplaySetting.
    Uppercase -> True (Full detail)
    Lowercase -> False (Collapsed detail)
    Missing   -> None (No detail)
    """
    
    if arguments.w == None and arguments.t == None and arguments.y == None and arguments.s == None:
        arguments.w = True
        arguments.t = True
        arguments.y = True
        arguments.s = True

    if arguments.verbose == True:
        not_verbose = None
    else:
        not_verbose = True

    return SchemaDisplaySetting(
        raw = arguments.raw,
        wire = arguments.w,
        title = arguments.t,
        symbol = arguments.y,

        subsheet = arguments.s,
        
        value = not_verbose,
        reference = not_verbose,
        position = not_verbose,
        rotation = not_verbose,
        footprint = not_verbose,
        description = not_verbose,
        dnp = not_verbose,
        in_bom = not_verbose,
        on_board = not_verbose,
        added_sym = not_verbose,
        removed_sym = not_verbose
    )