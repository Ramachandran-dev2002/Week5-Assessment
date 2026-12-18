from pydantic import BaseModel, Field
class SessionCreate(BaseModel): title:str=Field(default='New chat',min_length=1,max_length=100)
class ChatRequest(BaseModel): message:str=Field(min_length=1,max_length=2000)
