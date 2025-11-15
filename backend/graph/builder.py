from configobj import ConfigObj
from langgraph.graph import StateGraph, START, END

from graph.nodes.worker import ImageGeneratorWorker, assign_workers
from graph.nodes.main import CreateSectionsNode, GenerateSessionIdNode
from graph.state.main import GraphState
from graph.nodes.section import (
    ImagePromptCreatorNode, PromptEngineeringNode, GenerateImageNode, ValidImageGate, ValidateImageNode)
from graph.state.section import SectionGraphState

def create_section_subgraph(config: ConfigObj = {}):
    img_graph_builder = StateGraph(SectionGraphState)

    # Add nodes
    img_graph_builder.add_node('prompt_engineer', PromptEngineeringNode(config))
    img_graph_builder.add_node('image_prompt_creator', ImagePromptCreatorNode(config))
    img_graph_builder.add_node('generate_image', GenerateImageNode(config))
    img_graph_builder.add_node('validate_relevancy', ValidateImageNode(config))

    # Add edges
    img_graph_builder.add_edge(START, 'prompt_engineer')
    img_graph_builder.add_edge('prompt_engineer', 'image_prompt_creator')
    img_graph_builder.add_edge('image_prompt_creator', 'generate_image')
    img_graph_builder.add_edge('generate_image', 'validate_relevancy')
    img_graph_builder.add_conditional_edges('validate_relevancy', ValidImageGate(config), {
        'Valid': END,
        'Not valid': 'generate_image'
    })

    img_graph = img_graph_builder.compile()
    return img_graph

def create_main_graph(config: ConfigObj = {}):
    section_sub_graph = create_section_subgraph(config)

    graph_builder = StateGraph(GraphState)

    # Add Nodes 
    graph_builder.add_node('generate_session_id', GenerateSessionIdNode(config))
    graph_builder.add_node('create_sections', CreateSectionsNode(config))
    graph_builder.add_node('image_gen_worker', ImageGeneratorWorker(section_sub_graph,
                                                                    config))

    # Add Edges
    graph_builder.add_edge(START, 'generate_session_id')
    graph_builder.add_edge('generate_session_id', 'create_sections')
    graph_builder.add_conditional_edges('create_sections', assign_workers, ['image_gen_worker'])

    graph_builder.add_edge('image_gen_worker', END)

    graph = graph_builder.compile()

    return graph