from openai import OpenAI
from anthropic import Anthropic
from .config import OPENAI_MODEL, ANTHROPIC_MODEL

def ask_openai(prompt: str) -> dict:
    response=OpenAI().chat.completions.create(model=OPENAI_MODEL,messages=[{'role':'user','content':prompt}])
    return {'provider':'openai','model':response.model,'answer':response.choices[0].message.content or '',
            'prompt_tokens':response.usage.prompt_tokens,'completion_tokens':response.usage.completion_tokens}

def ask_claude(prompt: str, system: str='You are a helpful assistant.') -> dict:
    response=Anthropic().messages.create(model=ANTHROPIC_MODEL,max_tokens=1024,system=system,
        messages=[{'role':'user','content':prompt}])
    answer=''.join(x.text for x in response.content if getattr(x,'type',None)=='text')
    return {'provider':'anthropic','model':response.model,'answer':answer,
            'prompt_tokens':response.usage.input_tokens,'completion_tokens':response.usage.output_tokens}

def stream_openai(prompt: str):
    stream=OpenAI().chat.completions.create(model=OPENAI_MODEL,messages=[{'role':'user','content':prompt}],stream=True)
    for chunk in stream:
        part=chunk.choices[0].delta.content
        if part: yield part
