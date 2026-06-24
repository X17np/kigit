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

