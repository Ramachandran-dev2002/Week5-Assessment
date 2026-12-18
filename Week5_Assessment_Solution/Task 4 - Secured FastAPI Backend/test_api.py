import pytest
from fastapi.testclient import TestClient
from task4_app.main import app
from task4_app.dependencies import get_store,get_llm_client
from task4_app.store import MemoryStore
@pytest.fixture
def client():
    store=MemoryStore(); app.dependency_overrides[get_store]=lambda:store; app.dependency_overrides[get_llm_client]=lambda:None
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()
def headers(): return {'x-api-key':'local-dev-key'}
def make_session(c): return c.post('/sessions',headers=headers(),json={'title':'Support'}).json()['id']
def test_health_public(client): assert client.get('/health').status_code==200
def test_missing_key_401(client): assert client.post('/sessions',json={}).status_code==401
def test_wrong_key_403(client): assert client.post('/sessions',headers={'x-api-key':'bad'},json={}).status_code==403
def test_create_session(client): assert client.post('/sessions',headers=headers(),json={}).status_code==200
def test_empty_message_422(client):
    sid=make_session(client); assert client.post(f'/sessions/{sid}/chat',headers=headers(),json={'message':''}).status_code==422
def test_overlong_message_422(client):
    sid=make_session(client); assert client.post(f'/sessions/{sid}/chat',headers=headers(),json={'message':'x'*2001}).status_code==422
def test_missing_session_404(client): assert client.get('/sessions/999/messages',headers=headers()).json()['error']=='not_found'
def test_chat_and_history(client):
    sid=make_session(client); r=client.post(f'/sessions/{sid}/chat',headers=headers(),json={'message':'Hi'})
    assert r.status_code==200; rows=client.get(f'/sessions/{sid}/messages',headers=headers()).json()['messages']; assert len(rows)==2
def test_cors_allowed_origin(client):
    r=client.options('/sessions',headers={'Origin':'http://localhost:3000','Access-Control-Request-Method':'POST'})
    assert r.headers.get('access-control-allow-origin')=='http://localhost:3000'
def test_cors_rejects_other_origin(client):
    r=client.options('/sessions',headers={'Origin':'https://bad.example','Access-Control-Request-Method':'POST'})
    assert 'access-control-allow-origin' not in r.headers
