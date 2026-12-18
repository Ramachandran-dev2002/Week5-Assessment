import logging
from fastapi import FastAPI,Depends,HTTPException,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .config import get_settings
from .dependencies import get_store,get_llm_client,require_api_key
from .schemas import SessionCreate,ChatRequest
from .store import MemoryStore
logger=logging.getLogger(__name__); settings=get_settings()
app=FastAPI(title='Week 5 Task 4 – Secured Chat Backend')
app.add_middleware(CORSMiddleware,allow_origins=settings['allowed_origins'],allow_credentials=True,
                   allow_methods=['GET','POST','OPTIONS'],allow_headers=['Content-Type','x-api-key'])
@app.exception_handler(HTTPException)
async def http_error(request:Request,exc:HTTPException):
    labels={401:'unauthorized',403:'forbidden',404:'not_found',413:'too_long',502:'llm_failure'}
    return JSONResponse(status_code=exc.status_code,content={'error':labels.get(exc.status_code,'http_error'),'detail':exc.detail},headers=exc.headers)
@app.get('/health')
async def health(): return {'status':'ok'}
@app.post('/sessions')
async def create_session(data:SessionCreate,user:str=Depends(require_api_key),store:MemoryStore=Depends(get_store)):
    item=store.create(data.title); return {'id':item.id,'title':item.title}
@app.post('/sessions/{session_id}/chat')
async def chat(session_id:int,data:ChatRequest,user:str=Depends(require_api_key),store:MemoryStore=Depends(get_store),llm=Depends(get_llm_client)):
    item=store.get(session_id)
    if item is None: raise HTTPException(404,'Session not found')
    item.messages.append({'role':'user','content':data.message})
    try:
        if llm is None: answer='Mock assistant response'
        else: answer=await llm(data.message,item.messages)
    except Exception as exc:
        logger.exception('LLM request failed'); raise HTTPException(502,'LLM request failed') from exc
    item.messages.append({'role':'assistant','content':answer})
    return {'session_id':session_id,'answer':answer}
@app.get('/sessions/{session_id}/messages')
async def history(session_id:int,user:str=Depends(require_api_key),store:MemoryStore=Depends(get_store)):
    item=store.get(session_id)
    if item is None: raise HTTPException(404,'Session not found')
    return {'session_id':session_id,'messages':item.messages}
