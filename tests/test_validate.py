import json

import pytest

from tender_requirement_extractor.validate import normalise, validate_file

# A made-up two-page document in the shape ingest writes: page markers, a word
# split at a line end ("Res-/sourcen"), a real hyphen broken at a line end
# ("Alt-/Systeme") and a sentence that runs across the page break.
TEXT = """===== page 1 =====
4.3 Betrieb
Der AN muss die Res-
sourcennutzung überwachen.
Daten aus Alt-
Systemen sind zu übernehmen.
Der AN soll
===== page 2 =====
Schulungen anbieten.
Der AN hat monatlich einen Bericht vorzulegen.
"""

NOTICE = "000001-2026"


def requirement(**changes):
    """A valid requirement for TEXT; keyword arguments change single fields."""
    fields = {
        "level": "mandatory",
        "quote": "Der AN muss die Ressourcennutzung überwachen.",
        "marker": "muss",
        "marker_source": "sentence",
        "section": "4.3",
        "page": 1,
        "notice_id": NOTICE,
        "section_title": "Betrieb",
    }
    fields.update(changes)
    return fields


@pytest.fixture
def setup(tmp_path):
    """Return a function that writes requirements to a gold file and validates it."""
    text_dir = tmp_path / "text"
    text_dir.mkdir()
    (text_dir / f"{NOTICE}.txt").write_text(TEXT, encoding="utf-8")

    def run(*lines):
        path = tmp_path / f"{NOTICE}.jsonl"
        path.write_text("\n".join(line if isinstance(line, str) else json.dumps(line) for line in lines), encoding="utf-8")
        return validate_file(path, text_dir)

    return run


def test_normalise_joins_split_words_and_ignores_hyphens():
    assert normalise("Res-\nsourcennutzung") == "Ressourcennutzung"
    assert normalise("Alt-\nSystemen") == normalise("Alt-Systemen") == "AltSystemen"
    assert normalise("getrennt\n   sein.") == "getrennt sein."


def test_valid_lines_have_no_problems(setup):
    assert setup(
        requirement(),
        requirement(quote="Daten aus Alt-Systemen sind zu übernehmen.", marker="sind … zu"),
        requirement(quote="Der AN hat monatlich einen Bericht vorzulegen.", marker="hat … vorzulegen", page=2),
    ) == []


def test_line_that_does_not_fit_the_schema(setup):
    problems = setup(requirement(level="mandtory"), "not json")
    assert any("line 1: level" in p for p in problems)
    assert any(p.startswith("line 2:") for p in problems)


def test_wrong_notice_id(setup):
    assert setup(requirement(notice_id="999999-2026")) == [
        "line 1: notice_id 999999-2026 does not match file 000001-2026.jsonl"
    ]


def test_quote_not_in_text(setup):
    problems = setup(requirement(quote="Der AN muss Kaffee kochen."))
    assert len(problems) == 1 and "quote not found" in problems[0]


def test_wrong_page(setup):
    assert setup(requirement(page=2)) == ["line 1: page is 2, but the quote starts on page 1"]


def test_quote_across_a_page_break_starts_on_the_first_page(setup):
    assert setup(requirement(quote="Der AN soll Schulungen anbieten.", level="desired", marker="soll")) == []


def test_marker_must_be_in_the_quote_when_it_comes_from_the_sentence(setup):
    assert setup(requirement(marker="soll")) == ["line 1: marker word 'soll' is not in the quote"]
    # A marker from a heading is not in the quote, and that is fine.
    assert setup(requirement(marker="Zwingende Punkte", marker_source="heading")) == []


def test_same_quote_twice(setup):
    assert setup(requirement(), requirement()) == ["line 2: same quote as line 1"]


def test_quote_split_by_a_page_header_and_a_level_letter(tmp_path):
    """Fürstenfeldbruck: the level letter ends page 1; FWU-style: a header starts page 2."""
    text_dir = tmp_path / "text"
    text_dir.mkdir()
    (text_dir / f"{NOTICE}.txt").write_text(
        "===== page 1 =====\nTEC-011\nEine Übersicht der IP-\nM\n"
        "===== page 2 =====\nVergabeverfahren 27/2026 Stand: 19.11.2026 Seite 2\n"
        "Freigaben ist bereitzustellen.\n",
        encoding="utf-8",
    )
    path = tmp_path / f"{NOTICE}.jsonl"
    good = requirement(quote="Eine Übersicht der IP-Freigaben ist bereitzustellen.", marker="M",
                       marker_source="table", page=1)
    path.write_text(json.dumps(good), encoding="utf-8")
    assert validate_file(path, text_dir) == []

    path.write_text(json.dumps({**good, "page": 2}), encoding="utf-8")
    assert validate_file(path, text_dir) == ["line 1: page is 2, but the quote starts on page 1"]
