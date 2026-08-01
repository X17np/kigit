class Symbol:
    def __init__(
        self,
        value: str,
        reference: str,
        uuid: str,
        position: tuple,
        rotation: float,
        footprint: str,
        description: str,
        in_bom: bool = False,
        on_board: bool = False,
        dnp: bool = False,
        custom_properties: dict = None
    ):
        self.value = value
        self.reference = reference
        self.uuid = uuid
        self.position = position
        self.rotation = rotation
        self.footprint = footprint
        self.description = description
        self.in_bom = in_bom
        self.on_board = on_board
        self.dnp = dnp
        self.custom_properties = custom_properties if custom_properties is not None else {}

class Wire:
    def __init__(self, uuid: str, start: tuple, end: tuple):
        self.uuid = uuid
        self.start = start
        self.end = end

class TitleBlock:
    def __init__(self, title: str, company: str, date: str, revision: str, comments: list = None):
        self.title = title
        self.company = company
        self.date = date
        self.revision = revision
        self.comments = comments if comments is not None else []

class Subsheet:
    def __init__(self, uuid: str, sheetname: str, sheetfile: str, position: tuple, size: tuple):
        self.uuid = uuid
        self.sheetname = sheetname
        self.sheetfile = sheetfile
        self.position = position
        self.size = size
    

class SchemaDisplaySetting:
    # if corresponding boolean is True then it will be shown fully, 
    # if it is False it will be collapsed, 
    # if it is None it will be not checked
    def __init__(
        self,
        wire: bool,
        title: bool,
        symbol: bool,
        subsheet: bool,
        # when this is true it gives a computer readable text output for piping into other tools
        raw: bool, 

        #filter symbols: IGNORE
        value: bool, reference: bool, position: bool, rotation: bool, footprint: bool, description: bool, 
        dnp: bool, in_bom: bool, on_board: bool, added_sym:bool, removed_sym:bool
        ):

        self.wire = wire
        self.symbol = symbol
        self.title = title
        self.subsheet = subsheet
        self.raw = raw
        
        # filter // IGNORE
        self.value = value
        self.reference = reference
        self.position = position
        self.rotation = rotation
        self.footprint = footprint
        self.description = description
        self.dnp = dnp
        self.in_bom = in_bom
        self.on_board = on_board
        self.added_sym = added_sym
        self.removed_sym = removed_sym


