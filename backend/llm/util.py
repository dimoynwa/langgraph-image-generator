from typing import Literal
from langchain_core.language_models import BaseChatModel
from langchain_openai.chat_models import ChatOpenAI
from langchain_ollama.chat_models import ChatOllama
from langchain_groq.chat_models import ChatGroq

LLMClass = Literal['openai', 'ollama', 'groq']

def _resolve_chat_class(llm_class: LLMClass):
    if llm_class == 'openai':
        return ChatOpenAI
    elif llm_class == 'ollama':
        return ChatOllama
    elif llm_class == 'groq':
        return ChatGroq
    raise f'Unsopported model {llm_class}'

def create_model(llm_class: LLMClass = 'openai',
                 model='gpt-4.1',
                 temperature=.7) -> BaseChatModel:
    cls = _resolve_chat_class(llm_class)
    return cls(model=model, temperature=temperature)