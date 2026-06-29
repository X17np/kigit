# KiCad Diff Tool

A command-line interface (CLI) tool to calculate and compare differences in KiCad schematic files. This tool uses Git to compare your local uncommitted files against a specific commit, or to compare two different commits. It parses the schematic S-expressions to track **added, removed, and moved wires** as well as **added, removed, and modified symbols**.

## Features
* **Git Integration**: Directly reads `.kicad_sch` files from your Git history using commit hashes. Automatically compares against your uncommitted working directory if a second commit is not provided.
* **Auto-detection**: Automatically finds the `.kicad_sch` file in your working directory if one isn't explicitly provided.
* **Wire Comparison**: Calculates the exact number of added wires, deleted wires, and wires that have had their positions changed.
* **Symbol Comparison**: Tracks changes to schematic symbols, detecting additions, removals, and modifications to a symbol's value, reference, or position.
* **ERC Checking**: Integrates with the KiCad CLI to perform an Electrical Rules Check (ERC) on your schematic and output a report.
* **Customizable Output**: Fine-tune exactly what information is displayed and its verbosity using customizable detail flags.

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

Once installed, you can use the CLI from your terminal. File names and commits are now evaluated automatically where possible.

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

### 4. Run an ERC Check
You can trigger an Electrical Rules Check on the local file by passing the `-e` flag. The report will be saved to `<filename>-erc.rpt`.
```bash
kigit2 -e
```

### 5. Customize the Output Details
You can dictate exactly what details print to the console using the `--details` flag. Uppercase letters mean full detail, lowercase means collapsed/summarized detail, and missing letters mean the detail is omitted entirely. 
```bash
kigit2 --details wydts
```

## Command Line Arguments

| Argument | Description | Required | Default |
| :--- | :--- | :---: | :--- |
| `-h`, `--help` | Shows the help message and exits. | No | |
| `c1` | *(Positional)* Identifier of the first commit (the "before" state). Will use `HEAD` if not specified. | No | `None` |
| `c2` | *(Positional)* Identifier of the second commit (the "after" state). If omitted, the tool uses the uncommitted file in your working directory. | No | `None` |
| `--file` | Name of the schematic file to compare **without the extension** (e.g., `example.kicad_sch` -> `example`). If omitted, the tool will automatically choose a file in the working directory. | No | `None` |
| `-e` | Uses the KiCad CLI to perform an Electrical Rules Check (ERC) on the local file. The report is saved to `<filename>-erc.rpt`. | No | `False` |
| `--details` | String to select what output details to show. Options: Wires (`w`/`W`), Symbols (`y`/`Y`), Symbol details (`d`/`D`), Titles (`t`/`T`), and Schemas (`s`/`S`). <br><br>**Formatting:** Uppercase = Full detail, Lowercase = Collapsed detail, Missing letter = No detail. Order does not matter. | No | `WyDtS` |