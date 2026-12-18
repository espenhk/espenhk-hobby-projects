"""Interactive race setup builds the numeric skater map from the chosen skaters."""

from types import SimpleNamespace

from models.person import Person
from models.race_preset import LapInfo, RacePreset
from ui.cli import RaceCLI


def test_setup_race_builds_skater_map(monkeypatch):
    cli = RaceCLI()
    monkeypatch.setattr(cli, "clear_screen", lambda: None)
    monkeypatch.setattr(cli, "print_header", lambda: None)
    monkeypatch.setattr(cli, "_select_competition", lambda name: None)
    monkeypatch.setattr(RacePreset, "list_available_presets", staticmethod(lambda: ["1500m"]))
    monkeypatch.setattr(
        RacePreset,
        "load_preset",
        staticmethod(
            lambda name: RacePreset(
                name="1500m",
                total_distance=1500,
                lap_distance=400,
                laps=[LapInfo(1, 300), LapInfo(2, 400)],
            )
        ),
    )
    monkeypatch.setattr(Person, "list_people", staticmethod(lambda: []))
    monkeypatch.setattr(
        Person, "create", staticmethod(lambda name: SimpleNamespace(name=name, save=lambda: None))
    )

    answers = iter(["1500m", "Alice", "Bob"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    race = cli.setup_race()

    assert [s.name for s in race.skaters] == ["Alice", "Bob"]
    assert cli.skater_map == {"1": "Alice", "2": "Bob"}


def _stub_setup_dependencies(monkeypatch, cli, people, loaded):
    monkeypatch.setattr(cli, "clear_screen", lambda: None)
    monkeypatch.setattr(cli, "print_header", lambda: None)
    monkeypatch.setattr(cli, "_select_competition", lambda name: None)
    monkeypatch.setattr(RacePreset, "list_available_presets", staticmethod(lambda: ["1500m"]))
    preset = RacePreset(
        name="1500m", total_distance=1500, lap_distance=400, laps=[LapInfo(1, 300)]
    )
    # Unknown names return None, as the real loader does for a missing preset file.
    monkeypatch.setattr(
        RacePreset, "load_preset", staticmethod(lambda name: preset if name == "1500m" else None)
    )
    monkeypatch.setattr(Person, "list_people", staticmethod(lambda: people))
    monkeypatch.setattr(
        Person,
        "load",
        staticmethod(lambda path: loaded.append(path) or SimpleNamespace(name=path)),
    )
    monkeypatch.setattr(
        Person, "create", staticmethod(lambda name: SimpleNamespace(name=name, save=lambda: None))
    )


def test_setup_race_reprompts_unknown_preset_and_picks_existing_people(monkeypatch):
    cli = RaceCLI()
    loaded = []
    people = [
        {"name": "Ann", "filepath": "ann.json"},
        {"name": "Ben", "filepath": "ben.json"},
    ]
    _stub_setup_dependencies(monkeypatch, cli, people, loaded)

    # bad preset, good preset, existing person #2, then 'n' with a new name
    answers = iter(["9999m", "1500m", "2", "n", "Cleo"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    race = cli.setup_race()

    assert loaded == ["ben.json"]
    assert cli.skater_map == {"1": "ben.json", "2": "Cleo"}
    assert [s.name for s in race.skaters] == ["ben.json", "Cleo"]


def test_setup_race_out_of_range_choice_falls_back_to_new_name(monkeypatch):
    cli = RaceCLI()
    _stub_setup_dependencies(monkeypatch, cli, [{"name": "Ann", "filepath": "ann.json"}], [])

    answers = iter(["1500m", "7", "Dora", "Ann Direct"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    cli.setup_race()

    # second skater's free-text choice is treated as a name
    assert cli.skater_map == {"1": "Dora", "2": "Ann Direct"}
