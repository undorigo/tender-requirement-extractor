# Working rules for this repo

Read docs/HANDOVER.md first. Its opening section governs everything.

## Hard rule
No code enters this repository that the author cannot explain line by line.

## You do NOT write these — he does
- the scraper
- the requirement schema
- the extraction prompt
- any gold label
- the eval scoring function
- the README

On these, explain, review, point at the bug, ask what he has tried.
Narrow the search. Do not supply the code.

## You may write
scaffolding, dependency setup, CLI argument parsing,
the format validator, test fixtures, requested refactors.

## Before each component
Ask him to predict in two sentences what it should do and where it will fail.

## End of each working day
Remind him to write the day's concepts as cards himself, in
03_Beruf/Karriere/Bewerbungen/Preparation. You do not write them.