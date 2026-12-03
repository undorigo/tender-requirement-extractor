"""Format validator: is a requirements file well-formed and grounded in its document?

What this stage does
    It reads one requirements file, data/gold/<notice_id>.jsonl or a model's
    output in the same format, and reports every line that is wrong.
    It does not score anything. Comparing extracted requirements with the gold
    set is the scoring function's job.

What it checks, for every line
    1. The line fits the schema (schema.Requirement).
    2. Its notice_id is the one in the file name.
    3. Its quote really occurs in the document's text (data/text/<notice_id>.txt).
    4. Its page is the page where the quote starts.
    5. If the marker was found in the sentence, the marker's words are in the quote.
    6. The same quote does not appear twice in the file.

How text is compared (D-008)
    The text file stays as pymupdf wrote it. Only for comparing, both the quote
    and the text are normalised: words broken at a line end are joined again,
    hyphens are ignored, and every run of spaces and line breaks becomes one space.

Quotes across a page break
    Between the end of one page and the start of the next, the text can hold
    things that are not part of the quote: a page header (FWU, Eisenach) or, in a
    table, the row's level letter (Fürstenfeldbruck). So a quote not found in one
    piece is also accepted if its first part ends near the end of a page and its
    second part starts near the beginning of the next page. "Near" is set by
    PAGE_END_SLACK and PAGE_START_SLACK, in characters of normalised text.
"""

import re  # regular expressions: patterns for finding and replacing text
from pathlib import Path

from pydantic import ValidationError  # the error Pydantic raises when a line does not fit

from .ingest import PAGE_MARKER
from .schema import Requirement

# The page marker as a pattern that matches any page number, e.g. "===== page 12 =====".
# (\d+) captures the number; re.escape makes the "=" signs literal text.
PAGE_MARKER_PATTERN = re.compile(re.escape(PAGE_MARKER).replace(r"\{\}", r"(\d+)"))

# How much may sit between the two parts of a quote split at a page break.
# After the first part, at the end of a page: something short, e.g. a level letter
# or a page number. Before the second part, at the start of the next page: a page
# header, which is about 100 characters; 200 leaves room.
PAGE_END_SLACK = 20
PAGE_START_SLACK = 200


def normalise(text: str) -> str:
    """Return the text in the form used for comparing, not for storing.

    "Res-\\nsourcennutzung" becomes "Ressourcennutzung" (a word split at a line end),
    "Alt-\\nSysteme" and "Alt-Systeme" both become "AltSysteme" (a real hyphen),
    and "getrennt\\n  sein." becomes "getrennt sein.".
    """
    # A hyphen, then optional spaces, a line break and optional spaces: a word broken
    # at the end of a line. Remove all of it, so the two halves join again.
    text = re.sub(r"-[ \t]*\n\s*", "", text)
    # Ignore every remaining hyphen, so "Alt-Systeme" in a quote matches
    # "AltSysteme" after the line-end join above.
    text = text.replace("-", "")
    # split() cuts at every run of spaces, tabs and line breaks; join puts one space back.
    return " ".join(text.split())


def load_pages(text_path: Path) -> tuple[str, list[tuple[int, int]]]:
    """Return the document's normalised text and where each page starts in it.

    The second value is a list of (page number, position), e.g. [(1, 0), (2, 1843), ...]:
    page 2 starts at character 1843 of the normalised text.
    """
    raw = text_path.read_text(encoding="utf-8")
    # re.split with a captured group returns: text before the first marker, then
    # page number, page text, page number, page text, ...
    pieces = PAGE_MARKER_PATTERN.split(raw)
    parts = []
    starts = []
    position = 0
    # pieces[1::2] are the page numbers, pieces[2::2] the page texts; zip pairs them up.
    for number, page_text in zip(pieces[1::2], pieces[2::2]):
        page_text = normalise(page_text)
        starts.append((int(number), position))
        parts.append(page_text)
        position += len(page_text) + 1  # +1 for the space that joins the pages below
    return " ".join(parts), starts


def page_at(position: int, starts: list[tuple[int, int]]) -> int:
    """Return the number of the page that contains this position of the normalised text."""
    page = starts[0][0]
    for number, start in starts:
        if start <= position:
            page = number  # this page starts at or before the position: remember it
        else:
            break  # pages further on start later, so we have found it
    return page


def find_across_page_break(quote: str, text: str, starts: list[tuple[int, int]]) -> int | None:
    """Return the page where the quote starts if it is split at a page break, else None.

    Tries every place where the quote could have been cut into two parts: the
    first part must end at most PAGE_END_SLACK characters before a page ends, the
    second must start at most PAGE_START_SLACK characters after the next page begins.
    """
    for (page_number, _), (_, next_start) in zip(starts, starts[1:]):  # neighbouring pages
        end = next_start - 1  # this page ends just before the joining space
        for cut in range(1, len(quote)):  # cut can fall inside a word, e.g. "IP-" / "Freigaben"
            first, second = quote[:cut].strip(), quote[cut:].strip()
            if not first or not second:
                continue
            # Search only where each part is allowed to be. find/rfind take (start, end) bounds
            # and return -1 if the part is not inside them.
            first_found = text.rfind(first, max(0, end - PAGE_END_SLACK - len(first)), end)
            second_found = text.find(second, next_start, next_start + PAGE_START_SLACK + len(second))
            if first_found != -1 and second_found != -1:
                return page_number
    return None


def validate_file(path: Path, text_dir: Path) -> list[str]:
    """Check every line of a requirements file. Return the problems; an empty list means valid."""
    notice_id = path.stem  # the file name without ".jsonl", e.g. "751894-2026"
    text_path = text_dir / f"{notice_id}.txt"
    if not text_path.exists():
        return [f"no text for {notice_id} in {text_dir}: run ingest first"]
    text, starts = load_pages(text_path)

    problems = []
    seen_quotes = {}  # normalised quote -> line number where it first appeared

    lines = path.read_text(encoding="utf-8").splitlines()
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue  # empty lines are allowed and skipped

        # 1. Does the line fit the schema? model_validate_json reads the JSON
        # and checks every field in one step.
        try:
            requirement = Requirement.model_validate_json(line)
        except ValidationError as error:
            # Pydantic lists each failing field; report them one by one.
            for detail in error.errors():
                field = ".".join(str(part) for part in detail["loc"]) or "line"
                problems.append(f"line {line_number}: {field}: {detail['msg']}")
            continue  # the other checks need a valid requirement

        # 2. Does it belong to this document?
        if requirement.notice_id != notice_id:
            problems.append(f"line {line_number}: notice_id {requirement.notice_id} does not match file {path.name}")

        # 3. Is the quote in the text?
        quote = normalise(requirement.quote)
        position = text.find(quote)  # -1 if not found
        if position == -1:
            # Not in one piece: perhaps split at a page break (see the top of this file).
            found_page = find_across_page_break(quote, text, starts)
            if found_page is None:
                problems.append(f"line {line_number}: quote not found in {text_path.name}: {requirement.quote[:60]!r}")
            elif requirement.page != found_page:
                problems.append(f"line {line_number}: page is {requirement.page}, but the quote starts on page {found_page}")
        else:
            # 4. Is the page right? Only checkable once the quote was found.
            found_page = page_at(position, starts)
            if requirement.page != found_page:
                problems.append(f"line {line_number}: page is {requirement.page}, but the quote starts on page {found_page}")
            # Found more than once: the page check used the first place, so warn.
            if text.find(quote, position + 1) != -1:
                problems.append(f"line {line_number}: quote occurs more than once in the text; page checked against the first")

        # 5. A marker from the sentence must be in the quote. "ist … zu" is checked word by word.
        if requirement.marker_source == "sentence":
            for word in requirement.marker.split("…"):
                word = normalise(word)
                # \b marks a word boundary, so "ist" does not count as found inside "Liste".
                if word and not re.search(rf"\b{re.escape(word)}\b", quote):
                    problems.append(f"line {line_number}: marker word {word!r} is not in the quote")

        # 6. The same quote twice in one file.
        if quote in seen_quotes:
            problems.append(f"line {line_number}: same quote as line {seen_quotes[quote]}")
        else:
            seen_quotes[quote] = line_number

    return problems
