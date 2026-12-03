"""Table converter: a buyer's requirement table in, gold-format requirements out.

What this stage does
    It reads the requirement table of a PDF and writes one requirement per row,
    in the schema's format, to data/gold/<notice_id>.jsonl. ID, text and level
    are copied exactly as the buyer published them. No language model is involved
    (D-016). The result is a draft: the author reviews every row afterwards.

Written for Fürstenfeldbruck, Anlage 1 (D-015)
    A row is kept if its first cell is an ID (e.g. TEC-003) and one of its cells
    is a level letter from the legend on page 2: M, S or O.
    Rows without a level letter are skipped and listed, e.g. section 12
    (Prüfkriterium/Nachweis, TEC-103 to TEC-110) and section 13 (costs, COST-nn).
    Prose outside the tables is not read at all (open question in decisions.md).

Where the PDF makes this harder, and what the code does about it
    - A row can run across a page break. The part on the next page comes as a row
      with an empty ID cell, and is added to the row before it.
    - The header row "ID / Technische Anforderung / Priorität" repeats inside tables.
      It is skipped.
    - On page 6 one table has its columns shifted and the heading of section 7
      as its first row. So the level is looked for in every cell, not in a fixed
      column, and a first cell like "7. Systemüberwachung …" is read as a heading.
    - Cell text has line breaks. Lines are joined with a space, except after a
      hyphen: "Single Sign-" + "on" becomes "Single Sign-on".
"""

import json
import re
from pathlib import Path

import pymupdf

from .ingest import read_manifest
from .schema import Requirement

LEVELS = {"M": "mandatory", "S": "desired", "O": "optional"}  # the legend on page 2
ID_PATTERN = re.compile(r"^[A-Z]{2,5}-\d+$")  # e.g. TEC-003, COST-04
HEADING_PATTERN = re.compile(r"^(\d+)\.\s+(\S.*)$")  # e.g. "2. Cloud-Architektur und Hosting"


def join_cell(text: str | None) -> str:
    """Return a cell's text on one line: "Single Sign-\\non (SSO)" -> "Single Sign-on (SSO)"."""
    result = ""
    for line in (text or "").splitlines():
        line = line.strip()
        if not line:
            continue
        if not result or result.endswith("-"):
            result += line  # start, or after a hyphen: no space
        else:
            result += " " + line
    return result


def read_events(pdf_path: Path) -> list[tuple]:
    """Return the headings and table rows of the PDF in reading order.

    Each item is ("heading", number, title) or ("row", page, cells).
    Reading order matters: a row belongs to the last heading before it.
    """
    events = []
    with pymupdf.open(pdf_path) as doc:
        for page_number, page in enumerate(doc, start=1):
            tables = page.find_tables().tables
            items = []  # (vertical position, event) for this page, sorted below

            for table in tables:
                # table.rows has each row's position; extract() has the same rows' text.
                for row, cells in zip(table.rows, table.extract()):
                    items.append((row.bbox[1], ("row", page_number, cells)))

            # Section headings are text lines outside the tables, e.g. "2. Cloud-Architektur …".
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    text = "".join(span["text"] for span in line["spans"]).strip()
                    y = line["bbox"][1]
                    inside_table = any(t.bbox[1] <= y <= t.bbox[3] for t in tables)
                    match = HEADING_PATTERN.match(text)
                    # "....." marks the table of contents on page 1, not a heading.
                    if match and not inside_table and "....." not in text:
                        items.append((y, ("heading", match.group(1), match.group(2))))

            items.sort(key=lambda item: item[0])  # top of the page first
            events.extend(event for _, event in items)
    return events


def rows_to_requirements(events: list[tuple], notice_id: str) -> tuple[list[Requirement], list[str]]:
    """Turn headings and rows into requirements. Return them and the IDs of skipped rows."""
    requirements = []
    skipped = []
    section, title = "", ""
    current = None  # the row being built: it may continue on the next page
    current_kept = False  # whether that row has a level, i.e. becomes a requirement

    def finish():
        # Called when a row is complete: turn it into a Requirement if it has a level.
        if current and current_kept:
            requirements.append(Requirement(**current))

    for event in events:
        if event[0] == "heading":
            _, section, title = event
            continue

        _, page, raw_cells = event
        cells = [join_cell(c) for c in raw_cells]
        first = cells[0]

        heading = HEADING_PATTERN.match(first)
        if heading:  # a section heading inside a table (page 6)
            section, title = heading.group(1), heading.group(2)
        elif first == "ID":
            pass  # a repeated header row
        elif first == "":
            # The rest of the row before, continued after a page break.
            text = next((c for c in cells[1:] if c and c not in LEVELS), "")
            if current and text:
                separator = "" if current["quote"].endswith("-") else " "
                current["quote"] += separator + text
        elif ID_PATTERN.match(first):
            finish()  # the row before is complete
            level_letter = next((c for c in cells[1:] if c in LEVELS), None)
            text = next((c for c in cells[1:] if c and c not in LEVELS), "")
            current_kept = level_letter is not None
            if not current_kept:
                skipped.append(first)
            current = {
                "level": LEVELS.get(level_letter, "mandatory"),  # unused if the row is skipped
                "quote": text,
                "marker": level_letter or "",
                "marker_source": "table",
                "section": section,
                "page": page,  # the page where the row starts
                "notice_id": notice_id,
                "requirement_id": first,
                "section_title": title,
            }
    finish()  # the last row
    return requirements, skipped


def convert_table(notice_id: str, corpus_dir: Path, manifest_path: Path, out_dir: Path,
                  force: bool = False) -> tuple[Path, int, list[str]]:
    """Convert the document's table and write data/gold/<notice_id>.jsonl.

    Refuses to overwrite an existing file unless force=True, because that file
    may already hold the author's review.
    """
    rows = [r for r in read_manifest(manifest_path) if r["notice_id"] == notice_id]
    if not rows:
        raise ValueError(f"{notice_id} is not in {manifest_path}")
    pdf_path = corpus_dir / rows[0]["filename"]

    out_path = out_dir / f"{notice_id}.jsonl"
    if out_path.exists() and not force:
        raise FileExistsError(f"{out_path} exists and may hold reviewed labels; use --force to overwrite")

    requirements, skipped = rows_to_requirements(read_events(pdf_path), notice_id)

    out_dir.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for requirement in requirements:
            # ensure_ascii=False keeps "ü" readable instead of writing "ü".
            f.write(json.dumps(requirement.model_dump(), ensure_ascii=False) + "\n")
    return out_path, len(requirements), skipped
