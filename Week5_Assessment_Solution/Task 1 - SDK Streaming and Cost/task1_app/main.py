import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from .config import MAX_INPUT_TOKENS, OPENAI_MODEL
from .providers import ask_openai, ask_claude, stream_openai
from .usage import count_tokens, record_usage, today_usage
app=FastAPI(title='Week 5 Task 1')
class ChatInput(BaseModel): prompt:str=Field(min_length=1,max_length=20000)
@app.post('/chat/openai')
def openai_chat(data:ChatInput):
    if count_tokens([{'role':'user','content':data.prompt}],OPENAI_MODEL)>MAX_INPUT_TOKENS: raise HTTPException(413,'Input exceeds token limit')
    try: result=ask_openai(data.prompt)
    except Exception as exc: raise HTTPException(502,'OpenAI request failed') from exc
    record_usage(result['model'],result['prompt_tokens'],result['completion_tokens']); return result
@app.post('/chat/claude')
def claude_chat(data:ChatInput):
    try: result=ask_claude(data.prompt)
    except Exception as exc: raise HTTPException(502,'Anthropic request failed') from exc
    record_usage(result['model'],result['prompt_tokens'],result['completion_tokens']); return result
@app.post('/chat/stream')
def chat_stream(data:ChatInput):
    if count_tokens([{'role':'user','content':data.prompt}],OPENAI_MODEL)>MAX_INPUT_TOKENS: raise HTTPException(413,'Input exceeds token limit')
    def events():
        try:
            for part in stream_openai(data.prompt): yield 'data: '+json.dumps({'content':part})+'\n\n'
            yield 'data: [DONE]\n\n'
        except Exception: yield 'data: '+json.dumps({'error':'Provider request failed'})+'\n\n'
    return StreamingResponse(events(),media_type='text/event-stream',headers={'Cache-Control':'no-cache','X-Accel-Buffering':'no'})
@app.get('/usage')
def usage(): return today_usage()
