# Document shape

## Prediction, written before reading
- How I expect requirements to be written:
    - different possibilities:
        - a table with a column using a document specific encoding whether something is a hard requirement (keyword "muss"), optional (keyword "kann")
        - a freetext using similar keywords in order to indicate the requirements
        - several headings (to indicated what type of requirement the reader is dealing with) and a combination of freetext or tables 
- Where I expect extraction to struggle:
    - documents which do not follow a coherent definition of the requirements
    - freetext is probably harder to classify since the text can hold words in a different context, while the algorithm reads them as requirements although they appear in a different context

## 751894-2026 FWU — Anforderungsbeschreibung, 10 pages

**How is a requirement marked as mandatory?**
(muss / soll / kann in prose? a numbered item? a heading? something else?)
- in general the requirements are defined in prose and sit mostly in chapter 4 "Anforderungsbeschreibung", while part of them can also be found in chapter 1
- the keywords "muss" and "müssen" (plural) definitely indicates a mandatory requirement
- the keyword "verpflichtet" also carries heavy weight in making something mandatory
- the keyword "hat" is a special case, because it can indicate a requirement, e.g. in chapter 4.1.3 "Tätigkeitsnachweis": "Der AN hat für jedes Teammitglied monatlich einen Tätigkeitsnachweis vorzulegen, (...)"

**Two levels or three?**
(does "soll" appear as its own category, or only as ordinary German?)
Soll appears in its own category, but only in prose. So it needs to be found in a free text: 
- "Das Team soll den AG darüber hinaus proaktiv unterstützen, neue Use Cases zu identifizieren, konzeptionell auszuarbeiten und die technische Umsetzung vorzubereiten."
- "Dabei sollte auch das UI/UX-Konzept maßgeblich verantwortet werden, Userfeedback von Lehrkräften und SchülerInnen strukturiert eingeholt und ausgewertet werden."
- "Abläufe sollen vorzugsweise durch Grafiken veranschaulicht werden."

**What is ONE requirement?**
(a numbered item? a sentence? a bullet? does one paragraph hold several?)
A requirement can appear either in a sentence or a bullet

**Do requirements have IDs?**
(e.g. A-001, 3.2.1, none)
No, not all all. You could only tag requirements according to the heading they fall into

**What else travels with each one?**
(section number, category, reference to a norm, priority)
Section number, sometimes reference to a law or norm

**Prose, tables, bullets, or mixed?**
- prose
- bullets

No tables

**Where does it get messy?**
(annexes, cross-references, tables split across pages, requirements buried in
background text)
- in the chapter "Anforderungsbeschreibung" there are not only requirement defintions for the contractor (requirements relevant for the extraction), but also what the sponsor/originator promises to provide (e.g. Product Management, Git-Repository, CI/CD Pipeline, User Story Definitions, etc.). This can be found in chapter 4.1.1 "Beistellungen des Auftraggebers"
- sometimes the prose does not provide indicate that a requirement is mandatory and is rather worded vaguely/fuzzy, e.g. in chapter 4.3 "Anforderungen an den Betrieb", third bullet point: "Kontinuierliches Monitoring der Software bzgl. Antwortzeit, Fehlerrate und Res-
sourcennutzung: Das bestehende Monitoringkonzept ist anzupassen, weiterzuentwickeln und durchgehend umzusetzen, um die Systemleistung und Verfügbarkeit in Echtzeit zu überwachen und bei betriebsbeeinträchtigend oder betriebsverhindernden Abweichungen sofort geeignete Maßnahmen zu ergreifen, sowie den AG darüber umgehend in Kenntnis zu setzen" -> no explicit word indicating this is a mandatory requirement, although in the context of the paragraph before the bullet points it reads as such and "Das bestehende Monitoringkonzept ist anzupassen, weiterzuentwickeln und durchgehend umzusetzen, um die Systemleistung und Verfügbarkeit in Echtzeit zu überwachen und bei betriebsbeeinträchtigend oder betriebsverhindernden Abweichungen sofort geeignete Maßnahmen zu ergreifen" indicates it with the word "ist" from my understanding (while not being 100% from a legal perspective).
- this paragraph defines clearly that the team needs to be the same over the course of the whole project and no team member should be replaced, while still leaving the possibility open to replace it in extreme cases: "Das vom AN anzubietende Team ist für die Dauer der Vertragslaufzeit für die vertragsgegenständlichen Leistungen einzusetzen. Ein Wechsel namentlich angebotener Mitarbeitende ist nur aus wichtigem Grund zulässig. Bei einem Wechsel sind vom AN mindestens anhand der Bewertungskriterien des Vergabeverfahrens gleichqualifzierte Mitarbeitende als Ersatz anzubieten."

**Is there a legend defining the markers? Which page?**
Since the requirements are only defined in prose and bullet points (also in prose) there is no legend.

## What I got wrong in my prediction
I was excepting a table, which the document does not include. I did not except that there are possibilities to indicate a mandatory requirement using other words than "muss".

## Text extraction: what the first ingest run showed (1 December)
*Added by Claude after the first ingest run. These are observations about the extracted text in `data/text/`, not about how buyers write.*

**Tables lose their rows.** pymupdf writes each table cell on its own line. Example: BSI (724921-2026), page 27, the schedule table comes out as `AP 9` / `Fuzzing IP` / `1` / `12` / `Datum` … and which cells formed one row is lost. That table holds prices, not requirements, but a requirement table would break the same way. Consequence: a requirement read from a table may not exist as one continuous verbatim string in the text.

**Bullets come apart from their text.** In Kirchweihtal and BSI the bullet `-` sits alone on one line and its text starts on the next.

**Words are split at line ends.** E.g. `Res-` / `sourcennutzung` in FWU 4.3. Counts of lines ending in a split word: FWU 88, Kirchweihtal 255, MD-IT 2,248, Fürstenfeldbruck 0. A verbatim quote or a keyword search across such a break fails unless the split is undone first.

**Page headers repeat inside the text.** Every FWU page starts with "Weiterentwicklung AIS.chat (Vergabeverfahren 27/2026) / Anforderungsbeschreibung / Stand: 19.11.2026" and the page number. A requirement that runs across a page break gets this text in its middle.

**Decision:** the text file stays faithful to the PDF. Line-end splits are undone and headers removed only when text is compared: in the grounding check and in matching.

## 739401-2026 Kirchweihtal — one observation before reading
*Added by Claude from the ingest output. The full reading is still to do.*

**The level can sit in the heading, not in the sentence.** Seven subsections are titled "Zwingende Punkte", e.g. 4.3.2 "Zwingende Punkte (Fahrer- und Fahrzeugdisposition)", page 12. Some bullets underneath say *muss*; others are bare phrases with no marker at all, e.g. "Schnelle Turnusplanung über verschiedene Turnusgruppen." The heading is what makes them mandatory. The subsection before (4.3.1 "Allgemein") is prose. No heading for optional points was found.

Consequences: a keyword search on *muss* misses these bullets. Open question for the schema: when the marker comes from a heading, what goes into the verbatim-marker field?
## 754630-2026 Fürstenfeldbruck — Anlage 1 Technisches Leistungsverzeichnis, 11 pages
*Gold-set document. The Leistungsbeschreibung (17 pages) had only six "muss": it describes the services in prose. The requirement catalogue is Anlage 1, which replaced it in the corpus (D-015).*

**How is a requirement marked as mandatory?**

**Two levels or three?**

**What is ONE requirement?**

**Do requirements have IDs?**

**What else travels with each one?**

**Prose, tables, bullets, or mixed?**
(if tables: how does `data/text/754630-2026.txt` render them?)

**Where does it get messy?**

**Is there a legend defining the markers? Which page?**

## 728762-2026 Eisenach — Leistungsbeschreibung, 25 pages
*Hard slice, labelled later (Wed 9 Dec). Mixes civil installation with IT: which parts are which?*

**How is a requirement marked as mandatory?**

**Two levels or three?**

**What is ONE requirement?**

**Do requirements have IDs?**

**What else travels with each one?**

**Prose, tables, bullets, or mixed?**
(if tables: how does `data/text/728762-2026.txt` render them?)

**Where does it get messy?**

**Is there a legend defining the markers? Which page?**

## Across the three documents: what agrees, what differs
