### Requirements:

- Python
- pip/pipx (to install uv)
- pip install uv

### To test in the same folder:
uv sync 
uv run kigit2 <arguments>


#### For testing the programm globally (in all possible Repos):
uv sync             (when new libaries were imported)
uv tool install -e .   


When this warning happens on windows:
    warning: `C:\...` is not on your PATH. To use installed tools, run `$env:PATH = "C:\...;$env:PATH"` or `uv tool update-shell`. ""
-> uv tool update-shell

After following the above steps you can use the command on your whole system:

kigit2 <arguments>

#### Run the pytests:
uv run pytest