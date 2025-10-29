# Backend - SQLAlchemy + AsyncPG Implementation

Este documento explica como usar a nova implementação do backend com SQLAlchemy + AsyncPG.

## 🚀 Configuração

### Dependências Instaladas

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy[asyncio]==2.0.23
asyncpg==0.29.0
psycopg2-binary==2.9.9
pydantic[email]==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
```

### Estrutura do Banco de Dados

A conexão com banco está implementada em `app/db/connection.py` com:

- **SQLAlchemy Async Engine** com asyncpg
- **Session Maker** para criação de sessões
- **Pool de Conexões** configurável
- **Dependency Injection** para FastAPI

## 📋 Como Usar

### 1. Função `get_db()` - Injeção de Dependência

A função principal para injeção de dependência em endpoints FastAPI:

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.connection import get_db

@app.get("/endpoint")
async def my_endpoint(db: AsyncSession = Depends(get_db)):
    # Use a sessão do banco aqui
    result = await db.execute(text("SELECT * FROM stores"))
    return result.fetchall()
```

### 2. Características da Implementação

#### ✅ **Gerenciamento Automático de Transações**
- Commit automático ao final do endpoint (se não houver erro)
- Rollback automático em caso de exceção
- Fechamento automático da sessão

#### ✅ **Pool de Conexões Otimizado**
- Pool size: 10 conexões base
- Max overflow: 20 conexões extras
- Pool pre-ping: Testa conexões antes de usar
- Pool recycle: Recicla conexões a cada hora

#### ✅ **Configurações de Debug**
- Echo SQL: Mostra queries no log (modo debug)
- NullPool: Desabilita pool em debug para facilitar debugging

### 3. Exemplos de Uso

#### **Exemplo 1: Query SQL Raw**

```python
from sqlalchemy import text

@router.get("/stores/raw")
async def get_stores_raw(db: AsyncSession = Depends(get_db)):
    query = text("SELECT * FROM stores LIMIT 10")
    result = await db.execute(query)
    return [dict(row._mapping) for row in result.fetchall()]
```

#### **Exemplo 2: SQLAlchemy ORM**

```python
from sqlalchemy import select
from app.models.database_models import Store

@router.get("/stores/orm")
async def get_stores_orm(db: AsyncSession = Depends(get_db)):
    query = select(Store).limit(10)
    result = await db.execute(query)
    stores = result.scalars().all()
    return [{"id": s.id, "name": s.name} for s in stores]
```

#### **Exemplo 3: Repository Pattern**

```python
from app.models.database_models import StoreRepository

@router.get("/stores/repository")
async def get_stores_repo(db: AsyncSession = Depends(get_db)):
    repo = StoreRepository(db)
    stores = await repo.get_all(skip=0, limit=10)
    return stores
```

#### **Exemplo 4: Operações de Escrita**

```python
@router.post("/stores")
async def create_store(store_data: dict, db: AsyncSession = Depends(get_db)):
    new_store = Store(**store_data)
    db.add(new_store)
    await db.flush()  # Para obter o ID
    # Commit automático pela dependency
    return {"id": new_store.id, "message": "Created successfully"}
```

### 4. Funções Alternativas

#### **`get_db_read_only()`** - Sessão Somente Leitura

Para operações que não devem modificar dados:

```python
@router.get("/analytics")
async def get_analytics(db: AsyncSession = Depends(get_db_read_only)):
    # Esta sessão sempre faz rollback no final
    # Previne modificações acidentais
    result = await db.execute(select(Store))
    return result.scalars().all()
```

#### **`get_session()`** - Gerenciamento Manual

Para casos que precisam de controle manual da transação:

```python
async def complex_operation():
    async with get_session() as db:
        # Operações complexas aqui
        # Commit/rollback automático
        pass
```

### 5. Modelos SQLAlchemy

Os modelos estão em `app/models/database_models.py`:

```python
from app.models.database_models import Store, Sale, Product, Customer

# Todos os modelos incluem:
# - Mapped types para type hints
# - Relacionamentos configurados
# - Timestamps automáticos
# - Índices otimizados
```

### 6. Health Check Atualizado

O endpoint `/health/database` agora usa SQLAlchemy:

```python
@router.get("/health/database")
async def database_health_check(db: AsyncSession = Depends(get_db)):
    # Testa conexão com SQLAlchemy
    result = await db.execute(text("SELECT 1"))
    # Retorna info do pool de conexões
    return {"status": "healthy", "connection_info": "..."}
```

## 🔧 Configurações de Ambiente

### Variáveis Necessárias

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=nola_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres123
DEBUG=true
```

### URL de Conexão Gerada

A URL é construída automaticamente:

```python
# Para SQLAlchemy Async
postgresql+asyncpg://postgres:postgres123@localhost:5432/nola_db
```

## 📊 Vantagens da Nova Implementação

### **🚀 Performance**
- Pool de conexões otimizado
- Queries assíncronas não-bloqueantes
- Reutilização eficiente de conexões

### **🛡️ Segurança**
- Proteção contra SQL injection (ORM)
- Transações automáticas
- Rollback em caso de erro

### **🔧 Manutenibilidade**
- Type hints completos
- Modelos ORM organizados
- Repository pattern opcional
- Dependency injection limpa

### **📈 Escalabilidade**
- Pool dinâmico de conexões
- Conexões assíncronas
- Otimização automática

## ⚡ Migração de Código Existente

### Antes (AsyncPG Raw)

```python
async def get_stores():
    async with database.pool.acquire() as conn:
        result = await conn.fetch("SELECT * FROM stores")
        return [dict(row) for row in result]
```

### Depois (SQLAlchemy + Dependency)

```python
async def get_stores(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM stores"))
    return [dict(row._mapping) for row in result.fetchall()]
```

## 📝 Notas Importantes

1. **Sempre use `Depends(get_db)`** para endpoints FastAPI
2. **Session é automaticamente gerenciada** (commit/rollback/close)
3. **Use `text()` para SQL raw** ou modelos ORM
4. **Prefer Repository pattern** para operações complexas
5. **Use `get_db_read_only()`** para analytics e relatórios

## 🧪 Testando a Implementação

Execute o endpoint de teste:

```bash
curl http://localhost:8000/api/v1/health/database
```

Resposta esperada:

```json
{
  "status": "healthy",
  "timestamp": "2025-10-29T...",
  "connection_pool": {
    "available": true,
    "engine_info": {
      "pool_size": 10,
      "checked_in": 0,
      "checked_out": 0
    }
  },
  "database_info": {
    "version": "PostgreSQL 15...",
    "database": "nola_db",
    "user": "postgres"
  }
}
```

A implementação está completa e pronta para uso! 🎉