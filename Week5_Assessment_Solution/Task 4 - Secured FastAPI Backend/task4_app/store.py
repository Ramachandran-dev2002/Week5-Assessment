from dataclasses import dataclass,field
from itertools import count
@dataclass
class ChatSession:
    id:int
    title:str
    messages:list=field(default_factory=list)
class MemoryStore:
    def __init__(self): self._ids=count(1); self.sessions={}
    def create(self,title):
        item=ChatSession(next(self._ids),title); self.sessions[item.id]=item; return item
    def get(self,sid): return self.sessions.get(sid)
