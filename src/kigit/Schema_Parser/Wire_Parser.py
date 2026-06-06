from . import Classes as classes
from . import Tokenize_Schema as tokenize

def parse_kicad_schematic_for_wires(file: str):
    """
    Parse all wire definitions from a KiCad schematic file.

    Each wire is read from the token stream, converted into a Wire object,
    and added to the result list.
    """
    tokens = tokenize.tokenize_kicad_schematic(file)
    wires = []
    index = 0

    while index < len(tokens):
        # Move forward until we find the beginning of a wire expression.
        if not starts_wire_expression(tokens, index):
            index += 1
            continue

        # Read the complete nested wire expression from the current position.
        wire_tokens, index = read_expression(tokens, index)

        # Convert the wire expression into a Wire object.
        wire = create_wire(wire_tokens)
        wires.append(wire)

    return wires


def starts_wire_expression(tokens, index):
    """
    Check whether the current token position begins a wire expression.

    A wire expression starts like:
    ( wire ( ... ) )
    """
    if index + 2 >= len(tokens):
        return False

    return (
        tokens[index] == "("
        and tokens[index + 1] == "wire"
        and tokens[index + 2] == "("
    )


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

            # When depth returns to zero, the full expression is complete.
            if depth == 0:
                return expression_tokens, index + 1

        index += 1

    raise ValueError("Unterminated wire expression in schematic file.")


def create_wire(wire_tokens):
    """
    Build a Wire object from the tokens of one wire expression.

    The parser extracts:
    - the wire UUID
    - the start point
    - the end point
    """
    uuid = read_wire_uuid(wire_tokens)
    start = read_wire_point(wire_tokens, "pts", "xy", 0)
    end = read_wire_point(wire_tokens, "pts", "xy", 1)

    return classes.Wire(uuid, start, end)


def read_wire_uuid(wire_tokens):
    """
    Find and return the UUID inside a wire expression.

    Expected shape:
    ( uuid some-value )
    """
    index = 0

    while index < len(wire_tokens) - 3:
        if (
            wire_tokens[index] == "("
            and wire_tokens[index + 1] == "uuid"
            and wire_tokens[index + 3] == ")"
        ):
            return wire_tokens[index + 2]

        index += 1

    raise ValueError("Wire is missing a uuid.")


def read_wire_point(wire_tokens, container_name, point_name, point_index):
    """
    Read one point from the wire's point list.

    KiCad wires usually store points inside a structure like:
    ( pts ( xy x1 y1 ) ( xy x2 y2 ) )

    point_index selects which point to read:
    - 0 for the first point
    - 1 for the second point
    """
    index = 0
    found_container = False
    found_points = 0

    while index < len(wire_tokens) - 1:
        # First locate the requested container, such as ( pts ... ).
        if (
            not found_container
            and wire_tokens[index] == "("
            and wire_tokens[index + 1] == container_name
        ):
            found_container = True
            index += 2
            continue

        # After entering the container, count xy points until we reach
        # the point requested by point_index.
        if (
            found_container
            and index + 4 < len(wire_tokens)
            and wire_tokens[index] == "("
            and wire_tokens[index + 1] == point_name
            and wire_tokens[index + 4] == ")"
        ):
            if found_points == point_index:
                x_position = float(wire_tokens[index + 2])
                y_position = float(wire_tokens[index + 3])
                return (x_position, y_position)

            found_points += 1

        index += 1

    raise ValueError("Wire is missing a required point.")