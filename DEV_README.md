### Requirements:

- Python
- pip/pipx (fürs installieren von uv)
- pip install uv


### Zum Testen im Selben Ordner:
uv sync 
uv run kigit <Argumente>


#### Zum globalen Testen (in allen möglichen Repos):
uv sync             (WICHTIG IMMER NACH JEDER ÄNDERUNG)
uv tool install .   (WICHTIG IMMER NACH JEDER ÄNDERUNG)


Bei Warning auf Windows:
    warning: `C:\Users\David\.local\bin` is not on your PATH. To use installed tools, run `$env:PATH = "C:\Users\David\.local\bin;$env:PATH"` or `uv tool update-shell`. ""
-> uv tool update-shell

kigit <Argumente>   (geht überall)