import os
from git import Repo, InvalidGitRepositoryError, NoSuchPathError


def get_schema_from_commit(commit_hash: str | None, schema_path: str) -> str:
    """
    Reads a .kicad_sch file either:
    - from a Git commit (historical)
    - or from the current working directory (uncommitted state), if `commit_hash=None`
    """

    try:
        repo = Repo(os.getcwd(), search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError):
        raise RuntimeError(f"No Git-Repository was found here {os.getcwd()}")

    # =========================
    # CASE 1: Working Directory (uncommitted)
    # =========================
    if commit_hash is None:
        full_path = os.path.join(repo.working_tree_dir, schema_path)

        if not os.path.exists(full_path):
            raise FileNotFoundError(
                f"File '{schema_path}' not found in the working directory."
            )

        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    # =========================
    # CASE 2: Git History (commit)
    # =========================
    try:
        commit = repo.commit(commit_hash)
    except Exception as exc:
        raise ValueError(f"Invalid commit reference: {commit_hash}") from exc

    try:
        # Access the blob directly via its relative path in the git tree
        blob = commit.tree[schema_path]
    except KeyError:
        raise FileNotFoundError(
            f"File '{schema_path}' not found in commit '{commit_hash}'"
        )

    return blob.data_stream.read().decode("utf-8")