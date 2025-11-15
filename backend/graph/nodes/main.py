from graph.state.main import GraphState, WebsiteSections
from graph import IMAGES_STORE_BASE_FOLDER
from llm.util import create_model
from prompts import sections_generator_prompt_tmpl

import os
import uuid
from configobj import ConfigObj
from langchain_core.runnables import Runnable
from langchain_core.prompts import ChatPromptTemplate

class GenerateSessionIdNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('GenerateSessionIdNode', {})

    def invoke(self, _: GraphState, config = None, **kwargs):
        session_id = str(uuid.uuid4())
        print(f'Generated session ID: {session_id}')

        # Create folder for storing session images
        store_path = os.path.join(IMAGES_STORE_BASE_FOLDER, session_id)
        os.makedirs(store_path, exist_ok=True)

        assert os.path.exists(store_path)

        return {
            'session_id': session_id
        }

class CreateSectionsNode(Runnable):
    def __init__(self, app_config: ConfigObj):
        super().__init__()
        self.config = app_config.get('CreateSectionsNode', {})

    def invoke(self, state: GraphState, config = None, **kwargs):
        print(f'Generate sections for {state.get("session_id")}')
        llm = create_model(**self.config).with_structured_output(WebsiteSections)

        prompt_tmpl = ChatPromptTemplate.from_template(sections_generator_prompt_tmpl)
        sections_generator_chain = prompt_tmpl | llm

        response: WebsiteSections = sections_generator_chain.invoke(input=state)

        print(f'Generated sections: {[s.name for s in response.sections]}')

        return {
            'sections': response
        }