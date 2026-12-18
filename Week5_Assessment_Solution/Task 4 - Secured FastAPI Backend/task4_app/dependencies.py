import secrets
from fastapi import Header,HTTPException,Depends
from .config import get_settings
from .store import MemoryStore
_store=MemoryStore()
def get_store(): return _store
def get_llm_client(): return None
def require_api_key(x_api_key:str|None=Header(default=None),settings:dict=Depends(get_settings)):
    if not x_api_key: raise HTTPException(401,'API key required')
    if not any(secrets.compare_digest(x_api_key,key) for key in settings['api_keys']): raise HTTPException(403,'Invalid API key')
    return x_api_key
