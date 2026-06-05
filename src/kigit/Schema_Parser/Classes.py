class Symbol:
    def __init__(self, value: str, reference: str, uuid: str, position: tuple):
        self.value = value
        self.reference = reference
        self.uuid = uuid
        self.position = position

class Wire:
    def __init__(self, uuid: str, start: tuple, end: tuple):
        self.uuid = uuid
        self.start = start
        self.end = end

