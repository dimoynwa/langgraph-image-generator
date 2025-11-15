from configobj import ConfigObj
from graph.state.section import SectionGraphState, ValidationResult
from prompts import promt_egineering_prompt_tmpl, image_prompt_create_prompt_tmpl, validation_system_prompt
from image.generator import create_generator
from image.util import pil_to_base64
from llm.util import create_model

from langchain_core.runnables import Runnable
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Keep it low as the Local Stable Diffusion is NOT very accurate
VALIDATION_SCORE_THRESHOLD = 20

class PromptEngineeringNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('PromptEngineeringNode', {})
    
    def invoke(self, state: SectionGraphState, config = None, **kwargs):
        """Given section and website decription generate a instruction_text
        for another LLM which will produce prompt for text-to-image-generation. 

        Args:
            state (SectionGraphState): current state graph

        Returns:
            SectionGraphState: updated state graph
        """
        print(f'Prompt engineering node for section {state["section"]}')

        llm = create_model(**self.config)

        prompt = ChatPromptTemplate.from_template(promt_egineering_prompt_tmpl)
        prompt_engineer_chain = prompt | llm | StrOutputParser()

        response: str = prompt_engineer_chain.invoke(input=state)
        result = {
            'instruction_text': response
        }
        print(f'Prompt_engineering_node result: {result}')
        return result

class ImagePromptCreatorNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('ImagePromptCreatorNode', {})

    def invoke(self, state: SectionGraphState, config = None, **kwargs):
        """Given instructions, section and website description, generates
        a prompt specialized for Stable diffusion or Dalle-3 to produce a
        image for section in the website.

        Args:
            state (SectionGraphState): current state graph

        Returns:
            SectionGraphState: updated state graph
        """
        print(f'Image prompt creator node for section {state["section"]}')

        llm = create_model(**self.config)

        prompt = ChatPromptTemplate.from_template(image_prompt_create_prompt_tmpl)
        img_prompt_creator_chain = prompt | llm | StrOutputParser()

        response: str = img_prompt_creator_chain.invoke(input=state)
        result = {
            'image_generation_prompt': response
        }
        print(f'Image_prompt_creator_node result: {result}')
        return result

class GenerateImageNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('GenerateImageNode', {})

    def invoke(self, state: SectionGraphState, config = None, **kwargs):
        """Generate image based on a prompt specialized for text-to-image.

        Args:
            state (SectionGraphState): current state graph

        Returns:
            SectionGraphState: updated state graph
        """
        if 'validation_result' in state:
            validation_result = state['validation_result']
            state_prompt = validation_result.refined_prompt
        else:
            state_prompt = state['image_generation_prompt']
        print(f'Generate image for promtp: {state_prompt}')
        image_gen = self.config.get('image_generator', 'openai')
        image = create_generator(gen=image_gen, **self.config)\
            .generate(prompt=state_prompt)
        
        return {
            'image': image
        }
    
class ValidateImageNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('ValidateImageNode', {})

    def invoke(self, state: SectionGraphState, config = None, **kwargs):
        print(f'Validate image for section {state["section"]}')

        llm = create_model(**self.config).with_structured_output(ValidationResult)
        image_prompt = state['image_generation_prompt']
        image_b64 = pil_to_base64(state['image'])
        
        # --- Messages ---
        messages = [
            HumanMessage(content=[
                    {
                        "type": "text", "text": validation_system_prompt
                    },
                    {
                        "type": "text", "text": f"Description prompt: '{image_prompt}'"
                    },
                    {
                        "type": "image",
                        "source_type": "base64",
                        "mime_type": "image/jpeg",
                        #"data": f"data:image/png;base64,{image_b64}"
                        "data": image_b64
                    }
                ])
        ]

        validation_result: ValidationResult = llm.invoke(input=messages)
        return {
            'validation_result': validation_result,
        }
    
class ValidImageGate(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.name = 'Valid image gate'
        self.config = app_config.get('ValidImageGate', {})
        self.validation_score_threshold =\
            int(self.config['validation_score_threshold'])

    def invoke(self, state: SectionGraphState, config = None, **kwargs):
        validation_result = state['validation_result']
        print(f'Valid image gate for section {state["section"]}, validation result: {validation_result}')

        score = validation_result.relevance_score
        if score >= self.validation_score_threshold:
            return 'Valid'
        print(f'Image not validated: {validation_result}')
        return 'Not valid'