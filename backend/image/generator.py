from typing import Literal, Union
from PIL import Image
import base64
import openai
import io
from diffusers import StableDiffusionPipeline, DDIMScheduler
import torch
from openai import OpenAI

class OpenAIImageGenerator:
    def __init__(self, model='dall-e-3', **kwargs):
        self.model=model
        self.client = OpenAI()

    def generate(self, prompt: str, width=1024, height=1024) -> Image:
        print(f'Calling OpenAI with model {self.model} and prompt: {prompt}')
        result = self.client.images.generate(
            model=self.model,
            prompt=prompt,
            response_format='b64_json',
            size=f'{width}x{height}'
        )

        image_base64 = result.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        image = Image.open(io.BytesIO(image_bytes))
        return image


    def _generate_legacy(self, prompt: str, width=1024, height=1024) -> Image:
        size=f'{width}x{height}'

        print(f'Calling OpenAI with model {self.model} and prompt: {prompt}')
        response = openai.images.generate(
            model=self.model, prompt=prompt, n=1,
            size=size, response_format='b64_json')

        assert response.data[0].b64_json
        base64_data = response.data[0].b64_json
        imgdata = base64.b64decode(str(base64_data))
        image = Image.open(io.BytesIO(imgdata))
        return image
    
class StableDiffusionImageGenerator:
    def __init__(self,
                 model='runwayml/stable-diffusion-v1-5'):
        self.model = model
        self.diffusion_pipeline = StableDiffusionPipeline.from_pretrained(model,
                                                                          torch_dtype=torch.float16)
        scheduler = DDIMScheduler.from_config(
            self.diffusion_pipeline.scheduler.config)
        self.diffusion_pipeline.scheduler = scheduler


        if torch.cuda.is_available():
            self.diffusion_pipeline.to('cuda')

    def generate(self, prompt: str, width: int=256, height: int=256) -> Image:
        response = self.diffusion_pipeline(prompt,
                                           height=height,
                                           width=width)
        image = response.images[0]
        return image

def create_generator(gen: Literal['openai', 'stable_diffusion'], **kwargs) ->\
    Union[OpenAIImageGenerator, StableDiffusionImageGenerator]:
    if gen == 'openai':
        return OpenAIImageGenerator(**kwargs)
    if gen == 'stable_diffusion':
        return StableDiffusionImageGenerator(**kwargs)
    
    raise f'Unsupproted Image generator: {gen}'
