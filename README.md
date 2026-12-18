# espenhk-hobby-projects

Hobby projects done in my free time.

---

## Projects

### `skate` — Ice Skating Race Predictor

A terminal application for live tracking of ice skating race times. Feed in lap splits as they happen and get real-time finish time predictions using speed-based algorithms.

**Key features:**
- Live lap time input for two skaters simultaneously
- Real-time finish time predictions (simple, weighted, fatigue-adjusted)
- Leader tracking and time gap comparison
- Competition management with leaderboards
- Skater profile database with historical data (JSON)
- PDF parsing for competition start lists

**State:** Functional — all core features work.

Skater profiles are named after real professional speed skaters, but the bundled
sample race data (times, laps, positions) is a mix of real results and data made
up for testing — don't treat any of it as an accurate record of a real
competition.

```bash
python skate/race_predictor.py
```

---

### `discus-analysis` — Discus Angle of Attack

An interactive physics model of a discus throw: why elite throwers release the discus with a negative angle of attack. The React source is built into a single self-contained page.

**State:** Functional. Live at [espenhk.github.io/espenhk-hobby-projects/discus-analysis/](https://espenhk.github.io/espenhk-hobby-projects/discus-analysis/); see [`discus-analysis/README.md`](discus-analysis/README.md) for the model, sources and build.

```bash
cd discus-analysis && npm ci && npm run build   # writes docs/discus-analysis/index.html
```

---

### Football League Season Scheduler (moved)

Now in its own repo: [espenhk/season-scheduler](https://github.com/espenhk/season-scheduler).

---

#### Testing

```bash
python -m pytest skate/tests/ -v
```

## Environment Setup

All projects share a single virtual environment managed by [Poetry](https://python-poetry.org/). Python 3.11 or newer is required (CI runs 3.11).

### Install Poetry

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Then ensure `~/.local/bin` is on your PATH (add to `~/.bashrc` to make it permanent):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### Install dependencies

```bash
# Create .venv/ inside the project (recommended)
poetry config virtualenvs.in-project true

poetry install
```

### VS Code integration

After running `poetry install`, point VS Code at the local venv:

- Open the Command Palette (`Ctrl+Shift+P`) → **Python: Select Interpreter**
- Choose `./.venv/bin/python`

Or set it permanently in `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python"
}
```

### Running commands

```bash
poetry run python skate/race_predictor.py

# Or activate the venv in your shell first:
poetry shell
```

### Adding / removing dependencies

```bash
poetry add <package>
poetry remove <package>
```

Both `pyproject.toml` and `poetry.lock` should be committed — the lockfile ensures everyone gets the exact same dependency versions.
