from graph import IMAGES_STORE_BASE_FOLDER

from PIL import Image
from io import BytesIO
import base64
from typing import List, Union
import os

# --- Convert PIL image to base64 ---
def pil_to_base64(image: Image):
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

def list_reducer(accumulator: List[str], value: Union[str, List[str]]) -> List[str]:
    """
    Reducer function for building a list of strings.
    
    Args:
        accumulator: The accumulated list of strings
        value: Either a string to append or a list to extend
    
    Returns:
        Updated list with the new value(s) added
    """
    if not accumulator:
        accumulator = []

    if isinstance(value, str):
        accumulator.append(value)
    elif isinstance(value, list):
        accumulator.extend(value)
    else:
        raise TypeError(f"Expected str or list, got {type(value).__name__}")
    
    return accumulator

def save_image(image: Image, session_id: str, img_id: str):
  path = os.path.join(IMAGES_STORE_BASE_FOLDER, session_id,
                      f'{img_id}.jpg')
  image.save(path)