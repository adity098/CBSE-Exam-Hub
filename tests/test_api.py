from fastapi.testclient import TestClient
from backend.main import app
client=TestClient(app)
def test_papers():
    data=client.get('/api/papers').json()
    assert len(data)==16
    assert len({r['id'] for r in data})==16
    assert all(r['question']['status']=='Verified signature' for r in data)
    assert len(client.get('/api/papers?subject=041').json())==4
    assert len(client.get('/api/papers?year=2025').json())==4
    assert len(client.get('/api/papers?q=science').json())==8
    assert client.get('/api/papers?q=unknown').json()==[]
def test_details_and_errors():
    assert client.get('/api/health').json()=={'status':'ok'}
    assert client.get('/api/papers/2022-041').json()['marks']==40
    assert client.get('/api/papers/does-not-exist').status_code==404
    assert client.get('/api/papers/2025-041/invalid/files').status_code==404
def test_mcqs():
    for code in ['041','086','184','087']:
        bank=client.get('/api/mcq/'+code).json()
        assert len(bank)==12
        assert all(0<=q['answer']<len(q['options']) and q['explanation'] for q in bank)
    assert client.get('/api/mcq/000').status_code==404
