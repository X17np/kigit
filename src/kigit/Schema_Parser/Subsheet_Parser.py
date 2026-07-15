from . import Classes as classes

from . import Tokenize_Schema as tokenize


def parse_kicad_schematic_for_subsheets(file: str):
    """
    Parse all placed subsheets from a KiCad schematic file.

    Only sheet expressions are converted into Subsheet objects.
    """
    tokens = tokenize.tokenize_kicad_schematic(file)
    subsheets = []
    index = 0

    while index < len(tokens):
        if starts_subsheet_expression(tokens, index):
            subsheet_tokens, index = read_expression(tokens, index)
            subsheet = create_subsheet(subsheet_tokens)
            subsheets.append(subsheet)
            continue

        index += 1

    return subsheets


def starts_subsheet_expression(tokens, index):
    """
    Check whether the current token position begins a sheet expression.

    A subsheet expression starts like:
    ( sheet ... )
    """
    if index + 1 >= len(tokens):
        return False

    return tokens[index] == "(" and tokens[index + 1] == "sheet"


def read_expression(tokens, start_index):
    """
    Read one complete parenthesized expression from the token list.

    Because KiCad files are nested, we track parenthesis depth until the
    expression closes at depth zero again.
    """
    depth = 0
    expression_tokens = []
    index = start_index

    while index < len(tokens):
        token = tokens[index]
        expression_tokens.append(token)

        if token == "(":
            depth += 1
        elif token == ")":
            depth -= 1

            if depth == 0:
                return expression_tokens, index + 1

        index += 1

    raise ValueError("Unterminated expression in schematic file.")


def create_subsheet(subsheet_tokens):
    """
    Build a Subsheet object from the tokens of one sheet expression.

    The parser extracts:
    - the subsheet uuid
    - the subsheet sheetname
    - the subsheet sheetfile
    - the subsheet position
    - the subsheet size
    """
    uuid = read_subsheet_uuid(subsheet_tokens)
    sheetname = read_subsheet_sheetname(subsheet_tokens)
    sheetfile = read_subsheet_sheetfile(subsheet_tokens)
    position = read_subsheet_position(subsheet_tokens)
    size = read_subsheet_size(subsheet_tokens)

    return classes.Subsheet(uuid, sheetname, sheetfile, position, size)


def read_property_value(subsheet_tokens, property_name):
    """
    Find and return the value of a subsheet property.

    KiCad sheet properties usually look like:
    ( property "Sheetname" "Power" ... )
    ( property "Sheetfile" "power.kicad_sch" ... )

    The parser reads the second string after the property keyword because
    that is the stored value of the property.
    """
    index = 0

    while index < len(subsheet_tokens) - 4:
        if (
            subsheet_tokens[index] == "("
            and subsheet_tokens[index + 1] == "property"
            and subsheet_tokens[index + 2] == property_name
        ):
            return subsheet_tokens[index + 3]

        index += 1

    raise ValueError(f"Subsheet is missing the {property_name} property.")


def read_subsheet_sheetname(subsheet_tokens, property_name="Sheetname"):
    """
    Find and return the sheet name of a subsheet.

    KiCad sheet properties usually look like:
    ( property "Sheetname" "Power" ... )
    """
    return read_property_value(subsheet_tokens, property_name)


def read_subsheet_sheetfile(subsheet_tokens, property_name="Sheetfile"):
    """
    Find and return the sheet file of a subsheet.

    KiCad sheet properties usually look like:
    ( property "Sheetfile" "power.kicad_sch" ... )
    """
    return read_property_value(subsheet_tokens, property_name)


def read_subsheet_position(subsheet_tokens):
    """
    Find and return the position of a subsheet.

    KiCad sheets usually store position like:
    ( at x y rotation )

    This parser returns only the x and y coordinates because the Subsheet
    class stores position as a tuple.
    """
    index = 0

    while index < len(subsheet_tokens) - 5:
        if (
            subsheet_tokens[index] == "("
            and subsheet_tokens[index + 1] == "at"
            and subsheet_tokens[index + 5] == ")"
        ):
            x_position = float(subsheet_tokens[index + 2])
            y_position = float(subsheet_tokens[index + 3])
            return (x_position, y_position)

        index += 1

    raise ValueError("Subsheet is missing a valid position.")


def read_subsheet_size(subsheet_tokens):
    """
    Find and return the size of a subsheet.

    KiCad sheets usually store size like:
    ( size width height )
    """
    index = 0

    while index < len(subsheet_tokens) - 4:
        if (
            subsheet_tokens[index] == "("
            and subsheet_tokens[index + 1] == "size"
            and subsheet_tokens[index + 4] == ")"
        ):
            width = float(subsheet_tokens[index + 2])
            height = float(subsheet_tokens[index + 3])
            return (width, height)

        index += 1

    raise ValueError("Subsheet is missing a valid size.")


def read_subsheet_rotation(subsheet_tokens):
    """
    Find and return the rotation of a subsheet.

    KiCad sheets usually store position and rotation like:
    ( at x y rotation )
    """
    index = 0

    while index < len(subsheet_tokens) - 5:
        if (
            subsheet_tokens[index] == "("
            and subsheet_tokens[index + 1] == "at"
            and subsheet_tokens[index + 5] == ")"
        ):
            return float(subsheet_tokens[index + 4])

        index += 1

    raise ValueError("Subsheet is missing a valid rotation.")


def read_subsheet_uuid(subsheet_tokens):
    """
    Find and return the UUID of a subsheet.

    KiCad sheets usually store the UUID like:
    ( uuid "..." )
    """
    index = 0

    while index < len(subsheet_tokens) - 3:
        if (
            subsheet_tokens[index] == "("
            and subsheet_tokens[index + 1] == "uuid"
            and subsheet_tokens[index + 3] == ")"
        ):
            return subsheet_tokens[index + 2]

        index += 1

    raise ValueError("Subsheet is missing a uuid.")
