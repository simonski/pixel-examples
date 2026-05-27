# Todo List Example

A simple todo list app with a Python/Flask backend, Postgres database, Redis sidecar, and Nginx frontend.

## Architecture

```
frontend (nginx:80) → backend (flask:5000) → db (postgres:5432)
                                     └────→ redis (redis:6379)
```

- **frontend** — Nginx serving a static HTML page, proxying `/api/*` to the backend
- **backend** — Python Flask REST API (CRUD for todos) plus a health endpoint that pings backing services
- **db** — PostgreSQL 17 with a `todos` table
- **redis** — Redis 7 used as an additional reachable backing service for status visibility

## Run standalone with pure Docker Compose

```bash
cd examples/todo
make up
open http://localhost:8080
```

This flow:

- builds the frontend and backend images locally
- tags them as `todo-frontend:latest` and `todo-backend:latest`
- starts the full four-container stack with Docker Compose

Useful commands:

```bash
make ps
make logs
make down
make clean
```

## Push tagged images

Override the image names with fully qualified registry references:

```bash
cd examples/todo
make build \
  FRONTEND_IMAGE=ghcr.io/your-user/todo-frontend:latest \
  BACKEND_IMAGE=ghcr.io/your-user/todo-backend:latest

make push \
  FRONTEND_IMAGE=ghcr.io/your-user/todo-frontend:latest \
  BACKEND_IMAGE=ghcr.io/your-user/todo-backend:latest
```

