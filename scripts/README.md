# Python scripts

## Current building workflow

Each current building has its own source and builder in `modular/buildings/`. Those files are the maintained, reproducible building models. Follow the repository root `AGENT.md` and `modular/AGENTS.md` when adding or changing a building.

## Active script layout

- `scripts/*.py` — Root-level master rebuild, alignment verification, and `README.md` 10/10 scoreboard update utilities (`update_readme_10_of_10.py`, `rebuild_master_clean_53.py`, `update_and_verify_master.py`, etc.).
- `scripts/site_tools/` — Active terrain, OSM road/arboretum, building footprint mask, and site seam audit builders.
- `scripts/second_pass/` — Second-pass queue and grading helpers.

Run scripts from the repository root unless a script says otherwise.
