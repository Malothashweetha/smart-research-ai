from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_api_root():
    response=client.get("/")
    assert response.status_code==200
def test_research_needs_login():
    response=client.get("/api/research")
    assert response.status_code==401
