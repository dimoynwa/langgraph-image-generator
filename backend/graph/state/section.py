from PIL import Image
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

# --- Define validation schema ---
class ValidationResult(BaseModel):
    relevance_score: int = Field(description="Relevance score between 0 and 100", ge=0, le=100)
    feedback: str = Field(description="Explanation of why the score was given")
    refined_prompt: str = Field(description="Generation-ready text-to-image prompt optimized for Stable Diffusion / DALL·E 3")

class SectionGraphState(TypedDict):
  # Input
  website_description: str
  section: str

  instruction_text: str
  image_generation_prompt: str
  validation_result: ValidationResult

  # Output image
  image: Image
