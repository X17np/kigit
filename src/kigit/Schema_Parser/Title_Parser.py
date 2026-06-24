from . import Classes as classes

from . import Tokenize_Schema as tokenize

def parse_kicad_schematic_for_title_block(file : str):
    """
    Parse the title block from a KiCad schematic file.

    Only the title_block section is converted into a TitleBlock object
    because it contains the schematic metadata.
    """
    tokens = tokenize.tokenize_kicad_schematic(file)
    index = 0

    while index < len(tokens):
        if starts_title_block_expression(tokens, index):
            title_block_tokens, index = read_expression(tokens, index)
            title_block = create_title_block(title_block_tokens)
            return title_block

        index += 1

    # if no titleblock is found return None
    return None

def starts_title_block_expression(tokens, index):
    """
    Check whether the current token position begins a title_block expression.

    A title_block expression starts like:
    ( title_block ... )
    """
    if index + 1 >= len(tokens):
        return False

    return tokens[index] == "(" and tokens[index + 1] == "title_block"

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

def create_title_block(title_block_tokens):
    """
    Build a TitleBlock object from the tokens of one title_block expression.

    The parser extracts:
    - the schematic title
    - the company
    - the date
    - the revision
    - the comments
    """
    title = read_title_block_title(title_block_tokens)
    company = read_title_block_company(title_block_tokens)
    date = read_title_block_date(title_block_tokens)
    revision = read_title_block_revision(title_block_tokens)
    comments = read_title_block_comments(title_block_tokens)

    return classes.TitleBlock(title, company, date, revision, comments)

def read_title_block_title(title_block_tokens):
    """
    Find and return the title of a title block.

    KiCad title blocks usually store the title like:
    ( title "Project Name" )
    """
    index = 0

    while index < len(title_block_tokens) - 3:
        if (
            title_block_tokens[index] == "("
            and title_block_tokens[index + 1] == "title"
            and title_block_tokens[index + 3] == ")"
        ):
            return title_block_tokens[index + 2]

        index += 1

    return None  # Title is optional, return None if not found


def read_title_block_company(title_block_tokens):
    """
    Find and return the company of a title block.

    KiCad title blocks usually store the company like:
    ( company "Company Name" )
    """
    index = 0

    while index < len(title_block_tokens) - 3:
        if (
            title_block_tokens[index] == "("
            and title_block_tokens[index + 1] == "company"
            and title_block_tokens[index + 3] == ")"
        ):
            return title_block_tokens[index + 2]

        index += 1

    return None  # Company is optional, return None if not found


def read_title_block_date(title_block_tokens):
    """
    Find and return the date of a title block.

    KiCad title blocks usually store the date like:
    ( date "2026-06-21" )
    """
    index = 0

    while index < len(title_block_tokens) - 3:
        if (
            title_block_tokens[index] == "("
            and title_block_tokens[index + 1] == "date"
            and title_block_tokens[index + 3] == ")"
        ):
            return title_block_tokens[index + 2]

        index += 1

    return None  # Date is optional, return None if not found


def read_title_block_revision(title_block_tokens):
    """
    Find and return the revision of a title block.

    KiCad title blocks usually store the revision like:
    ( rev "A" )
    """
    index = 0

    while index < len(title_block_tokens) - 3:
        if (
            title_block_tokens[index] == "("
            and title_block_tokens[index + 1] == "rev"
            and title_block_tokens[index + 3] == ")"
        ):
            return title_block_tokens[index + 2]

        index += 1

    return None  # Revision is optional, return None if not found

def read_title_block_comments(title_block_tokens):
    """
    Find and return the comments of a title block.

    KiCad title blocks usually store comments like:
    ( comment 1 "..." )
    """
    comments = []
    index = 0

    while index < len(title_block_tokens) - 4:
        if (
            title_block_tokens[index] == "("
            and title_block_tokens[index + 1] == "comment"
            and title_block_tokens[index + 4] == ")"
        ):
            comments.append((title_block_tokens[index + 2], title_block_tokens[index + 3]))

        index += 1

    return comments