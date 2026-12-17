# Universal Bot

Personal AI automation platform. Phase 1 foundation.

## Current scope
- NestJS + TypeScript backend
- PostgreSQL with pgvector
- Redis service for readiness checks (queue worker not yet implemented)
- Docker Compose for local development
- Owner-only authentication (scrypt password hashing, JWT HS256)
- Liveness/readiness checks for PostgreSQL and Redis
- Initial database schema
- Vitest unit tests and GitHub Actions CI

## Channel interpretation
The system has three adapters:
1. Facebook Page events (for example, Page comments and page-level events where approved)
2. Facebook Messenger conversations
3. Instagram Direct conversations

Facebook Page and Messenger are related Meta products, but they are modeled as separate event/message capabilities. Instagram is a separate adapter. All adapters normalize events into the same internal conversation model.

## Requirements
- Node.js 22.22.3+ and npm (for running the backend outside Docker)
- Docker Engine / Docker Desktop with Docker Compose

## Local setup
Create the local environment file:

```bash
cp .env.example .env
```

Set unique values for `POSTGRES_PASSWORD`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` (at least 12 characters), and `JWT_SECRET` (at least 32 characters) in `.env` before starting the containers. Generate `POSTGRES_PASSWORD` and `JWT_SECRET` as hexadecimal strings (for example, `openssl rand -hex 32`) so they are safe in connection URLs. The example values are placeholders for local setup and must be replaced. The owner account is created automatically on first startup; later restarts do not overwrite its stored password. There is no public registration endpoint. Login failures are throttled per IP in the running API process; this in-memory limit resets on restart and is not a substitute for an edge-level rate limiter in a public deployment. When running the API directly on the host, update the password in `DATABASE_URL` to match `POSTGRES_PASSWORD`; URL-encode it if it contains reserved characters.

Start all services:

```bash
docker compose up --build
```

The Compose configuration overrides the API container's database and Redis hostnames to use the internal service names `postgres` and `redis`. The `.env` URLs retain `localhost` for running the API directly on the host.

To run the API process directly on the host while keeping PostgreSQL and Redis in Docker:

```bash
docker compose up -d postgres redis
npm ci
npm run start:dev
```

Liveness: `GET http://localhost:3000/api/v1/health`  
Readiness: `GET http://localhost:3000/api/v1/health/ready`  
Login: `POST http://localhost:3000/api/v1/auth/login` with JSON body `{"email":"owner@example.com","password":"your-password"}`. Use the returned bearer token for `GET /api/v1/auth/me`.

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
