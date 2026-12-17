# Universal Bot

Personal AI automation platform. Phase 1 foundation.

## Current scope
- NestJS + TypeScript backend
- PostgreSQL with pgvector
- Redis for queue/cache
- Docker Compose for local development
- Health endpoint and configuration validation
- Initial database schema

## Channel interpretation
The system has three adapters:
1. Facebook Page events (for example, Page comments and page-level events where approved)
2. Facebook Messenger conversations
3. Instagram Direct conversations

Facebook Page and Messenger are related Meta products, but they are modeled as separate event/message capabilities. Instagram is a separate adapter. All adapters normalize events into the same internal conversation model.

## Requirements
- Node.js 22.12+ and npm (for running the backend outside Docker)
- Docker Engine / Docker Desktop with Docker Compose

## Local setup
Create the local environment file:

```bash
cp .env.example .env
```

Set a non-default `POSTGRES_PASSWORD` in `.env` before starting the containers. The example value is for local development only. If the password contains URL-reserved characters, URL-encode it in `DATABASE_URL` when running the API directly on the host.

Start all services:

```bash
docker compose up --build
```

The Compose configuration overrides the API container's database and Redis hostnames to use the internal service names `postgres` and `redis`. The `.env` URLs retain `localhost` for running the API directly on the host.

Health check: `GET http://localhost:3000/api/v1/health`

Stop services:

```bash
docker compose down
```

To remove local database and Redis data as well:

```bash
docker compose down -v
```

## Environment
Never commit `.env`. Put real credentials in a secret manager or deployment environment. The `.env.example` contains placeholders only.

## Architecture decisions
- Channel adapters must not contain AI logic.
- All inbound events are normalized before reaching Conversation and AI modules.
- AI model providers are replaceable behind an internal provider interface.
- Rule-based workflows take precedence over model-generated actions.
- Tool execution must be permission-checked and audited.
- A model must never receive Meta access tokens or other secrets.
- Cross-platform identity linking requires explicit verification/consent; matching display names is insufficient.

## Phase 1 exit criteria
- Repository structure is established.
- API starts and passes the health check.
- PostgreSQL and Redis start through Compose.
- Initial schema can be applied successfully.
- Secrets are excluded from version control.

## Planned modules
`channels`, `conversations`, `ai`, `workflows`, `memory`, `tools`, `security`, `audit`.
