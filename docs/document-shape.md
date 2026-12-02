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
A requirement can appear either in a sentence or a bullet.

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
*Gold-set document. Replaces the Leistungsbeschreibung (17 pages, only six "muss"); see D-015.*
Assumption: the requirements are defined with a different word or abbreviated with an acronym so that the word "muss" does not appear that often.

**How is a requirement marked as mandatory?**
- with the acronym "M" in the column "Priorität" in the tables of the document

**Two levels or three?**
Three levels of requirements:
- M = mandatory (Muss-Anforderung (Ausschlusskriterium bei Nichterfüllung))
- S = target (Soll-Anforderung (Bewertungskriterium))
- O = optional (Optionale Anforderung)

**What is ONE requirement?**
A single requirement consists of an ID, the description of the requirement and its requirement-level/priority, defined in one row of the table
- simple example: TEC-008; Test- und Produktivumgebungen müssen getrennt sein.; M
- more complex example (since it contains three obligations in one row/requirement): TEC-003; Hosting Anbieter, Rechenzentrumsstandorte (muss Deutschland/EU sein) und Speicherorte der Daten sind offenzulegen. Der Hersteller ist auch der Betreiber des Rechenzentrums.; M

**Do requirements have IDs?**
- Yes, they do. Consisting of a letter code in the beginning (3-4 letters all cap in this document, e.g. TEC or COST), a hyphen and a running number (2-3 digits), e.g. TEC-004, TEC-052, TEC-103, COST-04, etc.

**What else travels with each one?**
- Three columns (ID, description of the technical requirement (Technische Anforderung), priority (Priorität))
- every table sits under a numbered section heading

**Prose, tables, bullets, or mixed?**
(if tables: how does `data/text/754630-2026.txt` render them?)
Tables
Rendering: ID, requirement description and requirement-level/priority all appear in new lines. However, the requirement description is rendered across several lines (probably because there is a line break for free text in the cell if it is too long), and hyphenated words get broken at line ends (look at TEC-106 and COST-01). Here the hyphen belongs to the word ("Alt-Systeme"), so it must stay when the line break is removed.

**Where does it get messy?**
- some tables (at the end of the document) do not have the same structure as described above with (ID, Technische Anforderung, Priorität), but are tables defining evaluation criteria (column "Prüfkriterium") and require proof (column "Nachweis")". Similar to that there is another table structure asking the provider (AN) to itemize all technical costs separately. This table has the columns cost item ("Kostenposition") and price quote ("Preisangabe") instead.
- There are requirements outside the table. In the prose on pages 1 and 2, the line just under the heading of section 13, and section 15. *(Claude)* Examples: "Das System ist primär als SaaS … zu betreiben" (p.1), "Der Anbieter muss zu jeder Position den Erfüllungsgrad … angeben" (p.2), "Der Anbieter muss sämtliche technischen Kosten gesondert ausweisen" (section 13), "Der Anbieter soll abschließend folgende Angaben machen" with twelve bullets (section 15). The section 15 bullet "Hosting- und Rechenzentrumsstandorte (muss DE/EU)" repeats TEC-003. Open question in decisions.md.

**Is there a legend defining the markers? Which page?**
Yes, the legend can be found on page 2 at the top and is titled with "Einstufung:". Afterwards, there follows the definition:
"
M = Muss-Anforderung (Ausschlusskriterium bei Nichterfüllung)
S = Soll-Anforderung (Bewertungskriterium)
O = Optionale Anforderung
"

However, the level "O" is never used (92 M, 10 S, 0 O). So for this specific document there are only 2 levels really used. 

There is just one exception: tables without any of the three letters M, S, O. They contain a specific word instead, which determines what type of proof is wanted.

## 728762-2026 Eisenach — Leistungsbeschreibung, 25 pages
*Hard slice, labelled later (Wed 9 Dec). Mixes civil installation with IT: only chapters 1, 2, 3, 8 and 9 are in scope (D-018).*

**How is a requirement marked as mandatory?**
- in general, the text is prose so the requirements can not be clearly identified. So it is similar to the file "751894-2026 FWU". 
- similar keywords in the prose text are used as in "751894-2026 FWU":
    - "muss"/"müssen"
    - "soll"/"sollen"
    - "ist ..."/"sind ..."
    - "darf nicht" / "dürfen nicht": a prohibition, i.e. a mandatory requirement phrased negatively ("Unsichere oder veraltete Verschlüsselungsverfahren dürfen nicht unterstützt werden.")
    - "übernimmt"
    - "hat ... zu" + infinitive ("hat … vorzulegen"); "hat" alone is not a marker
    - "Ziel ist ...": not a requirement. It follows a requirement and gives its reason (D-019)
    - "können": mostly inside a "muss … können" sentence, so the level comes from "muss". "können" giving the contractor permission ("Bestehende Maste können … verwendet werden") is not a requirement
- sometimes requirements are listed as bullet points after prose ("Hierzu gehören mindestens:", "Hierzu gehören:", "müssen ... bereitgestellt werden")

**Two levels or three?**
Similar to "751894-2026 FWU": no clear level structure visible since it is all in prose and bullet-points with different keywords marking whether something is mandatory

*(Claude)* "soll/sollen" does appear (46 times, against 115 "muss/müssen"), but not consistently: chapter 2 has 86 "muss" and 9 "soll", chapter 5 has 0 "muss" and 13 "soll" for the core of what is bought. With chapters 4 to 7 out of scope, about 15 "soll" sentences remain. Labelled by the word, as decided in D-020.

**What is ONE requirement?**
- "Die Architektur muss modular aufgebaut sein ..."
- "Die Bedienung des Systems muss vollständig webbasiert über Standard-Webbrowser erfolgen."

*(Claude)* Rule, as decided in D-021: one sentence with an obligation marker is one requirement, even if it lists several verbs. Each bullet under a lead-in with a marker is one requirement and takes the lead-in's level. Markers are "muss/müssen", "soll/sollen", "ist/sind/hat … zu" + infinitive, "verpflichtet", "darf nicht". Whether the lead-in itself also counts is still open (FWU 4.4).

**Do requirements have IDs?**
No

**What else travels with each one?**
Sometimes a requirements is specified using bullet points (e.g. what type of integrations it must be able to facilitate): 
"
Die Lösung muss insbesondere für die zukünftige Integration folgender Anwendungen vorbereitet sein:
- Parkraummanagement und Parkleitsysteme
- Dynamische Informationsanzeigen
- Lichtsignalanlagen- und Verkehrsmanagementsysteme
- Umwelt- und Luftgütesensorik
- KI-gestützte Verkehrs- und Mobilitätssensoren
- Reisezeit- und Verkehrsdatenerfassung
- Bereitstellung von Mobilitätsdaten an nationale Datenplattformen insbesondere die Mobilithek per Datex II.
"

*Added by Claude:*
- **Section number.** Up to three levels, e.g. 2.3.4 "Steuerung von Verkehrsinformationstafeln". In the extracted text the chapter number sits on its own line above the heading ("5" / "Kamerabasiertes Erfassungssystem").
- **References to norms and standards** inside the sentence, e.g. DIN EN 12966 (LED signs, 4.2), OCIT-O, OCIT-C, DATEX II, MQTT (interfaces, chapter 3), TLS 8+1 (vehicle classes, chapter 5), WGS84 / EPSG 4326 (coordinates, chapter 5).

**Prose, tables, bullets, or mixed?**
(if tables: how does `data/text/728762-2026.txt` render them?)
Prose and bullet points mixed. It also contains tables, but this is replicating the requirements from prose/bullet points and asking the provider to specify prices. So it seems like this is not really required for our model.

**Where does it get messy?**
Overall, it is rather messy due to different keywords, which might mean something is mandatory and therefore, leave room for interpretation.

*Added by Claude, with counts from `data/text/728762-2026.txt`:*

Scope
- **Software and field hardware in one document.** Chapters 2, 3 and 8 describe software: the central platform, interfaces, the citizen dashboard. Chapters 4 to 7 describe equipment on the street and its installation: LED signs with masts and foundations (4), cameras (5), the parking sites (6), roadside units (7). Chapter 4.1 is construction work (Tiefbau, Stromversorgung, Baustelleneinrichtung). See D-018.
- **Tables that are not requirement lists.** Chapter 10 is the scoring scheme, chapter 11 the price list (Leistungsverzeichnis). Both repeat requirements in short form, so a model reading them would produce duplicates.

Level
- **"soll" means different things in different chapters.** Chapter 2 has 86 *muss/müssen* and 9 *soll/sollen*. Chapter 5 has 0 *muss* and 13 *soll*, used for the core of what is bought: "Es soll ein optisches Sensorsystem … eingesetzt werden." Several people seem to have written the document. In the chapters that stay in scope, *soll* is rare.
- **"Soll" as a noun.** "Soll-Zustand" / "Ist-Zustand" (target and actual state of a sign, 2.3.4) is not a level marker. A keyword search for *soll* counts it.
- **"optional" with two meanings.** "Optional soll die Lösung Verfahren zur Analyse historischer Daten und zur Prognose zukünftiger Auslastungen unterstützen" (2.3.5) is an optional feature. "Manuell ausgelöste Schaltungen müssen optional gegenüber automatischen Schaltungen priorisiert werden können" (2.3.4) is a mandatory requirement that something be configurable.
- **Obligations without a modal verb:** *zu* + infinitive ("Es ist ein digitales … Dashboard … bereitzustellen", chapter 8), *übernimmt* (2.2), and plain statements in the present tense ("Die Lieferung erfolgt inklusive Systemmast", "Der Pixelabstand beträgt 10 mm").

What is one requirement
- **Open and closed lists under a lead-in.** "Hierzu gehören mindestens:" makes every bullet binding. "Dazu gehören beispielsweise:" (chapter 8) and "insbesondere" give examples. Is an example a requirement?
- **Hedged wording that is hard to check:** "soweit möglich", "funktional gleichwertig", "für die zukünftige Integration … vorbereitet sein".
- **Goals after a requirement:** "Ziel ist …", 10 times, usually after a *muss* sentence. See D-019.
- **Obligations of the buyer (AG):** "werden die Stromversorgung und Tiefbauarbeiten bauseits gestellt" (chapter 5), "erfolgt die Erstentstörung … durch Personal des Auftraggebers" (chapter 9). See D-011.

Text extraction
- **One word per line.** In chapter 7 a justified paragraph comes out with each word on its own line ("Mobilitätsdaten" / "als" / "auch" / "der" …), page 17. A verbatim quote across it only matches after whitespace is normalised.
- **Page header on every page:** "Stadtverwaltung Eisenach" (27 times) and "Seite n von 25".
- **19 lines end in a split word.**
- **The corpus file is version 3** of the Leistungsbeschreibung. Labels follow this version (D-006).

**Is there a legend defining the markers? Which page?**
No legend

## Across the three documents: what agrees, what differs
What agrees:
- The term "muss" is the most important keyword across all documents independent of their structure (table, prose, bullet point).
- for both documents with prose there is the structure where bullet points specify a requirement, which might have been introduced in a sentence before the bullet-points
- all documents are divided into different sections grouping similar requirements together by using headings

What differs:
- not all documents have requirements with IDs (754630-2026 Fürstenfeldbruck clearly defines and numbers requirements)
- one document mostly defines requirements clearly in a table and also whether something is absolutely mandatory is clearly defined using a scheme. In the other documents it is not as clearly since the document is defined in prose

*(Claude, sharpening the points above)*
- Every document has a strongest level, but it is signalled in three ways: "muss" or "ist … zu" in prose, the letter M in a column (Fürstenfeldbruck), a heading (Kirchweihtal, "Zwingende Punkte").
- The unit differs: in Fürstenfeldbruck the buyer decides what one item is (one row, even if it holds three obligations, TEC-003); in the prose documents the sentence rule decides (D-021). Matching is one-to-one (D-014), so a model that splits TEC-003 into three gets one match and two false positives. The prompt must say that in a table one row is one requirement.

## What this means for the extractor
*Draft by Claude, agreed 2 December. Ivo to rephrase in his own words.*

**Where a keyword search for muss/soll/kann will do well:** prose sentences with "muss" (FWU, Eisenach chapter 2).

**Where it will miss:** "zu" + infinitive and "verpflichtet"; bullets that take their level from a lead-in or a heading (Kirchweihtal); Fürstenfeldbruck rows marked M without "muss" (TEC-001).

**Where it will find things that are not there:** "Soll-Zustand"; "können" meaning ability; obligations of the buyer; "muss" in brackets inside a row.

**What the model has to do that the keyword search cannot:** tell contractor obligations from buyer obligations; read the level from a column, a heading or a lead-in; give a verbatim quote.

**Ruled out:** spreadsheets, Eisenach chapters 4 to 7, amendments, the tender overview.

**Prediction for the first run:** recall is higher on Fürstenfeldbruck than on prose; level accuracy is worst on "soll"; most false positives are buyer obligations and goals.
