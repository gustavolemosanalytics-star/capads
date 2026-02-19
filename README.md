# AdsPilot

Agente para criar e gerenciar campanhas no Meta Ads com inteligencia artificial.

## Stack

| Camada | Tech |
|--------|------|
| Backend | FastAPI, Python 3.12, async |
| ORM | SQLAlchemy 2.0 (async com asyncpg) |
| Migrations | Alembic |
| DB | PostgreSQL 16 (Railway) |
| Cache/Queue | Redis + Celery |
| AI | OpenAI API (gpt-4o / gpt-4o-mini) |
| Frontend | React 18 + TypeScript + Vite |
| UI | Tailwind CSS + shadcn/ui |
| State | Zustand + TanStack React Query |
| Deploy | Railway |

## Setup Local

1. Copiar `.env.example` para `.env` e preencher as variaveis:
   ```bash
   cp .env.example .env
   ```

2. Gerar chave de encriptacao:
   ```bash
   make genkey
   ```

3. Subir os servicos:
   ```bash
   make up
   ```

4. Rodar migrations:
   ```bash
   make migrate
   ```

5. Acessar:
   - Backend: http://localhost:8000/docs
   - Frontend: http://localhost:3000

## Comandos Uteis

```bash
make up              # Subir todos os servicos
make down            # Parar todos os servicos
make logs            # Ver logs de todos os servicos
make restart         # Reiniciar backend e worker
make migrate         # Rodar migrations
make makemigrations msg="descricao"  # Criar nova migration
make test            # Rodar testes
make shell           # Abrir shell Python no backend
```

## Deploy no Railway

O projeto esta configurado para deploy no Railway com os seguintes servicos:

- **PostgreSQL** (plugin) — ja provisionado
- **Redis** (plugin) — provisionar como servico
- **backend** — FastAPI, conecta no Postgres e Redis
- **worker** — Celery, mesma imagem do backend
- **frontend** — Vite build estatico servido com serve

### Variaveis no Railway

O Railway injeta `DATABASE_URL` automaticamente. Configurar manualmente:

```
REDIS_URL=${{Redis.REDIS_URL}}
SECRET_KEY=<valor-seguro>
ENCRYPTION_KEY=<gerar-com-fernet>
OPENAI_API_KEY=sk-...
META_APP_ID=...
META_APP_SECRET=...
META_REDIRECT_URI=https://<backend>.railway.app/api/v1/auth/meta/callback
FRONTEND_URL=https://<frontend>.railway.app
ALLOWED_ORIGINS=https://<frontend>.railway.app
```
