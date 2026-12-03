"""The requirement schema: what one extracted requirement looks like.

The same shape is used for the gold set, for the model's output and for the 
baseline's output, so that all three can be compared by the scoring function.

"""

from typing import Literal
from pydantic import BaseModel

class Requirement(BaseModel):
    """A single requirement, as extracted from a tender document.

    Attributes:
        level: How binding a requirement is: mandatory, desired, or optional.
        quote: The verbatim quote from the tender document that contains the requirement.
        marker: The marker that sets the level of the requirement (e.g. "muss", "ist … zu", "M", "sollte", etc.).
            Written as the words stand in the text, with " … " where words are left out.
        marker_source: To record where the marker was found (e.g. sentence, lead-in, heading, table).
        section: The section of the tender document where the requirement was found.
        page: The page number of the tender document where the requirement was found.
            If the quote runs across a page break, the page where it starts.
        notice_id: The identifier of the tender notice (e.g. 751894-2026).
        requirement_id: An optional identifier for the requirement (e.g. TEC-003).
        section_title: The title of the section where the requirement was found.
    """
    level: Literal["mandatory", "desired", "optional"]
    quote: str
    marker: str
    marker_source: Literal["sentence", "lead-in", "heading", "table"]
    section: str
    page: int
    notice_id: str
    requirement_id: str | None = None
    section_title: str
