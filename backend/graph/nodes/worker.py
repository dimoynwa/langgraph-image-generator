from configobj import ConfigObj
from graph.state.main import ImageGenWorkerState, GraphState
from graph.state.section import SectionGraphState
from image.util import save_image

from langchain_core.runnables import Runnable
from langgraph.types import Send

class ImageGeneratorWorker(Runnable):
    def __init__(self, img_gen_subgraph: Runnable, app_config: ConfigObj):
        super().__init__()
        self.img_gen_subgraph = img_gen_subgraph
        self.config = app_config.get('ImageGeneratorWorker', {})

    def invoke(self, worker_state: ImageGenWorkerState,
               config = None, **kwargs):
        print(f'Worker state: {worker_state}')
        section_name = worker_state['section'].name
        section_id = worker_state['section'].identifier
        print(f'Gnerate image Worker for section: {section_name}')
        section_graph_state: SectionGraphState = {
            'website_description': worker_state['website_description'],
            'section': section_name
        }

        response: SectionGraphState = self.img_gen_subgraph.invoke(input=section_graph_state)

        save_image(response['image'], worker_state['session_id'], section_id)

        return {
            'images': [section_id]
        }

def assign_workers(state: GraphState) -> GraphState:
  """Assign a worker to a section"""

  sections_list = state['sections'].sections

  # Kick off section writting in parallel using Send API
  return [Send('image_gen_worker', { 
      'website_description': state['website_description'],
      'session_id': state['session_id'],
      'section': section }) for section in sections_list]