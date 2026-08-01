import os
from git import Repo, InvalidGitRepositoryError, NoSuchPathError


def get_commit_label(repo: Repo, commit_hash: str) -> str:
    """
    Return a human-friendly label for the given commit reference.
    """
    try:
        commit = repo.commit(commit_hash)
    except Exception:
        # Let caller handle invalid commit if desired; return short ref as fallback
        return str(commit_hash)

    ch_upper = str(commit_hash).upper()
    if ch_upper == "HEAD":
        try:
            return f"HEAD [{repo.active_branch.name}]"
        except Exception:
            return f"HEAD [{commit.hexsha[:7]}]"

    # exact branch match?
    if commit_hash in (b.name for b in repo.branches):
        return f"[{commit_hash}]"

    # tag match?
    matched_tag = next((t.name for t in repo.tags if t.name == commit_hash), None)
    if matched_tag:
        return matched_tag

    return commit.hexsha[:7]

def get_schema_for_erc(commit_hash: str | None, schema_path: str) -> str:
    """
    Read a file from the repository (either from working tree or from a specific commit)
    and return its contents as a UTF-8 string.

    Args:
        commit_hash: None to read from working directory, or any git ref accepted by Repo.commit()
        schema_path: path to the file (absolute or relative). Must be inside the repo.

    Returns:
        file content as a string.

    Raises:
        RuntimeError: if cwd is not the repository root
        FileNotFoundError: if the file doesn't exist (in working dir or in commit)
        ValueError: if the commit/ref is invalid
        RuntimeError: if the file contents are not valid UTF-8
    """
    cwd = os.getcwd()
    try:
        repo = Repo(cwd, search_parent_directories=False)
    except (InvalidGitRepositoryError, NoSuchPathError) as exc:
        raise RuntimeError(f"No Git repository found at current working directory: {cwd}") from exc

    # Enforce repo root == cwd
    repo_root = os.path.abspath(repo.working_tree_dir)
    cwd_abs = os.path.abspath(cwd)
    if repo_root != cwd_abs:
        raise RuntimeError(
            f"kigit must be run from the repository root. Repo root is '{repo_root}', cwd is '{cwd_abs}'."
        )

    # Normalize and ensure the target file is inside the repository
    abs_schema_path = os.path.abspath(schema_path)
    try:
        common = os.path.commonpath([repo_root, abs_schema_path])
    except ValueError:
        # Different drives on Windows, treat as not inside repo
        raise FileNotFoundError(f"File '{schema_path}' is not inside the repository '{repo_root}'")

    if common != repo_root:
        raise FileNotFoundError(f"File '{schema_path}' is not inside the repository '{repo_root}'")

    # Convert to git tree path (use forward slashes for git)
    git_relative_path = os.path.relpath(abs_schema_path, repo_root).replace(os.sep, "/")

    # CASE 1: read from working directory
    if commit_hash is None:
        if not os.path.exists(abs_schema_path):
            raise FileNotFoundError(f"File '{schema_path}' not found in the working directory.")
        with open(abs_schema_path, "r", encoding="utf-8") as f:
            return f.read()

    # CASE 2: read from git history
    try:
        commit = repo.commit(commit_hash)
    except Exception as exc:
        raise ValueError(f"Invalid commit/reference: {commit_hash}") from exc

    # Traverse the commit tree (safe for nested paths)
    node = commit.tree
    for part in git_relative_path.split("/"):
        try:
            node = node[part]
        except KeyError:
            raise FileNotFoundError(f"File '{git_relative_path}' not found in commit '{commit_hash}'")

    try:
        content_bytes = node.data_stream.read()
    except Exception as exc:
        raise RuntimeError(f"Failed to read blob for '{git_relative_path}' in '{commit_hash}': {exc}") from exc

    try:
        return content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise RuntimeError(f"File '{git_relative_path}' in commit '{commit_hash}' is not valid UTF-8 text.")