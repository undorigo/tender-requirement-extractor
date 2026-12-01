"""Ingest stage: corpus PDF in, plain text out.

What this stage does
    It turns each PDF in the corpus into a plain text file that later stages
    (baseline, prompt, grounding check) can read. It does not look for
    requirements and it does not know about the gold set.

What it writes, for every row in the manifest
    <notice_id>.txt   the text, with a marker line before each page
    <notice_id>.json  a record of what the text was made from:
                      file, hash, page count, extractor version

When it does the work again
    Only when the PDF's bytes changed or the extractor version changed.
    Otherwise it skips the document. These are the two reasons to redo
    work from section 5 of the handover.
"""

import csv  # reads the manifest, which is a CSV file
import hashlib  # computes the SHA-256 fingerprint of a file
import json  # writes and reads the small .json record next to each .txt
from pathlib import Path  # file paths as objects: path / "name" joins them

import pymupdf  # the library that opens PDFs and pulls out their text

# Which tool made the text, e.g. "pymupdf 2.2". Stored in every .json record.
# If pymupdf is upgraded, this string changes, and every document is
# extracted again, because a new version may produce different text.
EXTRACTOR = f"pymupdf {pymupdf.__version__}"

# The line written before each page's text. {} is filled with the page number,
# so the output reads "===== page 1 =====", "===== page 2 =====", ...
# This keeps page numbers in the text, so a requirement can be traced to its page.
PAGE_MARKER = "===== page {} ====="


def sha256_of(path: Path) -> str:
    """Return the file's fingerprint: 64 hex characters computed from its bytes.

    Change one byte in the file and the fingerprint changes completely.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(manifest_path: Path) -> list[dict]:
    """Return the manifest as a list of rows, one dict per document.

    DictReader uses the header line as keys, so a row looks like
    {"notice_id": "751894-2026", "filename": "...pdf", "sha256": "...", ...}.
    newline="" is what the csv module asks for, so line endings inside
    quoted fields are read correctly.
    """
    # "with" closes the file again as soon as the block ends, even on an error.
    with manifest_path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pdf_to_text(pdf_path: Path) -> tuple[str, int]:
    """Return the PDF's text, with a page marker before each page, and its page count."""
    parts = []  # collects marker, page text, marker, page text, ...
    with pymupdf.open(pdf_path) as doc:
        # enumerate counts along while looping; start=1 so pages are numbered
        # the way a person counts them, not from 0.
        for number, page in enumerate(doc, start=1):
            parts.append(PAGE_MARKER.format(number))
            parts.append(page.get_text())  # the page's text layer, as plain text
        page_count = len(doc)
    # Glue all parts together with a line break between them.
    return "\n".join(parts), page_count


def is_up_to_date(meta_path: Path, sha256: str) -> bool:
    """True if an earlier run made this text from the same PDF with the same extractor."""
    if not meta_path.exists():
        return False  # never extracted before
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    # Both must match: same PDF bytes AND same extractor version.
    return meta["sha256"] == sha256 and meta["extractor"] == EXTRACTOR


def ingest(corpus_dir: Path, manifest_path: Path, out_dir: Path, force: bool = False) -> dict[str, str]:
    """Extract the text of every document in the manifest.

    Returns what happened to each document, for printing:
    {"751894-2026": "extracted", "754630-2026": "skipped", ...}
    force=True extracts everything again, even if it is up to date.
    """
    # Create the output folder if it is missing; do nothing if it exists.
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}

    # The manifest decides which documents exist, not the contents of the folder.
    # A PDF in data/corpus/ that is not in the manifest is ignored.
    for row in read_manifest(manifest_path):
        notice_id = row["notice_id"]
        pdf_path = corpus_dir / row["filename"]

        # Check the file is the one the manifest recorded. If not, stop the
        # whole run: the gold labels belong to the recorded version, so a
        # changed file (e.g. an amended Lastenheft) needs a conscious decision,
        # starting with updating the manifest.
        sha256 = sha256_of(pdf_path)
        if sha256 != row["sha256"]:
            raise ValueError(f"{notice_id}: {pdf_path.name} does not match the hash in the manifest")

        # Output files are named by notice ID, e.g. data/text/751894-2026.txt
        txt_path = out_dir / f"{notice_id}.txt"
        meta_path = out_dir / f"{notice_id}.json"

        # Skip if the text already exists and was made from this exact PDF
        # with this exact extractor. "continue" jumps to the next document.
        if not force and txt_path.exists() and is_up_to_date(meta_path, sha256):
            results[notice_id] = "skipped"
            continue

        # Do the work: extract the text and write it out.
        text, page_count = pdf_to_text(pdf_path)
        txt_path.write_text(text, encoding="utf-8")

        # Write the record that the next run uses to decide whether to skip.
        meta = {
            "notice_id": notice_id,
            "source_file": row["filename"],
            "sha256": sha256,
            "pages": page_count,
            "extractor": EXTRACTOR,
        }
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")  # indent=2: readable layout
        results[notice_id] = "extracted"

    return results
