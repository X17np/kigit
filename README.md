# KiCad Diff Tool (kigit)

A command-line interface (CLI) tool to calculate and compare differences in KiCad schematic files. This tool uses Git to compare your local uncommitted files against a specific commit, or to compare two different commits. 

It parses the schematic S-expressions to track **added, removed, and moved wires**, **added, removed, and modified symbols** (including advanced properties), as well as changes to **subsheets** and **title blocks**.

## Features
* **Git Integration**: Directly reads `.kicad_sch` files from your Git history using commit hashes, branch names, or tags. Automatically compares against your uncommitted working directory if a second reference is not provided.
* **Smart Auto-detection**: Automatically finds the `.kicad_sch` file in your repository. If multiple schematics exist, it tries to infer the main schematic via `.kicad_pro` project files or provides a convenient **interactive selection prompt**.
* **Symbol Comparison**: Tracks changes to schematic symbols, detecting additions, removals, and modifications to a symbol's reference, value, position, rotation, footprint, description, status flags (`DNP`, `in_BOM`, `on_board`), and custom properties.
* **Wire Comparison**: Calculates the exact number of added wires, deleted wires, and wires that have had their start/end positions changed.
* **Subsheet & Title Block Tracking**: Detects modifications to subsheets (name, file, position, size swaps) and title block metadata (title, company, date, revision, comments).
* **ERC Comparison**: Integrates with the KiCad CLI (supports native and **Flatpak** installations) to compare Electrical Rules Check (ERC) reports between both versions. It highlights newly introduced and fixed errors directly in your terminal.
* **Rich Terminal UI**: Outputs beautifully formatted, responsive tables with color-coded diffs, aligned decimals, and smart path truncation using the `rich` library.
* **Granular Output Control**: Fine-tune verbosity for individual elements (Wires, Symbols, Titles, Subsheets) using dedicated case-sensitive flags.
* **Raw Export**: Output results in a raw, Tab-Separated Values (TSV) format for easy scripting and pipeline post-processing.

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
* **Optional:** KiCad (specifically `kicad-cli`) must be installed and accessible in your system's PATH to use the ERC (`-e`) feature. *(Note: Flatpak installations of KiCad are automatically detected and supported).*

## Usage

Once installed, you can use the CLI from your terminal. File names and commits are evaluated automatically where possible. 

*(Depending on your installation, the executable might be called `kigit` or `kigit2`)*

### 1. Compare Current Working Directory Against HEAD

If you run the command without any arguments, it will automatically find the schematic in your current directory and compare its uncommitted state against the `HEAD` commit.

```bash
kigit
```

### 2. Compare Current Working Directory Against a Specific Commit

To compare the current uncommitted state against a specific historical commit, provide the commit hash (or tag/branch name) as the first positional argument.

```bash
kigit 1a2b3c4
```

### 3. Compare Two Specific Commits

To compare how a schematic changed between two historical commits, provide both references as positional arguments.

```bash
kigit 1a2b3c4 5d6e7f8
```

### 4. Run an ERC Diff Check

You can trigger an Electrical Rules Check comparison by passing the `-e` flag. It generates ERCs for both specified versions and prints newly introduced and fixed errors straight to the terminal.

```bash
kigit -e
```

### 5. Control Output Verbosity

By default, the tool displays full details for all categories (Wires, Symbols, Titles, Subsheets). You can collapse individual categories into a short summary by using lowercase flags (e.g., `-w` to collapse wires while keeping others at full detail).

```bash
# Show collapsed details for wires, but keep everything else at full detail
kigit -w

# Show full details for symbols, but collapse titles
kigit -Yt
```

### 6. Raw TSV Output

If you need to process the data with external tools or scripts, pass the `-r` or `--raw` flag to get a Tab-Separated Values format.

```bash
kigit --raw
```

*Note: The raw output always contains the complete un-collapsed data set. Category verbosity flags have no effect when raw output is enabled.*

## Command Line Arguments

| Argument | Description | Default |
| --- | --- | --- |
| `-h`, `--help` | Shows the help message and exits. | |
| `c1` | *(Positional)* Identifier of the first commit (the "before" state). Will use `HEAD` if not specified. | `HEAD` |
| `c2` | *(Positional)* Identifier of the second commit (the "after" state). If omitted, the tool uses the uncommitted file in your working directory. | `Working Dir` |
| `--file` | Name of the schematic file to compare without the extension (e.g., `example.kicad_sch` -> `example`). If omitted, the tool automatically selects one or prompts you. | |
| `-e` | Uses the KiCad CLI (or Flatpak) to perform an ERC comparison to identify newly introduced and fixed errors. | `Disabled` |
| `-r`, `--raw` | Gives raw output formatted in Tab-Separated Values (TSV). Overrides detail/collapse flags. | `Disabled` |
| `-w` | Show collapsed details for **wires**. | |
| `-W` | Show full details for **wires**. | Active |
| `-y` | Show collapsed details for **symbols**. |  |
| `-Y` | Show full details for **symbols**. | Active |
| `-t` | Show collapsed details for **titles**. | |
| `-T` | Show full details for **titles**. | Active |
| `-s` | Show collapsed details for **subsheets**. | |
| `-S` | Show full details for **subsheets**. | Active |