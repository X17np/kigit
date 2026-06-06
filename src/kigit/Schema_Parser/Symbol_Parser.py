from . import Classes as classes

from . import Tokenize_Schema as tokenize

def parse_kicad_schematic_for_symbols(file : str):
    """
    Parse all placed symbols from a KiCad schematic file.

    Only symbols outside the lib_symbols section are converted into
    Symbol objects because lib_symbols contains symbol definitions,
    not placed schematic instances.
    """
    tokens = tokenize.tokenize_kicad_schematic(file)
    symbols = []
    index = 0
    lib_symbols_depth = None
    depth = 0

    while index < len(tokens):
        token = tokens[index]

        if token == "(":
            if starts_lib_symbols_expression(tokens, index):
                lib_symbols_depth = depth + 1

            if lib_symbols_depth is None and starts_symbol_expression(tokens, index):
                symbol_tokens, index = read_expression(tokens, index)
                symbol = create_symbol(symbol_tokens)
                symbols.append(symbol)
                continue

            depth += 1
            index += 1
            continue

        if token == ")":
            if lib_symbols_depth is not None and depth == lib_symbols_depth:
                lib_symbols_depth = None

            depth -= 1
            index += 1
            continue

        index += 1

    return symbols

def starts_symbol_expression(tokens, index):
    """
    Check whether the current token position begins a symbol expression.

    A symbol expression starts like:
    ( symbol ... )
    """
    if index + 1 >= len(tokens):
        return False

    return tokens[index] == "(" and tokens[index + 1] == "symbol"

def starts_lib_symbols_expression(tokens, index):
    """
    Check whether the current token position begins a lib_symbols expression.
    """
    if index + 1 >= len(tokens):
        return False

    return tokens[index] == "(" and tokens[index + 1] == "lib_symbols"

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

    raise ValueError("Unterminated expression in schematic file.")


def create_symbol(symbol_tokens):
    """
    Build a Symbol object from the tokens of one symbol expression.

    The parser extracts:
    - the symbol value
    - the symbol reference
    - the symbol position
    - the symbol uuid
    """
    value = read_property_value(symbol_tokens, "Value")
    reference = read_property_value(symbol_tokens, "Reference")
    position = read_symbol_position(symbol_tokens)
    uuid = read_symbol_uuid(symbol_tokens)

    return classes.Symbol(value, reference, uuid, position)


def read_property_value(symbol_tokens, property_name):
    """
    Find and return the value of a symbol property.

    KiCad symbol properties usually look like:
    ( property "Reference" "R1" ... )
    ( property "Value" "10k" ... )

    The parser reads the second string after the property keyword because
    that is the stored value of the property.
    """
    index = 0

    while index < len(symbol_tokens) - 4:
        if (
            symbol_tokens[index] == "("
            and symbol_tokens[index + 1] == "property"
            and symbol_tokens[index + 2] == property_name
        ):
            return symbol_tokens[index + 3]

        index += 1

    raise ValueError(f"Symbol is missing the {property_name} property.")


def read_symbol_position(symbol_tokens):
    """
    Find and return the position of a symbol.

    KiCad symbols usually store position like:
    ( at x y rotation )

    This parser returns only the x and y coordinates because the Symbol
    class stores position as a tuple.
    """
    index = 0

    while index < len(symbol_tokens) - 5:
        if (
            symbol_tokens[index] == "("
            and symbol_tokens[index + 1] == "at"
            and symbol_tokens[index + 5] == ")"
        ):
            x_position = float(symbol_tokens[index + 2])
            y_position = float(symbol_tokens[index + 3])
            return (x_position, y_position)

        index += 1

    raise ValueError("Symbol is missing a valid position.")

def read_symbol_uuid(symbol_tokens):
    """
    Find and return the UUID of a symbol.

    KiCad symbols usually store the UUID like:
    ( uuid "..." )
    """
    index = 0

    while index < len(symbol_tokens) - 3:
        if (
            symbol_tokens[index] == "("
            and symbol_tokens[index + 1] == "uuid"
            and symbol_tokens[index + 3] == ")"
        ):
            return symbol_tokens[index + 2]

        index += 1

    raise ValueError("Symbol is missing a uuid.")