from tender_requirement_extractor.convert_table import join_cell, rows_to_requirements

NOTICE = "000001-2026"


def test_join_cell_keeps_hyphens_and_joins_lines():
    assert join_cell("Unterstützung von Single Sign-\non (SSO)") == "Unterstützung von Single Sign-on (SSO)"
    assert join_cell("Daten aus\n  Alt-Systemen\n") == "Daten aus Alt-Systemen"
    assert join_cell(None) == ""


def test_rows_become_requirements_with_section_and_page():
    events = [
        ("heading", "2", "Hosting"),
        ("row", 2, ["ID", "Technische Anforderung", "Priorität"]),  # header row: skipped
        ("row", 2, ["TEC-001", "Das Betriebsmodell ist\nzu beschreiben.", "M"]),
        ("row", 2, ["TEC-002", "Eine Übersicht der IP-", "S"]),
        ("row", 3, ["", "Freigaben ist bereitzustellen.", ""]),  # rest of TEC-002 after a page break
        ("row", 3, ["3. Zugriff", "", ""]),  # a heading inside a table
        ("row", 3, ["TEC-003", "Der Zugriff muss getrennt sein.", "", "O"]),  # shifted columns
    ]
    requirements, skipped = rows_to_requirements(events, NOTICE)

    assert skipped == []
    assert [r.requirement_id for r in requirements] == ["TEC-001", "TEC-002", "TEC-003"]
    first, second, third = requirements
    assert (first.level, first.marker, first.marker_source) == ("mandatory", "M", "table")
    assert first.quote == "Das Betriebsmodell ist zu beschreiben."
    assert (first.section, first.section_title, first.page) == ("2", "Hosting", 2)
    assert second.quote == "Eine Übersicht der IP-Freigaben ist bereitzustellen."
    assert (second.level, second.page) == ("desired", 2)  # page where the row starts
    assert (third.level, third.section, third.section_title) == ("optional", "3", "Zugriff")


def test_rows_without_a_level_letter_are_skipped_and_listed():
    events = [
        ("heading", "12", "Technische Abnahme"),
        ("row", 10, ["TEC-103", "Prüfung des Zugriffs", "Testprotokoll"]),
        ("row", 10, ["COST-05", "Datenexport und technische", "Nach Aufwand"]),
        ("row", 11, ["", "Unterstützung beim Anbieterwechsel", ""]),  # rest of a skipped row
    ]
    requirements, skipped = rows_to_requirements(events, NOTICE)
    assert requirements == []
    assert skipped == ["TEC-103", "COST-05"]
