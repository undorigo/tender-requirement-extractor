# Tender requirement extractor

Reads German public-sector tender documents and turns their requirements into a
structured table: what is mandatory, what is optional, and where each one came from.

## The problem

A bid team starts by reading a Leistungsbeschreibung of 10 to 160 pages and writing
out every requirement by hand. Miss a mandatory one and the bid is disqualified.
The work is slow, repetitive, and easy to get wrong.

## Status

Work in progress, started 26 November 2026.
Corpus collected. Document analysis under way.

## The corpus

Seven requirement specifications from seven German public buyers, collected on
27 November 2026 across six procurement portals.

The documents are not in this repository. Portals withdraw them once the submission
deadline passes, so they cannot be re-downloaded either. `data/manifest.csv` records
what was used: buyer, deadline, source URL and file hash.

## How it will be measured

The extraction is not the deliverable. The measurement is.

- Requirements in held-back documents are labelled by hand first
- Precision and recall reported separately, because missing a mandatory requirement
  and inventing one have different costs
- A keyword baseline runs first, so the model has something to beat
- Two models and two prompt designs, with cost per run for each
- Schema validity and source grounding checked on every document, labelled or not

## Not in scope

- Spreadsheet requirement catalogues. Already structured data: parsing, not extraction
- Automated collection across portals. No common interface; documents were gathered by hand
- Merging published amendments into the original specification

## Stack

Python 3.12, uv, pymupdf, pytest. No agent framework — this is a fixed pipeline
with a routed classification step.