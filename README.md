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

## Product scope

Universal Bot operates Facebook Pages through Meta's official platform APIs. One primary Facebook account connects through OAuth and grants access to multiple Pages. Each Page is a separate operating scope with its own Page ID, Page access token, permissions, webhook subscription, conversations, content, comments, configuration, and audit history.

The selected scope covers Page Messenger conversations, Page post comments and supported moderation/reply actions, Page posts and supported publishing/management actions, plus administrative actions exposed by Meta APIs and granted to the connected account.

The Facebook profile used for OAuth is the connection identity, not a bot inbox. Personal-profile Messenger automation, Facebook password collection, scraping, and private APIs are out of scope. The product does not assume every action available in Facebook's user interface has a public API.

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
- Meta OAuth connection identity and Facebook Page are separate domain objects.
- Every Page-scoped record and operation carries a page_id and is authorized server-side.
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
`meta-auth`, `facebook-pages`, `page-webhooks`, `messenger`, `page-content`, `page-comments`, `conversations`, `ai`, `workflows`, `memory`, `tools`, `security`, `audit`.
