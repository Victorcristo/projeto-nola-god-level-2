# Instruções de Deploy (Render/Railway)

## Render
1. Crie dois serviços Web:
   - **backend**: conecte ao repositório, escolha Python, configure build e start command (`uvicorn app.main:app --host 0.0.0.0 --port 8000`).
   - **frontend**: conecte ao repositório, escolha Node, configure build (`npm ci && npm run build`) e start (`serve -s dist` ou use Dockerfile).
2. Adicione serviço Postgres pelo painel Render.
3. Configure variáveis de ambiente em cada serviço conforme `.env`.
4. Ajuste URLs do frontend para apontar para o backend Render.

## Railway
1. Crie projeto e adicione repositório.
2. Adicione plugin **Postgres**.
3. Crie dois serviços:
   - **backend**: configure build e start (`uvicorn app.main:app --host 0.0.0.0 --port 8000`).
   - **frontend**: configure build (`npm ci && npm run build`) e start (`serve -s dist` ou use Dockerfile).
4. Configure variáveis de ambiente conforme `.env`.
5. Ajuste URLs do frontend para backend Railway.

## Docker Compose
Para produção local ou VPS:
```bash
docker-compose -f docker-compose.prod.yml up --build
```
