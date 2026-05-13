# KiCad Diff Tool

A command-line interface (CLI) tool to calculate and compare differences in KiCad files. This tool uses Git to compare your local files against a repository to determine structural changes, specifically counting **added/removed schematic wires** and **netlist changes** in PCB files.

## Features
* **Wire Comparison (`-w`)**: Parses S-expression KiCad schematic files to compare the local version against a remote Git branch, outputting the exact number of deleted and added wires.
* **Netlist Changes (`-d`)**: Automatically finds the `.kicad_pcb` file in your local Git repository, compares it against `HEAD`, and calculates how many netlist entries were changed or replaced.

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

### 1. Check PCB Netlist Changes (`-d`)
This command automatically finds the first `.kicad_pcb` file in your repository and compares it to `HEAD`.

```bash
difftool -d
```
**Example Output:**
```text
12 netlist entries were changed
-> 4 of them were replaced (- +)
```

### 2. Compare Schematic Wires (`-w`)
This command compares a local file against a specific branch on your remote repository. It requires the local file path and the path of the file as it is known to Git.

```bash
difftool -w --localfile ./my_schematic.kicad_sch --gitpath my_schematic.kicad_sch
```
**Example Output:**
```text
Deleted wires: 3
Added wires: 7
```

**Advanced Wire Comparison:**
You can specify a different remote or branch (defaults are `origin` and `main`):
```bash
difftool -w --localfile ./my_schematic.kicad_sch --gitpath my_schematic.kicad_sch --remote upstream --branch dev-branch
```

## Command Line Arguments

| Argument | Description | Required | Default |
| :--- | :--- | :---: | :--- |
| `-h`, `--help` | Shows the help message and exits. | No | |
| `-w` | Calculates the amount of removed and added wires. | No | |
| `-d` | Calculates the amount of netlist changes in `.kicad_pcb`. | No | |
| `--localfile` | Path to the local KiCad file to check. | Yes (for `-w`) | |
| `--gitpath` | Path of the file inside the Git repository. | Yes (for `-w`) | |
| `--remote` | Name of the remote repository to fetch from. | No | `origin` |
| `--branch` | Name of the branch to compare against. | No | `main` |
