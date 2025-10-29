import pytest
import sqlite3
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db.connection import get_db

# --- Setup banco em memória para testes ---


@pytest.fixture(scope="function")
def test_db():
    conn = sqlite3.connect(":memory:")
    yield conn
    conn.close()

# --- Mock de dependência do FastAPI ---


@pytest.fixture(autouse=True)
def override_db(test_db, monkeypatch):
    def _get_db():
        yield test_db
    monkeypatch.setattr("backend.app.db.connection.get_db", _get_db)

# --- Testes de funções de agregação SQL ---


def test_sql_aggregation_sum(test_db):
    cur = test_db.cursor()
    cur.execute("CREATE TABLE sales (amount INTEGER)")
    cur.executemany("INSERT INTO sales (amount) VALUES (?)",
                    [(10,), (20,), (30,)])
    cur.execute("SELECT SUM(amount) FROM sales")
    result = cur.fetchone()[0]
    assert result == 60


def test_sql_aggregation_avg(test_db):
    cur = test_db.cursor()
    cur.execute("CREATE TABLE sales (amount INTEGER)")
    cur.executemany("INSERT INTO sales (amount) VALUES (?)",
                    [(10,), (20,), (30,)])
    cur.execute("SELECT AVG(amount) FROM sales")
    result = cur.fetchone()[0]
    assert result == 20


# --- Testes dos endpoints /analytics ---
client = TestClient(app)


def test_analytics_endpoint_sum(monkeypatch):
    # Mock função de agregação se necessário
    response = client.get("/analytics/sum?table=sales&column=amount")
    assert response.status_code == 200
    assert "sum" in response.json()


def test_analytics_endpoint_avg(monkeypatch):
    response = client.get("/analytics/avg?table=sales&column=amount")
    assert response.status_code == 200
    assert "avg" in response.json()
