# Materialized Views Refresh Script

Este documento descreve o script `refresh_views.py` para atualização automática das materialized views do sistema de analytics.

## 📋 Visão Geral

O script `refresh_views.py` é uma ferramenta completa para:
- Atualizar materialized views manualmente ou automaticamente
- Agendar atualizações via cron job (Linux/Mac) ou Task Scheduler (Windows)
- Monitorar performance e gerar relatórios
- Gerenciar falhas e recuperação automática

## 🚀 Instalação e Configuração

### 1. Dependências

```bash
# Instalar dependências básicas
pip install psycopg2-binary

# Opcional: para melhor experiência com arquivos .env
pip install python-dotenv
```

### 2. Configuração do Ambiente

```bash
# Copiar arquivo de configuração
cp scripts/.env.example scripts/.env

# Editar configurações do banco de dados
nano scripts/.env
```

Variáveis de ambiente importantes:
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=nola_db
DB_USER=nola_user
DB_PASSWORD=nola_password
```

## 💻 Uso do Script

### Comandos Básicos

```bash
# Navegar para o diretório de scripts
cd scripts

# Refresh de todas as views
python refresh_views.py

# Verificar o que seria atualizado (dry run)
python refresh_views.py --dry-run

# Refresh de view específica
python refresh_views.py --view mv_sales_daily

# Usar função do banco (mais rápido)
python refresh_views.py --use-function

# Forçar refresh completo (mais lento, mais confiável)
python refresh_views.py --force-full

# Modo silencioso para cron jobs
python refresh_views.py --quiet

# Modo verboso com logs detalhados
python refresh_views.py --verbose

# Gerar relatório em arquivo JSON
python refresh_views.py --save-report
```

### Exemplos de Uso Combinado

```bash
# Produção: usar função do banco em modo silencioso
python refresh_views.py --use-function --quiet

# Manutenção: refresh completo com relatório
python refresh_views.py --force-full --save-report --verbose

# Debug: verificar status sem alterar dados
python refresh_views.py --dry-run --verbose

# Refresh específico para teste
python refresh_views.py --view mv_customer_summary --verbose
```

## ⏰ Agendamento Automático

### Linux/Mac - Cron Jobs

```bash
# Configurar cron job automaticamente
chmod +x scripts/setup_cron.sh
./scripts/setup_cron.sh

# Ou configurar manualmente
crontab -e

# Exemplos de agendamento:
# Refresh a cada hora
0 * * * * cd /path/to/project/scripts && python refresh_views.py --quiet --use-function

# Refresh diário às 2h com relatório
0 2 * * * cd /path/to/project/scripts && python refresh_views.py --quiet --save-report

# Refresh semanal completo (domingo às 3h)
0 3 * * 0 cd /path/to/project/scripts && python refresh_views.py --force-full --save-report
```

### Windows - Task Scheduler

```powershell
# Configurar agendamento automaticamente
.\scripts\setup_windows_task.ps1

# Ou criar tarefa manualmente no Task Scheduler (taskschd.msc)
```

## 📊 Monitoramento e Relatórios

### Output do Script

O script fornece informações detalhadas sobre:
- Status de conexão com o banco
- Progresso do refresh de cada view
- Tempo de execução
- Tamanho e número de registros das views
- Relatório final de sucesso/falha

### Exemplo de Output

```
🚀 Starting refresh of 2 view(s)...
✅ Database connection established
🔄 Refreshing mv_sales_daily (concurrent)...
📊 View info: 1.2 MB, 15,432 rows
✅ mv_sales_daily refreshed successfully in 2.34s
📈 Updated: 1.3 MB, 16,221 rows
🔄 Refreshing mv_customer_summary (concurrent)...
📊 View info: 456 kB, 2,180 rows
✅ mv_customer_summary refreshed successfully in 1.12s
📈 Updated: 461 kB, 2,195 rows

============================================================
📊 MATERIALIZED VIEWS REFRESH REPORT
============================================================
🕐 Start Time: 2025-10-29 14:30:15
🕐 End Time: 2025-10-29 14:30:19
⏱️ Total Duration: 3.89 seconds
✅ Successful: 2
❌ Failed: 0

✅ Successfully refreshed:
   • mv_sales_daily
   • mv_customer_summary
============================================================
```

### Relatórios em JSON

Com `--save-report`, o script gera arquivos JSON com métricas detalhadas:

```json
{
  "timestamp": "2025-10-29T14:30:19",
  "duration_seconds": 3.89,
  "views_refreshed": ["mv_sales_daily", "mv_customer_summary"],
  "views_failed": [],
  "success_rate": 1.0
}
```

## 🔧 Opções Avançadas

### Argumentos Disponíveis

| Argumento | Descrição | Exemplo |
|-----------|-----------|---------|
| `--view` | View específica para refresh | `--view mv_sales_daily` |
| `--dry-run` | Simular sem executar | `--dry-run` |
| `--force-full` | Forçar refresh não-concorrente | `--force-full` |
| `--use-function` | Usar função do banco | `--use-function` |
| `--quiet` | Modo silencioso | `--quiet` |
| `--verbose` | Logs detalhados | `--verbose` |
| `--save-report` | Salvar relatório JSON | `--save-report` |

### Estratégias de Refresh

1. **Concurrent Refresh (Padrão)**
   - Mais rápido
   - Não bloqueia consultas
   - Requer índices únicos nas views

2. **Full Refresh (--force-full)**
   - Mais lento
   - Bloqueia temporariamente as views
   - Mais confiável para problemas

3. **Function Refresh (--use-function)**
   - Usa `safe_refresh_analytics_views()`
   - Inclui tratamento de erro automático
   - Fallback de concurrent para full

## ⚠️ Tratamento de Erros

### Erros Comuns e Soluções

1. **Erro de Conexão**
   ```
   ❌ Failed to connect to database: connection refused
   ```
   - Verificar se PostgreSQL está rodando
   - Confirmar configurações de host/porta
   - Validar credenciais

2. **Concurrent Refresh Falhou**
   ```
   ⚠️ Concurrent refresh failed, trying full refresh...
   ```
   - Normal, script tenta full refresh automaticamente
   - Pode indicar mudanças no schema

3. **View Não Existe**
   ```
   ❌ Materialized view 'mv_sales_daily' does not exist
   ```
   - Executar `database/optimizations.sql` primeiro
   - Verificar nome da view

### Logs e Debug

```bash
# Debug completo
python refresh_views.py --verbose --dry-run

# Verificar views disponíveis no banco
psql -U nola_user -d nola_db -c "SELECT matviewname FROM pg_matviews WHERE schemaname = 'public';"

# Verificar última atualização
psql -U nola_user -d nola_db -c "SELECT * FROM v_materialized_view_stats;"
```

## 📈 Performance e Otimização

### Frequência Recomendada

| Ambiente | Frequência | Comando |
|----------|------------|---------|
| Desenvolvimento | Manual/Diário | `python refresh_views.py` |
| Teste | A cada 4-6 horas | `--use-function --quiet` |
| Produção (baixo volume) | A cada 1-2 horas | `--use-function --quiet` |
| Produção (alto volume) | A cada 30-60 min | `--use-function --quiet` |

### Impacto no Sistema

- **Concurrent Refresh**: Impacto mínimo, views permanecem disponíveis
- **Full Refresh**: Impacto moderado, views indisponíveis temporariamente
- **Horário Ideal**: Durante períodos de baixo uso (madrugada)

### Monitoramento Contínuo

```bash
# Script para monitorar atualizações
watch -n 30 "psql -U nola_user -d nola_db -c 'SELECT * FROM v_materialized_view_stats;'"

# Verificar uso de índices
psql -U nola_user -d nola_db -c "SELECT * FROM v_index_usage ORDER BY idx_scan DESC LIMIT 10;"
```

## 🐳 Uso com Docker

### Executar do Host

```bash
# Configurar conexão para container
export DB_HOST=localhost
export DB_PORT=5432

# Executar refresh
python scripts/refresh_views.py --use-function
```

### Executar Dentro do Container

```bash
# Copiar script para container
docker cp scripts/refresh_views.py nola-backend:/app/refresh_views.py

# Executar dentro do container
docker exec nola-backend python refresh_views.py --use-function

# Via docker-compose
docker-compose exec backend python /app/refresh_views.py --quiet
```

### Agendamento com Docker

```bash
# Cron job usando docker exec
0 * * * * docker exec nola-backend python /app/refresh_views.py --quiet --use-function
```

## 🛠️ Manutenção

### Verificações Regulares

1. **Logs de Cron/Task Scheduler**
   ```bash
   # Linux: verificar logs do cron
   grep CRON /var/log/syslog | grep refresh_views
   
   # Verificar logs do próprio script
   tail -f refresh_views.log
   ```

2. **Tamanho das Views**
   ```sql
   SELECT * FROM v_materialized_view_stats;
   ```

3. **Performance das Queries**
   ```sql
   -- Verificar planos de execução usando as views
   EXPLAIN ANALYZE SELECT * FROM mv_sales_daily WHERE sale_date >= CURRENT_DATE - INTERVAL '7 days';
   ```

### Atualizações do Script

- Manter o script atualizado com novas views
- Testar mudanças em ambiente de desenvolvimento
- Backup dos relatórios históricos antes de atualizações

## 📞 Suporte e Troubleshooting

### Comandos de Diagnóstico

```bash
# Verificar conectividade
python -c "import psycopg2; print('psycopg2 available')"

# Testar conexão básica
python refresh_views.py --dry-run --verbose

# Verificar views no banco
psql -U nola_user -d nola_db -c "\dm"
```

### Recuperação de Falhas

1. **Reset Completo das Views**
   ```sql
   -- Recriar views se necessário
   \i database/optimizations.sql
   ```

2. **Refresh Manual de Emergência**
   ```bash
   python refresh_views.py --force-full --verbose
   ```

3. **Verificar Integridade**
   ```sql
   SELECT safe_refresh_analytics_views();
   ```