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
