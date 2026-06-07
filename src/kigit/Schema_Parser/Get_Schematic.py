import os
from git import Repo, InvalidGitRepositoryError, NoSuchPathError


def get_schema_from_commit(commit_hash: str | None, schema_name: str) -> str:
    """
    Liest eine .kicad_sch Datei entweder:
    - aus einem Git-Commit (historisch)
    - oder aus dem aktuellen Working Directory (uncommitted state), wenn commit_hash=None
    """

    try:
        repo = Repo(os.getcwd(), search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError):
        raise RuntimeError(f"Kein Git-Repository gefunden in {os.getcwd()}")

    target_filename = f"{schema_name}.kicad_sch"

    # =========================
    # CASE 1: Working Directory (uncommitted)
    # =========================
    if commit_hash is None:
        matches = []

        for root, dirs, files in os.walk(repo.working_tree_dir):
            # IGNORE .history folders
            dirs[:] = [d for d in dirs if d != ".history"]

            if target_filename in files:
                full_path = os.path.join(root, target_filename)
                matches.append(full_path)

        if not matches:
            raise FileNotFoundError(
                f"Datei '{target_filename}' nicht im Working Directory gefunden."
            )

        if len(matches) > 1:
            raise ValueError(
                "Mehrdeutige Datei im Working Directory gefunden:\n"
                + "\n".join(matches)
            )

        with open(matches[0], "r", encoding="utf-8") as f:
            return f.read()

    # =========================
    # CASE 2: Git History (commit)
    # =========================
    try:
        commit = repo.commit(commit_hash)
    except Exception as exc:
        raise ValueError(f"Ungültige Commit-Referenz: {commit_hash}") from exc

    matches = []

    def walk_tree(tree, current_path=""):
        for item in tree:
            # IGNORE .history folders in git tree
            if item.type == "tree" and item.name == ".history":
                continue

            if item.type == "tree":
                walk_tree(
                    item,
                    f"{current_path}/{item.name}" if current_path else item.name
                )

            elif item.type == "blob" and item.name == target_filename:
                matches.append(item)

    walk_tree(commit.tree)

    if not matches:
        raise FileNotFoundError(
            f"Datei '{target_filename}' im Commit '{commit_hash}' nicht gefunden."
        )

    if len(matches) > 1:
        paths = [m.path for m in matches]
        raise ValueError(
            "Mehrdeutige Datei im Commit gefunden:\n" + "\n".join(paths)
        )

    return matches[0].data_stream.read().decode("utf-8")