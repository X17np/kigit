from kigit.Schema_Parser.Classes import SchemaDisplaySetting

def parse_detail_flags(flags_str: str) -> SchemaDisplaySetting:
    """
    Parses a string of detail flags into a SchemaDisplaySetting.
    Uppercase -> True (Full detail)
    Lowercase -> False (Collapsed detail)
    Missing   -> None (No detail)
    """
    # Safety fallback in case flags_str is somehow None or empty
    if not flags_str:
        flags_str = "WTY" #"WyDtS"

    # Helper function to check for upper/lower case presence
    def get_state(char: str):
        if char.upper() in flags_str:
            return True
        if char.lower() in flags_str:
            return False
        return None

    return SchemaDisplaySetting(
        wire=True,
        title=True,
        symbol=True,
        subsheet=True,
        value= True,
        reference= True,
        position= True,
        rotation= True,
        footprint= True,
        description= True,
        dnp= True,
        in_bom= True,
        on_board= True,
        added_sym=True,
        removed_sym=True
    )