import os, tempfile, pytest
from app import create_app
from app.extensions import db

@pytest.fixture
def client():
    fd,path=tempfile.mkstemp(); os.close(fd)
    app=create_app({'TESTING':True,'SQLALCHEMY_DATABASE_URI':f'sqlite:///{path}','SEED_DATABASE':True})
    with app.test_client() as c: yield c
    with app.app_context(): db.drop_all()
    os.unlink(path)

def test_seed_and_dashboard(client):
    r=client.get('/api/dashboard'); assert r.status_code==200
    d=r.get_json(); assert d['emails']>=20 and d['tickets']>=1
    assert len(client.get('/api/clients').get_json())==10

def test_no_ticket_without_approval(client):
    before=len(client.get('/api/tickets').get_json())
    email=next(x for x in client.get('/api/emails').get_json() if x['suggestion']['classification']=='ticket')
    assert len(client.get('/api/tickets').get_json())==before
    r=client.post(f"/api/emails/{email['id']}/approve")
    assert r.status_code in (200,201)
    assert len(client.get('/api/tickets').get_json())==before+1

def test_unknown_sender_flagged(client):
    r=client.post('/api/emails',json={'sender':'stranger@example.com','subject':'Need help','body':'Please send account details today'})
    assert r.status_code==201 and r.get_json()['suggestion']['classification']=='unknown_client'

def test_reject_email(client):
    email=client.get('/api/emails').get_json()[0]
    r=client.post(f"/api/emails/{email['id']}/reject"); assert r.status_code==200
    assert r.get_json()['status']=='rejected'
