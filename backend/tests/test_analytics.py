from app.db.connection import database
import app.db.connection
import pytest
import sqlite3
from fastapi.testclient import TestClient
from app.main import app
from app.db.connection import get_db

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
    monkeypatch.setattr("app.db.connection.get_db", _get_db)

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


@pytest.fixture(scope="session", autouse=True)
def initialize_db(request):
    import asyncio
    import subprocess
    # Usar o engine inicializado pelo database
    from app.models import database_models
    loop = asyncio.get_event_loop()
    loop.run_until_complete(database.connect())
    # Criar tabelas

    async def create_all():
        async with database.engine.begin() as conn:
            await conn.run_sync(database_models.Base.metadata.create_all)
    loop.run_until_complete(create_all())
    # Popular banco
    result = subprocess.run([
        "python",
        "c:/Dev/projeto-nola-god-level-2/scripts/generate_data.py",
        "--db-url",
        "postgresql://nola_user:nola_pass@localhost:5432/nola_db",
        "--stores", "5",
        "--products", "10",
        "--items", "10",
        "--customers", "20",
        "--months", "1"
    ], capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        print("\n[Data Generator Error - STDOUT]\n", result.stdout)
        print("\n[Data Generator Error - STDERR]\n", result.stderr)
        raise RuntimeError(
            f"Data generator failed with exit code {result.returncode}")

    def teardown():
        loop.run_until_complete(database.disconnect())
    request.addfinalizer(teardown)


client = TestClient(app)


def test_analytics_top_products():
    response = client.get("/api/v1/analytics/top-products?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
    assert len(data["data"]) <= 5
