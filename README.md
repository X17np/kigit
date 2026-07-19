Hier ist das aktualisierte und bereinigte `README.md` für dein GitHub-Repository, direkt kopierbar als Code-Block:

```markdown
# KiCad Diff Tool

A command-line interface (CLI) tool to calculate and compare differences in KiCad schematic files. This tool uses Git to compare your local uncommitted files against a specific commit, or to compare two different commits. It parses the schematic S-expressions to track **added, removed, and moved wires** as well as **added, removed, and modified symbols**.

## Features
* **Git Integration**: Directly reads `.kicad_sch` files from your Git history using commit hashes. Automatically compares against your uncommitted working directory if a second commit is not provided.
* **Auto-detection**: Automatically finds the `.kicad_sch` file in your working directory if one isn't explicitly provided.
* **Wire Comparison**: Calculates the exact number of added wires, deleted wires, and wires that have had their positions changed.
* **Symbol Comparison**: Tracks changes to schematic symbols, detecting additions, removals, and modifications to a symbol's value, reference, or position.
* **ERC Comparison**: Integrates with the KiCad CLI to compare the Electrical Rules Check (ERC) reports between both versions, highlighting newly introduced and fixed errors directly in your terminal.
* **Granular Output Control**: Fine-tune verbosity for individual elements (Wires, Symbols, Titles, Subsheets) using dedicated case-sensitive flags.
* **Raw Export**: Output results in raw, Tab-Separated Values (TSV) format for easy scripting and post-processing.

## Installation

You can install the tool directly from the pre-built `.whl` file available in the [Releases](../../releases) section. We recommend using `uv tool` or `pipx` to install it in an isolated environment.

**Using `uv` (Recommended):**
```bash
uv tool install <filename>.whl
```

**Using `pipx`:**
```bash
pipx install <filename>.whl
```

**Using `pip`:**
```bash
pip install <filename>.whl
```

## Requirements
* Python 3.x
* `git` must be installed and accessible in your system's PATH.
* The command must be run inside a valid Git repository.
* **Optional:** KiCad (specifically `kicad-cli`) must be installed and accessible in your system's PATH if you wish to use the ERC (`-e`) feature.

## Usage

Once installed, you can use the CLI from your terminal. File names and commits are evaluated automatically where possible.

### 1. Compare Current Working Directory Against HEAD

If you run the command without any arguments, it will automatically find the schematic in your current directory and compare its uncommitted state against the `HEAD` commit.

```bash
kigit2

```

### 2. Compare Current Working Directory Against a Specific Commit

To compare the current uncommitted state against a specific historical commit, provide the commit hash as the first positional argument.

```bash
kigit2 1a2b3c4
```

### 3. Compare Two Specific Commits

To compare how a schematic changed between two historical commits, provide both commit hashes as positional arguments.

```bash
kigit2 1a2b3c4 5d6e7f8
```

### 4. Run an ERC Diff Check

You can trigger an Electrical Rules Check comparison by passing the `-e` flag. It generates ERCs for both specified versions and prints newly introduced and fixed errors straight to the terminal.

```bash
kigit2 -e
```

### 5. Control Output Verbosity

By default, the tool displays full details for all categories (`T`, `S`, `Y`, `W`). You can collapse individual details into a summary by using lowercase flags (e.g., `-w` to collapse wires while keeping others at full detail).

```bash
# Show collapsed details for wires, but keep everything else at full detail
kigit2 -w

# Show full details for symbols, collapse titles
kigit2 -Yt
```

### 6. Raw TSV Output

If you need to process the data with external tools or scripts, pass the `-r` or `--raw` flag to get a Tab-Separated Values format.

```bash
kigit2 --raw
```

*Note: The raw output always contains the complete un-collapsed data set. Category verbosity flags have no effect when raw output is enabled.*

## Command Line Arguments

| Argument | Description | Required | Default |
| --- | --- | --- | --- |
| `-h`, `--help` | Shows the help message and exits. | No |  |
| `c1` | *(Positional)* Identifier of the first commit (the "before" state). Will use `HEAD` if not specified. | No | `None` |
| `c2` | *(Positional)* Identifier of the second commit (the "after" state). If omitted, the tool uses the uncommitted file in your working directory. | No | `None` |
| `--file` | Name of the schematic file to compare **without the extension** (e.g., `example.kicad_sch` -> `example`). If omitted, the tool will automatically choose a file in the working directory. | No | `None` |
| `-e` | Uses the KiCad CLI to perform an ERC comparison to identify newly introduced and fixed errors. Output is printed to the terminal. | No | `False` |
| `-r`, `--raw` | Gives raw output formatted in Tab-Separated Values (TSV). Overrides detail/collapse flags. | No | `False` |
| `-w`, `--wires` | Show collapsed details for wires. | No |  |
| `-W`, `--Wires` | Show full details for wires. | No | Active |
| `-y`, `--symbols` | Show collapsed details for symbols. | No |  |
| `-Y`, `--Symbols` | Show full details for symbols. | No | Active |
| `-t`, `--titles` | Show collapsed details for titles. | No |  |
| `-T`, `--Titles` | Show full details for titles. | No | Active |
| `-s`, `--subsheets` | Show collapsed details for subsheets. | No |  |
| `-S`, `--Subsheets` | Show full details for subsheets. | No | Active |