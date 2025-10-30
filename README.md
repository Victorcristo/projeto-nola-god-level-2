# Projeto Nola God Level 2

Este projeto é uma aplicação full-stack com backend em FastAPI, frontend em React e banco de dados PostgreSQL.

## Pré-requisitos

- Docker e Docker Compose instalados
- Python 3.8+ (para execução de scripts)
- Git

## Estrutura do Projeto

```
projeto-nola-god-level-2/
├── backend/                # API FastAPI
│   ├── app/
│   │   ├── main.py        # Aplicação principal
│   │   ├── api/
│   │   │   └── routes/    # Endpoints da API
│   │   │       ├── health.py
│   │   │       ├── stores.py
│   │   │       ├── sales.py
│   │   │       ├── products.py
│   │   │       └── customers.py
│   │   ├── core/
│   │   │   └── config.py  # Configurações
│   │   ├── db/
│   │   │   └── connection.py  # Conexão com banco
│   │   └── models/        # Modelos Pydantic
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/              # Aplicação React
├── database/              # Scripts e esquemas do banco
│   └── database-schema.sql
├── scripts/               # Scripts utilitários
│   └── generate_data.py
├── docker-compose.yml     # Configuração dos serviços
├── requirements.txt       # Dependências para scripts
└── README.md
```

## Instruções para Execução Local

### 1. Clone o Repositório

```bash
git clone <url-do-repositorio>
cd projeto-nola-god-level-2
```

### 2. Configuração com Docker Compose

O projeto utiliza Docker Compose para orquestrar os seguintes serviços:
- **postgres**: Banco de dados PostgreSQL
- **backend**: API FastAPI
- **frontend**: Aplicação React

#### Subir os Serviços

```bash
# Subir todos os serviços
docker-compose up -d

# Ou subir com logs visíveis
docker-compose up
```

#### Verificar Status dos Serviços

```bash
docker-compose ps
```

### 3. Configuração do Banco de Dados

#### 3.1 Aplicar o Schema do Banco

Após os serviços estarem rodando, aplique o schema do banco de dados:

```bash
# Copiar o arquivo SQL para o container do PostgreSQL
docker cp database/database-schema.sql nola-postgres:/database-schema.sql

# Executar o script SQL
docker exec -it nola-postgres psql -U postgres -d nola_db -f /database-schema.sql
```

Ou alternativamente:

```bash
# Conectar ao PostgreSQL e executar o script
docker exec -i nola-postgres psql -U postgres -d nola_db < database/database-schema.sql
```

#### 3.2 Popular a Base de Dados

Execute o script para gerar dados de teste com os parâmetros desejados:

```bash
# Instalar dependências Python
pip install -r requirements.txt

# Copiar arquivo de ambiente (ajustar conforme necessário)
cp .env.example .env

# Gerar 500.000 registros (conforme solicitado)
python scripts/generate_data.py --rows 500000 --months 12 --stores 5 --channels 5

# Outros exemplos:
# Gerar 100.000 registros para 6 meses
python scripts/generate_data.py --rows 100000 --months 6 --stores 3 --channels 3

# Gerar 1 milhão de registros para 24 meses
python scripts/generate_data.py --rows 1000000 --months 24 --stores 10 --channels 8
```

**Parâmetros disponíveis:**
- `--rows`: Número de vendas a gerar (padrão: 100.000)
- `--months`: Meses de histórico a partir de hoje (padrão: 12)
- `--stores`: Número de lojas a gerar (padrão: 5)
- `--channels`: Número de canais de venda a gerar (padrão: 5)

#### 3.3 Aplicar Otimizações de Performance

Para melhorar a performance das queries de analytics, aplique os índices e materialized views:

```bash
# Via PowerShell (Windows)
cd database
.\apply-optimizations.ps1

# Via Bash (Linux/Mac)
cd database
chmod +x apply-optimizations.sh
./apply-optimizations.sh

# Ou manualmente via Docker
docker cp database/optimizations.sql nola-postgres:/optimizations.sql
docker exec -it nola-postgres psql -U postgres -d nola_db -f /optimizations.sql
```

**Otimizações Incluídas:**
- `sales_date_idx` - Índice para consultas por data
- `sales_channel_idx` - Índice para análises por canal  
- `sales_store_idx` - Índice para análises por loja
- `mv_sales_daily` - Materialized view com agregações diárias
- `mv_customer_summary` - Materialized view de resumo de clientes
- Índices compostos para patterns comuns de consulta

**Atualizar Materialized Views:**
```sql
-- Execute periodicamente para manter dados atualizados
SELECT safe_refresh_analytics_views();
```

### 4. Acessar a Aplicação

Após todos os serviços estarem rodando:

- **Frontend (React)**: http://localhost:5173
- **Backend (FastAPI)**: http://localhost:8000
- **Documentação da API**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432

### 5. Comandos Úteis

#### Backend (FastAPI)

```bash
# Executar backend localmente (sem Docker)
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Logs do backend via Docker
docker-compose logs -f backend

# Restart do serviço backend
docker-compose restart backend
```

**Endpoints Disponíveis:**
- `GET /api/v1/health` - Health check do sistema
- `GET /api/v1/health/database` - Health check do banco
- `GET /api/v1/stores` - Listar lojas
- `GET /api/v1/sales` - Listar vendas
- `GET /api/v1/sales/analytics/summary` - Analytics de vendas
- `GET /api/v1/products` - Listar produtos
- `GET /api/v1/customers` - Listar clientes

**Endpoints de Analytics Avançados:**
- `GET /api/v1/analytics/top-products` - Top produtos por receita 🆕
- `GET /api/v1/analytics/delivery-time` - Tempo médio de entrega por região 🆕
- `GET /api/v1/analytics/inactive-customers` - Clientes inativos com potencial 🆕  
- `GET /api/v1/analytics/sales-trends` - Tendências de vendas com comparação 🆕

#### Frontend (React)

```bash
# Executar frontend localmente (sem Docker)
cd frontend
npm install
npm run dev

# Logs do frontend via Docker
docker-compose logs -f frontend

# Restart do serviço frontend
docker-compose restart frontend
```

#### PostgreSQL

```bash
# Conectar ao banco via linha de comando
docker exec -it nola-postgres psql -U postgres -d nola_db

# Backup do banco
docker exec nola-postgres pg_dump -U postgres nola_db > backup.sql

# Restore do banco
docker exec -i nola-postgres psql -U postgres -d nola_db < backup.sql
```

#### Materialized Views - Atualização Automática

O sistema inclui materialized views para otimizar queries de analytics. Para mantê-las atualizadas:

```bash
# Teste inicial do sistema de refresh
cd scripts
python test_refresh.py

# Atualização manual das views
python refresh_views.py

# Ver status atual das views (dry run)
python refresh_views.py --dry-run

# Configurar agendamento automático (Linux/Mac)
chmod +x setup_cron.sh
./setup_cron.sh

# Configurar agendamento automático (Windows)
.\setup_windows_task.ps1

# Exemplos de uso avançado:
# Refresh usando função do banco (mais rápido)
python refresh_views.py --use-function --quiet

# Refresh com relatório detalhado
python refresh_views.py --save-report --verbose

# Refresh forçado (para manutenção)
python refresh_views.py --force-full
```

**Frequências Recomendadas:**
- **Desenvolvimento**: Manual ou diário
- **Produção**: A cada 1-2 horas
- **Manutenção**: Refresh completo semanal

Consulte `scripts/REFRESH_GUIDE.md` para documentação completa.

### 6. Parar os Serviços

```bash
# Parar todos os serviços
docker-compose down

# Parar e remover volumes (dados serão perdidos)
docker-compose down -v

# Parar e remover imagens
docker-compose down --rmi all
```

## Configuração de Ambiente

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
# Database
POSTGRES_DB=nola_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres123
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Backend
BACKEND_PORT=8000
DATABASE_URL=postgresql://postgres:postgres123@db:5432/nola_db
DEBUG=true

# Frontend
VITE_API_URL=http://localhost:8000
VITE_APP_TITLE=Nola God Level 2
NODE_ENV=development
```

### docker-compose.yml

O arquivo `docker-compose.yml` contém a configuração dos serviços:

- **db**: PostgreSQL 15 com volume persistente
- **backend**: FastAPI + Uvicorn na porta 8000  
- **frontend**: React + Vite na porta 5173
- **Network**: Rede compartilhada `nola-network`

O arquivo já está criado na raiz do projeto com todas as configurações necessárias.

## Troubleshooting

### Problemas Comuns

1. **Porta já em uso**: Verifique se as portas 5173, 8000 ou 5432 não estão sendo usadas por outros serviços
2. **Erro de conexão com banco**: Aguarde alguns segundos para o PostgreSQL inicializar completamente
3. **Dependências não instaladas**: Execute `docker-compose build --no-cache` para rebuildar as imagens

### Logs e Debug

```bash
# Ver logs de todos os serviços
docker-compose logs

# Ver logs de um serviço específico
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres

# Seguir logs em tempo real
docker-compose logs -f
```

### Limpeza de Cache Docker

```bash
# Limpar containers parados
docker container prune

# Limpar imagens não utilizadas
docker image prune

# Limpar volumes não utilizados
docker volume prune

# Limpeza completa
docker system prune -a
```

## Desenvolvimento

### Estrutura de Desenvolvimento

- **Backend**: FastAPI com hot-reload habilitado
- **Frontend**: React com hot-reload habilitado
- **Database**: PostgreSQL com persistência de dados

### Scripts Disponíveis

- `generate_data.py`: Gera dados de teste realísticos para o banco
  - Suporte a parâmetros: `--rows`, `--months`, `--stores`, `--channels`
  - Gera lojas, canais de venda, produtos, clientes e vendas
  - Dados consistentes com o schema do banco
- `database-schema.sql`: Schema completo do banco de dados com triggers e índices

## Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

# Exemplo de arquivo .env para produção
# Salve este arquivo como backend/.env

PROJECT_NAME=Nola God Level 2 API
VERSION=1.0.0
DESCRIPTION=Sales Management System API
HOST=0.0.0.0
PORT=8000
DEBUG=False
POSTGRES_HOST=db-prod
POSTGRES_PORT=5432
POSTGRES_DB=nola_db
POSTGRES_USER=nola_user
POSTGRES_PASSWORD=senha_forte
SECRET_KEY=uma-chave-super-secreta-e-unica
ALLOWED_HOSTS=restaurante-maria.com.br,dashboard.nola.com
ALLOWED_ORIGINS=https://restaurante-maria.com.br,https://dashboard.nola.com

# Recomendações:
# - Nunca compartilhe este arquivo publicamente
# - Gere uma SECRET_KEY única para cada ambiente
# - Ajuste ALLOWED_HOSTS e ALLOWED_ORIGINS conforme seu domínio
# - DEBUG deve ser False em produção

---

## Como usar
1. Copie este conteúdo para um arquivo chamado `.env` dentro da pasta `backend`.
2. Reinicie o backend para carregar as variáveis.
3. Consulte o arquivo `backend/app/core/config.py` para ver como as variáveis são usadas.