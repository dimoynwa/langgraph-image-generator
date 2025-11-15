from graph import IMAGES_STORE_BASE_FOLDER
from graph.state.main import GraphState
from graph.builder import create_main_graph, create_section_subgraph
from graph.state.section import SectionGraphState

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import io
from typing import List
from dotenv import load
from configobj import ConfigObj
import os

assert os.path.exists('./backend/.env')
load('./backend/.env')

assert os.path.exists('./backend/app_config.ini')
config: ConfigObj = ConfigObj('./backend/app_config.ini')
print(config.get('DEFAULT'))

app = FastAPI(title="Image Generator API")

class ImageGenerationRequest(BaseModel):
    website_description: str = Field(description="Description of the image to generate")
    section: str = Field(description="Website section (e.g. website hero, about us, header...)")
    
class CreateSessionRequest(BaseModel):
    website_description: str = Field(description="Description of the image to generate")
    number_of_images: int = Field(description='Number of images to generate', ge=2, le=15)

class CreateSessionResponse(BaseModel):
    session_id: str = Field(description='Session ID generated')
    number_of_images: int = Field(description='Number of images to generate', ge=2, le=15)
    images: List[str] = Field(description='Image identifiers')

@app.post("/generate-image")
async def generate_image(request: ImageGenerationRequest):
    """
    Generate an image based on website description and generator type and website section.
    """
    try:
        graph = create_section_subgraph(config)

        input_state: SectionGraphState = {
            'website_description': request.website_description,
            'section': request.section
        }

        result: SectionGraphState = graph.invoke(input=input_state)

        # Convert to bytes
        img_byte_arr = io.BytesIO()
        result['image'].save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        return StreamingResponse(img_byte_arr, media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.post("/session")
async def create_session(request: CreateSessionRequest):
    try:
        graph = create_main_graph(config)
        input_state: GraphState = {
            'website_description': request.website_description,
            'number_of_images': request.number_of_images
        }

        graph_response: GraphState = graph.invoke(input=input_state)
        response: CreateSessionResponse = CreateSessionResponse(
            session_id=graph_response['session_id'],
            number_of_images=graph_response['number_of_images'],
            images=graph_response['images']
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get('/session/{session_id}')
async def get_gession(session_id):
    try:
        session_path = os.path.join(IMAGES_STORE_BASE_FOLDER, session_id)
        if not os.path.exists(session_path):
            raise HTTPException(status_code=404, detail=f'Session {session_id} not found')
        
        files = [os.path.basename(f).split('.')[0] for f in os.listdir(session_path)]
        print(f'Files for session {session_id}: {files}')

        response: CreateSessionResponse = CreateSessionResponse(
            session_id=session_id,
            number_of_images=len(files),
            images=files
        )
        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get('/session/{session_id}/files/{file_name}')
async def get_gession_file(session_id: str, file_name: str):
    try:
        session_path = os.path.join(IMAGES_STORE_BASE_FOLDER, session_id)
        if not os.path.exists(session_path):
            raise HTTPException(status_code=404, detail=f'Session {session_id} not found')
        
        image_path = os.path.join(session_path, f'{file_name}.jpg')
        if not os.path.exists(image_path):
            raise HTTPException(status_code=404, detail=f'File {file_name} not found for session {session_id}')

        # Convert to bytes
        with open(image_path, "rb") as f:
            img_byte_arr = io.BytesIO(f.read())
        return StreamingResponse(img_byte_arr, media_type="image/png")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)