# Decisions

What was decided in this project, why, and what follows from it.
This is the source for the README's scope and limitations sections, and the answer to
"why did you do it this way?"

## How to use this file

- One entry per decision. New entries go at the bottom, with the next number.
- Never delete or rewrite an old entry. If a decision changes, add a new entry and set
  the old one's status to `Superseded by D-0xx`.
- Open questions go in the last section until they are decided. Then they move up and
  get a number.

Template:

```
### D-0xx Short title
- **Date:** YYYY-MM-DD
- **Status:** Decided | Superseded by D-0xx
- **Decision:** one or two sentences
- **Why:** one or two sentences
- **Consequence:** what changes in the code, the gold set or the README
```

---

## Guiding principle

### D-001 Pilot scope: rule out and document, don't extend
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** This is a pilot to learn from, not a tool that handles every case. When a complication turns up (another document type, several documents per tender, extra annexes), the default is to exclude it consciously and record it here.
- **Why:** A small finished thing with an honest list of limits is worth more than a large unfinished one. Hiding a limit costs more trust than stating it.
- **Consequence:** Every exclusion below appears in the README's "Not in scope" section.

## Corpus

### D-002 Widen by document type, not by topic
- **Date:** 2026-11-26
- **Status:** Decided
- **Decision:** The corpus is German public-sector software tenders with an open deadline, not energy software tenders only.
- **Why:** A TED search found no open German energy-IT software tenders. Documents disappear once the deadline passes, so only open tenders have documents. Widening by document type keeps one schema across the corpus.
- **Consequence:** The energy framing is lost from the artefact. The README states the sector mix and the reason.

### D-003 Acquisition by hand
- **Date:** 2026-11-27
- **Status:** Decided
- **Decision:** All documents were downloaded by hand. No portal scraper.
- **Why:** Eight portals across the candidates, with no common interface. A scraper would have cost days for seven documents and proves nothing the eval does not.
- **Consequence:** The TED API client is the scraping exercise, and it is out of the current scope.

### D-004 Spreadsheet requirement catalogues excluded
- **Date:** 2026-11-27
- **Status:** Decided
- **Decision:** Requirements that exist only in a spreadsheet are out of scope. The Würzburg tender was dropped for this reason.
- **Why:** A spreadsheet with a requirement column is already structured data. Reading it is parsing, not extraction, and one eval number should not cover two tasks.
- **Consequence:** Stated in the README.

### D-005 FWU Anlage 3 (Profilbögen) not used
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** The FWU evaluation spreadsheet is not used as a source of requirements or levels.
- **Why:** It only covers the team requirements, which are already in the PDF. Using it would mean a second document per tender (D-001, D-004).
- **Consequence:** None in the code. Stated in the README.

### D-006 Amendments not merged
- **Date:** 2026-11-27
- **Status:** Decided
- **Decision:** Labels follow the originally published requirements document. Later amendments (Bieterinformationen) are recorded in the manifest but not merged.
- **Why:** Merging an amendment into a requirement catalogue is a judgement task of its own.
- **Consequence:** Manifest column `amendments`. Stated in the README, with what a production version would need.

### D-007 Corpus files not in the repository
- **Date:** 2026-11-30
- **Status:** Decided
- **Decision:** The PDFs are not tracked in git. The manifest records buyer, source URL and SHA-256 hash for each.
- **Why:** The repository is public. The documents belong to the buyers and cannot be re-downloaded once the deadline passes.
- **Consequence:** The corpus must be backed up outside the repository.

## Text extraction

### D-008 Extracted text stays faithful to the PDF
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** The ingest stage writes the text as pymupdf extracts it. Words split at line ends are rejoined and page headers removed only when text is compared, in the grounding check and in matching.
- **Why:** One faithful copy that every stage reads. Cleaning it in place would hide what the extractor actually produced.
- **Consequence:** The scoring function and the grounding check need a normalisation step.

## Gold set

### D-009 Gold labels are written by a human only
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** Every gold label is decided by the author. Claude may only put these labels into the file format and check the format. Drafting labels with an LLM and correcting them was considered and rejected.
- **Why:** The gold set is the measuring stick for an LLM. If an LLM writes it, the number measures agreement between models, not correctness. Correctors also tend to accept a draft as it stands.
- **Consequence:** Stated in the README as a considered and rejected option.

### D-010 No external review of the labels
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** No bid writer reviews the gold set.
- **Why:** Nobody is available within the timeline.
- **Consequence:** The self-agreement re-label of ten requirements carries this weight. The README states: single annotator, rules written down, self-agreement measured, no external review.

### D-011 Obligations of the buyer (AG) are not requirements
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** Only obligations of the contractor (AN) go into the gold set. This is decided per sentence by who owes the obligation, not per section.
- **Why:** The gold set should contain what a bidder must commit to. FWU 4.1.1 (Beistellungen des Auftraggebers) is AG obligations, but its last sentence is an AN obligation.
- **Consequence:** A model that extracts AG obligations loses precision. Production note for the README: bid teams do care about AG obligations, as dependencies their price relies on, so they would go into a separate list.

### D-012 Lead-ins and bullets can each be a requirement
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** A lead-in sentence that states its own obligation is a requirement, and so is each bullet under it (e.g. FWU 4.1.2).
- **Why:** In FWU the lead-in often carries an obligation, and the bullets add further ones.
- **Consequence:** Still open: a lead-in that only carries the obligation for its bullets (see Open questions).

### D-013 Three levels, soll kept separate
- **Date:** 2026-11-27
- **Status:** Decided
- **Decision:** Levels are mandatory, desired (soll) and optional. The original marker is stored as well.
- **Why:** Soll is its own category in German drafting. Whether it counts as mandatory is decided at scoring time and reported both ways.
- **Consequence:** Two fields in the schema: normalised level and verbatim marker.

## Evaluation

### D-014 Matching: verbatim quotes, paired by word overlap
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** The model returns each requirement as a verbatim quote. An extracted quote and a gold quote match if their word overlap (shared words ÷ all distinct words) is at least 0.5, after normalisation. Each gold item is matched at most once, highest overlap first.
- **Why:** The quotes are needed for the grounding check anyway, and this approach follows CUAD, the main legal clause-extraction benchmark. Classifying pre-split sentences was considered and rejected, because splitting German PDF text is error-prone and one sentence can hold several requirements.
- **Consequence:** Strict (exact) and relaxed (overlap) numbers are both reported, the relaxed ones also at thresholds 0.3 and 0.7. Level accuracy is scored on matched pairs only. The schema needs a verbatim quote, section and page per requirement.

## Fürstenfeldbruck

### D-015 Fürstenfeldbruck: Anlage 1 is the requirements document
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** For Fürstenfeldbruck the corpus document is Anlage 1, "Technisches Leistungsverzeichnis" (11 pages), replacing the Leistungsbeschreibung (17 pages).
- **Why:** The Leistungsbeschreibung describes the services in prose and hardly marks levels. Anlage 1 holds the requirement catalogue: about 102 rows with buyer IDs (TEC-nnn), a level per row (M/S/O) and a legend on page 2. The original file was chosen by its name, and filenames are not reliable.
- **Consequence:** Still one document per tender (D-001). It is a PDF, so D-004 does not apply. Requirements stated only in the Leistungsbeschreibung's prose are not covered; the README says so. Manifest updated (file, hash, pages, marker convention).

### D-016 Fürstenfeldbruck gold set: the buyer's table, reviewed row by row
- **Date:** 2026-12-01
- **Status:** Decided
- **Decision:** A converter written by Claude reads the buyer's table into the gold format: ID, text and level exactly as published, with no language model involved. The author reviews every row, decides which rows are out under the labelling rules, and logs every row where the wording contradicts the level column.
- **Why:** In this document the buyer has already made the decisions that make up a label. Copying about 102 rows by hand would add typos, not judgement. D-009 keeps model judgement out of the gold set, and there is none here.
- **Consequence:** Two kinds of gold document: FWU, where the author decides the levels (prose), and Fürstenfeldbruck, where the buyer decides them (table). The README states both. The converter is written after the schema exists.

## Product scope

### D-017 Tender overview out of scope
- **Date:** 2026-12-02
- **Status:** Decided
- **Decision:** The pilot extracts and classifies individual requirements only. It does not produce an overview of the tender: what is bought, for whom, how big, how long, by when, how it is scored.
- **Why:** The requirement list is what bidders must answer position by position, and missing one disqualifies them, so it is the part to measure. An overview is a summary with no gold list, so precision and recall do not apply. Much of it already exists as structured data in the TED notice (title, description, CPV code, deadline).
- **Consequence:** The schema may store the section title next to the section number, so each requirement keeps its context. The README describes a tender overview, built from the TED notice and the document's statement of the contract's subject, as part of the production path.

## Eisenach

### D-018 Eisenach: field hardware and installation out of scope
- **Date:** 2026-12-02
- **Status:** Decided
- **Decision:** For Eisenach, only the software chapters are labelled: 1 (Einleitung), 2 (PLS-Zentrale), 3 (Schnittstellen), 8 (Bürgerinformations- und Mobilitätsdashboard) and 9 (Wartung). Chapters 4 to 7 (LED signs, cameras, parking sites, roadside units: equipment on the street and its installation, including construction work) are out. Chapters 10 (scoring) and 11 (price list) are not requirement lists.
- **Why:** The corpus is software tenders (D-002). Requirements for masts, foundations and display brightness need different expertise to label and say nothing about software requirement extraction.
- **Consequence:** The gold set covers only the chapters in scope. When the model runs on the whole document, items extracted from chapters 4 to 7 are filtered out by section before scoring, not counted as false positives. Stated in the README.

### D-019 A stated goal is not a requirement
- **Date:** 2026-12-02
- **Status:** Decided
- **Decision:** Sentences that state a goal ("Ziel ist …") are not requirements.
- **Why:** In Eisenach they follow a requirement and give its reason. They say why, not what the contractor must deliver.
- **Consequence:** A model that extracts them loses precision. Applies to all documents, not only Eisenach.

## Labelling rules

### D-020 Levels in prose are labelled by the word, not by legal interpretation
- **Date:** 2026-12-02
- **Status:** Decided
- **Decision:** In prose, *soll/sollen* is labelled desired and *kann* optional, even where the context reads as mandatory. Such sentences are logged as contradictions, as for the Fürstenfeldbruck table (D-016).
- **Why:** The usual convention in German tenders is *muss* = exclusion criterion, *soll* = scored, *kann* = optional, and Fürstenfeldbruck's legend states it. But documents do not use *soll* consistently (Eisenach: 0 *muss* and 13 *soll* in chapter 5, 86 *muss* and 9 *soll* in chapter 2). Deciding what the buyer meant would be a legal judgement the pilot cannot make reliably. The word in the text can be checked.
- **Consequence:** Builds on D-013: level and verbatim marker are both stored. Scores are reported twice, with *soll* counted as mandatory and as its own level. The contradiction log is reported in the README.

### D-021 One requirement in prose: a sentence or a bullet
- **Date:** 2026-12-02
- **Status:** Decided
- **Decision:** In prose, one sentence with an obligation marker is one requirement, even if it lists several actions. Each bullet under a lead-in with a marker is one requirement and takes the lead-in's level. Markers: *muss/müssen*, *soll/sollen*, *ist/sind/hat … zu* + infinitive, *verpflichtet*, *darf nicht*. *können* giving the contractor permission is not a requirement. In a table, one row is one requirement.
- **Why:** A sentence or a bullet can be found verbatim in the text, which the matching needs (D-014). Splitting a sentence into separate obligations is a judgement that would vary between labelling sessions.
- **Consequence:** A model that splits a sentence or a table row into parts gets one match and false positives for the rest, so the prompt must state the unit. Whether a lead-in that only introduces its bullets is itself a requirement stays open (see Open questions).

## Schema

### D-022 Every requirement names its document
- **Date:** 2026-12-03
- **Status:** Decided
- **Decision:** Each requirement carries the notice ID of the document it comes from (e.g. `751894-2026`), as a field. Gold files are still kept one per document.
- **Why:** Matching must only pair requirements from the same document. When documents are pooled for an overall score, a requirement that does not say where it came from could be paired with one from another document.
- **Consequence:** One field in the schema. The scoring function matches per notice ID.

### D-023 The marker is the word that sets the level, wherever it stands
- **Date:** 2026-12-03
- **Status:** Decided
- **Decision:** The marker field holds the word that sets the level, wherever it was found: in the sentence ("muss"), in the lead-in ("müssen"), in a heading ("Zwingende Punkte") or in a table column ("M"). A second field records where it was found, from a fixed list (sentence, lead-in, heading, table).
- **Why:** Every level stays traceable to the word that set it. Results can be reported by where the marker came from, which tests the prediction that keyword search misses levels inherited from a heading or a lead-in.
- **Consequence:** Two fields in the schema: marker (text) and marker source (fixed values). Resolves the open question on Kirchweihtal's headings.

### D-024 Gold files are not in the repository
- **Date:** 2026-12-03
- **Status:** Decided
- **Decision:** The gold set is stored as one file per document, `data/gold/<notice_id>.jsonl`, one requirement per line in the schema's format. The folder is not tracked in git.
- **Why:** The gold files quote the buyers' sentences word for word; for Fürstenfeldbruck that is nearly the whole table. The same reason keeps the PDFs out (D-007).
- **Consequence:** The tests show the format with a few made-up lines. The gold files must be backed up outside the repository, with the corpus.

---

## Open questions

- **Lead-ins that only carry the obligation** ("… muss geeignet sein. Dies bedeutet:", FWU 4.4): is the lead-in itself a requirement, or only the bullets?
- **Exceptions and conditions** (FWU 4.4, first paragraph): one requirement per distinct action, with its exception attached? Is a conditional requirement ("Bei einem Wechsel …") a requirement?
- **Bidder and team qualifications** (FWU 4.4 bullets): in the gold set or not? Argument for including them: FWU section 5 makes the Anforderungsbeschreibung the basis of the contract.
- **Fürstenfeldbruck rows that may not be requirements:** section 12 (Technische Abnahme, TEC-103 to TEC-110: acceptance tests with a Nachweis column and no level), section 13 (Technische Kostenpositionen) and section 14 (Antwortschema für den Anbieter)?
- **Fürstenfeldbruck sentences outside the table:** some prose sentences outside the rows carry *muss*, *soll* or *zu* + infinitive. The converter reads only the rows. Are these sentences in the gold set?
- **One Fürstenfeldbruck row, several obligations** (e.g. TEC-003): is the gold unit the buyer's row, and how is a model scored that splits the row into parts?
- **Is one prose document enough as gold?** FWU is the only hand-labelled prose document until Eisenach is labelled.
