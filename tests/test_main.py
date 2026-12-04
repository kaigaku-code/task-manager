from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_read_root():
    """Тест проверяет, что приложение запускается"""
    response = client.get("/")
    # FastAPI вернёт 404, если нет роута на /, но приложение работает
    assert response.status_code in [200, 404]


def test_docs_available():
    """Тест проверяет доступность Swagger документации"""
    response = client.get("/docs")
    assert response.status_code == 200