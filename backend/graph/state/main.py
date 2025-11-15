from image.util import list_reducer

from typing import List, Annotated
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

class Section(BaseModel):
    """Represents a single website section definition."""
    name: str = Field(
        description="Human-readable section title, e.g. 'About Us' or 'Our Products'."
    )
    identifier: str = Field(
        pattern=r"^[a-z0-9_]{1,20}$",
        description="Unique identifier (lowercase, underscores only, max 20 chars)."
    )

class WebsiteSections(BaseModel):
    """Structured output: list of website sections."""
    sections: List[Section] = Field(
        description="List of website sections including 'hero' and 'about_us'."
    )

class ImageGenWorkerState(TypedDict):
  website_description: str
  session_id: str
  section: Section

class GraphState(TypedDict):
  # Input
  website_description: str
  number_of_images: int

  # Session id
  session_id: str

  sections: WebsiteSections

  # Image names
  images: Annotated[List[str], list_reducer]