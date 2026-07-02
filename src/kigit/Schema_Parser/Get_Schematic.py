import os
from git import Repo, InvalidGitRepositoryError, NoSuchPathError


def get_schema_from_commit(commit_hash: str | None, schema_path: str) -> tuple[str, str]:
    """
    Reads a .kicad_sch file either from a Git commit or working directory.
    Returns a tuple of (file_content, resolved_commit_label).
    """
    #print("Debug: Schema path: ", schema_path, " Commit hash ", commit_hash)
    try:
        repo = Repo(os.getcwd(), search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError):
        raise RuntimeError(f"No Git-Repository was found here {os.getcwd()}")

    # Convert path to absolute, then make it relative to the repository root
    abs_schema_path = os.path.abspath(schema_path)
    repo_root = os.path.abspath(repo.working_tree_dir)
    
    # Git objects internal paths always use forward slashes '/'
    git_relative_path = os.path.relpath(abs_schema_path, repo_root).replace(os.sep, "/")

    # =========================
    # CASE 1: Working Directory (uncommitted)
    # =========================
    if commit_hash is None:
        if not os.path.exists(abs_schema_path):
            raise FileNotFoundError(
                f"File '{schema_path}' not found in the working directory."
            )

        with open(abs_schema_path, "r", encoding="utf-8") as f:
            #print("Debug: Completed Get Schematic working dir")
            return f.read(), "Working Dir"

    # =========================
    # CASE 2: Git History (commit)
    # =========================
    try:
        commit = repo.commit(commit_hash)
    except Exception as exc:
        raise ValueError(f"Invalid commit reference: {commit_hash}") from exc

    # Resolve human-readable label (e.g., HEAD -> branch_name or short hash)
    if commit_hash.upper() == "HEAD":
        try:
            label = f"HEAD ({repo.active_branch.name})"
        except TypeError:
            label = f"HEAD ({commit.hexsha[:7]})"
    elif commit_hash in repo.heads:
        label = f"{commit_hash} ({commit.hexsha[:7]})"
    else:
        label = commit.hexsha[:7]

    try:
        # Access the blob directly via its relative path in the git tree
        blob = commit.tree[git_relative_path]
    except KeyError:
        raise FileNotFoundError(
            f"File '{git_relative_path}' not found in commit '{commit_hash}'"
        )
    
    #print("Debug: Completed Get Schematic git history")
    return blob.data_stream.read().decode("utf-8"), label