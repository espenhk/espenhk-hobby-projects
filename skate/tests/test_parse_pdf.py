"""PDF result parsing: time strings, header dates, and a real table extraction."""

import json
import os
import sys

import pytest

_scripts_dir = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

import parse_pdf  # noqa: E402
from parse_pdf import build_results, parse_date_from_header, parse_time_to_seconds  # noqa: E402

FIXTURE_PDF = os.path.join(os.path.dirname(__file__), "fixtures", "results_1500m.pdf")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("1:06.28", 66.28),
        ("1:09.195", 69.195),
        ("0:23.2", 23.2),
        ("66.28", 66.28),
        ("23.2", 23.2),
        ("23,2", 23.2),
        ("2:00", 120.0),
        ("3:00.500", 180.5),
        ("DQ", None),
        ("dns", None),
        ("", None),
        (None, None),
        ("abc", None),
    ],
)
def test_parse_time_to_seconds(text, expected):
    got = parse_time_to_seconds(text)
    if expected is None:
        assert got is None
    else:
        assert got == pytest.approx(expected)


def test_parse_date_from_header():
    assert parse_date_from_header("Results THU 19 FEB 2026 Men") == "2026-02-19T00:00:00"
    assert parse_date_from_header("no date here") is None
    assert parse_date_from_header("") is None


def test_build_results_derives_laps_from_splits_and_positions_from_times():
    rows = [
        {
            "name": "Slow",
            "final_time_str": "2:00.0",
            "lap_values": [],
            "split_values": [25.0, 55.0, 86.0, 120.0],
        },
        {
            "name": "Fast",
            "final_time_str": "1:58.5",
            "lap_values": [],
            "split_values": [24.0, 54.0, 85.0, 118.5],
        },
        {"name": "Out", "final_time_str": "DQ", "lap_values": [], "split_values": []},
    ]
    results = {r["skater_name"]: r for r in build_results(rows, "Ev", None)["results"]}

    assert results["Fast"]["lap_times"] == pytest.approx([24.0, 30.0, 31.0, 33.5])
    assert results["Fast"]["position"] == 1
    assert results["Slow"]["position"] == 2
    assert results["Out"]["finish_time"] is None
    assert results["Out"]["position"] is None


@pytest.mark.skipif(not parse_pdf.HAS_PDFPLUMBER, reason="pdfplumber not installed")
def test_pdfplumber_extract_reads_table_from_pdf():
    extracted = parse_pdf.pdfplumber_extract(FIXTURE_PDF)

    assert parse_date_from_header(extracted["header_text"]) == "2026-02-19T00:00:00"
    by_name = {r["name"]: r for r in extracted["rows"]}
    assert set(by_name) == {"Alice Example", "Bob Sample", "Carl Test"}
    assert by_name["Alice Example"]["noc"] == "NOR"
    assert by_name["Alice Example"]["final_time_str"] == "1:58.50"
    assert by_name["Alice Example"]["lap_values"] == pytest.approx([25.1, 30.0, 31.0, 32.4])
    assert by_name["Carl Test"]["final_time_str"] == "DQ"


@pytest.mark.skipif(not parse_pdf.HAS_PDFPLUMBER, reason="pdfplumber not installed")
def test_main_writes_competition_json(tmp_path):
    out = tmp_path / "comp.json"
    parse_pdf.main(FIXTURE_PDF, str(out))

    data = json.loads(out.read_text(encoding="utf-8"))
    results = {r["skater_name"]: r for r in data["results"]}
    assert results["Alice Example"]["finish_time"] == pytest.approx(118.5)
    assert results["Alice Example"]["position"] == 1
    assert results["Alice Example"]["date"] == "2026-02-19T00:00:00"
    assert results["Bob Sample"]["position"] == 2
    assert results["Carl Test"]["finish_time"] is None


def test_main_missing_pdf_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        parse_pdf.main(str(tmp_path / "nope.pdf"), str(tmp_path / "out.json"))
