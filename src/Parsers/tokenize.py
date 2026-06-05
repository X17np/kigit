def tokenize_kicad_schematic(file):
    """
    Read a KiCad schematic file and split its text into tokens.

    The tokenizer keeps parentheses as standalone tokens because they define
    the nested structure of the schematic. Quoted strings are kept together
    as one token, even when they contain spaces.
    """
    content = file.read()
    tokens = []
    current_token = []
    index = 0

    while index < len(content):
        current_character = content[index]

        # Whitespace ends the current token, if we are building one.
        if current_character.isspace():
            if current_token:
                tokens.append("".join(current_token))
                current_token = []
            index += 1
            continue

        # Parentheses are structural tokens in KiCad's S-expression format.
        if current_character in ("(", ")"):
            if current_token:
                tokens.append("".join(current_token))
                current_token = []
            tokens.append(current_character)
            index += 1
            continue

        # A quoted string must stay together as one token.
        if current_character == '"':
            if current_token:
                tokens.append("".join(current_token))
                current_token = []

            index += 1
            string_token = []

            while index < len(content):
                current_character = content[index]

                # Preserve escaped characters inside the string.
                if current_character == "\\":
                    if index + 1 >= len(content):
                        raise ValueError("Invalid escape sequence in quoted string.")
                    string_token.append(content[index + 1])
                    index += 2
                    continue

                # The closing quote ends the string token.
                if current_character == '"':
                    break

                string_token.append(current_character)
                index += 1

            if index >= len(content):
                raise ValueError("Unterminated quoted string in schematic file.")

            tokens.append("".join(string_token))
            index += 1
            continue

        # Any other character belongs to a regular token.
        current_token.append(current_character)
        index += 1

    # Add the last token if the file ended while building one.
    if current_token:
        tokens.append("".join(current_token))

    # KiCad schematic structure depends on balanced parentheses.
    if tokens.count("(") != tokens.count(")"):
        raise ValueError("Unbalanced parentheses in schematic file.")

    return tokens
