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


    return SchemaDisplaySetting(
        wire = arguments.w,
        title = arguments.t,
        symbol = arguments.y,
        subsheet = arguments.s,

        erc= arguments.e,

        raw = arguments.raw,
        #csv = arguments.csv
    )