# KiCad Diff Tool

A command-line interface (CLI) tool to calculate and compare differences in KiCad schematic files. This tool uses Git to compare your local uncommitted files against a specific commit, or to compare two different commits. It parses the schematic S-expressions to track **added, removed, and moved wires** as well as **added, removed, and modified symbols**.

## Features
* **Git Integration**: Directly reads `.kicad_sch` files from your Git history using commit hashes. Automatically compares against your uncommitted working directory if a second commit is not provided.
* **Wire Comparison**: Calculates the exact number of added wires, deleted wires, and wires that have had their positions changed.
* **Symbol Comparison**: Tracks changes to schematic symbols, detecting additions, removals, and modifications to a symbol's value, reference, or position.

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

## Usage

Once installed, you can use the CLI from your terminal. 

### 1. Compare Current Working Directory Against a Commit
To compare the current uncommitted state of your schematic against a previous commit, provide the commit hash via `--c1` and the file name (without the `.kicad_sch` extension) via `--file`.

```bash
kigit --c1 1a2b3c4 --file my_schematic
```

### 2. Compare Two Specific Commits
To compare how a schematic changed between two historical commits, provide both `--c1` and `--c2`.

```bash
kigit --c1 1a2b3c4 --c2 5d6e7f8 --file my_schematic
```

**Example Output:**
```text
Wire Changes:
	7 Wire added
	3 Wire removed
	2 Wire positions changed
Symbol Changes:
	1 Symbol added
	2 Symbol value changed
	1 Symbol reference changed
```

## Command Line Arguments

| Argument | Description | Required | Default |
| :--- | :--- | :---: | :--- |
| `-h`, `--help` | Shows the help message and exits. | No | |
| `--c1` | Hash value of the first commit (the "before" state). | Yes | |
| `--c2` | Hash value of the second commit (the "after" state). If omitted, the tool uses the uncommitted file in your current working directory. | No | `None` |
| `--file` | Name of the schematic file to compare **without the extension** (e.g., `example.kicad_sch` -> `example`). | Yes | |