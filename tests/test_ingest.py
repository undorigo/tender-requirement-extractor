import csv
import json

import pymupdf
import pytest

from tender_requirement_extractor import ingest as ingest_module
from tender_requirement_extractor.ingest import PAGE_MARKER, ingest, sha256_of


def make_pdf(path, page_texts):
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()


@pytest.fixture
def corpus(tmp_path):
    """A one-document corpus: a two-page PDF and a manifest row with its hash."""
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    pdf_path = corpus_dir / "000001-2026__01_test.pdf"
    make_pdf(pdf_path, ["Das System muss Daten exportieren.", "Der Auftragnehmer kann Schulungen anbieten."])

    manifest_path = tmp_path / "manifest.csv"
    with manifest_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["notice_id", "filename", "sha256"])
        writer.writeheader()
        writer.writerow({"notice_id": "000001-2026", "filename": pdf_path.name, "sha256": sha256_of(pdf_path)})

    return corpus_dir, manifest_path, tmp_path / "text"


def test_writes_text_with_page_markers_and_meta(corpus):
    corpus_dir, manifest_path, out_dir = corpus

    assert ingest(corpus_dir, manifest_path, out_dir) == {"000001-2026": "extracted"}

    text = (out_dir / "000001-2026.txt").read_text(encoding="utf-8")
    assert PAGE_MARKER.format(1) in text
    assert PAGE_MARKER.format(2) in text
    assert text.index("muss") < text.index(PAGE_MARKER.format(2)) < text.index("kann")

    meta = json.loads((out_dir / "000001-2026.json").read_text(encoding="utf-8"))
    assert meta["pages"] == 2
    assert meta["extractor"] == ingest_module.EXTRACTOR


def test_second_run_skips_unless_forced(corpus):
    corpus_dir, manifest_path, out_dir = corpus
    ingest(corpus_dir, manifest_path, out_dir)

    assert ingest(corpus_dir, manifest_path, out_dir) == {"000001-2026": "skipped"}
    assert ingest(corpus_dir, manifest_path, out_dir, force=True) == {"000001-2026": "extracted"}


def test_new_extractor_version_triggers_re_extraction(corpus, monkeypatch):
    corpus_dir, manifest_path, out_dir = corpus
    ingest(corpus_dir, manifest_path, out_dir)

    monkeypatch.setattr(ingest_module, "EXTRACTOR", "pymupdf 99.0")
    assert ingest(corpus_dir, manifest_path, out_dir) == {"000001-2026": "extracted"}


def test_file_that_differs_from_manifest_is_refused(corpus):
    corpus_dir, manifest_path, out_dir = corpus
    make_pdf(corpus_dir / "000001-2026__01_test.pdf", ["Geänderte Fassung nach Bieterinformation."])

    with pytest.raises(ValueError, match="does not match the hash"):
        ingest(corpus_dir, manifest_path, out_dir)
