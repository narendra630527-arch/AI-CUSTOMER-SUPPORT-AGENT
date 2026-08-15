# NovaCart Support Agent — Cloud Deployment Guide (Phase 7)

This document provides step-by-step production deployment instructions for **Render**, **Railway**, **Fly.io**, and **Docker / Self-Hosted Linux**.

---

## 🔑 Environment Variables Reference

| Variable | Description | Example / Default |
| :--- | :--- | :--- |
| `PORT` | Web server listening port | `8000` |
| `DATABASE_URL` | SQLAlchemy connection string | `postgresql://user:pass@ep-host.aws.neon.tech/novacart` |
| `USE_LLM_RESPONSES` | Feature flag enabling Anthropic Claude synthesis | `true` |
| `ANTHROPIC_API_KEY` | Anthropic Messages API Key | `sk-ant-api03-...` |
| `ANTHROPIC_MODEL` | Claude model identifier | `claude-3-7-sonnet-20250219` |
| `JWT_SECRET` | Cryptographic secret for signing operator JWTs | `a94f8b2c4e6d...` |
| `CORS_ORIGINS` | Permitted frontend origins | `https://chat.novacart.com,https://dashboard.novacart.com` |
| `RATE_LIMIT_PER_MINUTE` | Max requests per session on `/api/query` | `20` |
| `VITE_API_URL` | Frontend API destination URL | `https://api.novacart.com` |

---

## 🚀 1. Deploying on Render (render.yaml Blueprint)

Create a `render.yaml` or configure via the Render Dashboard:

### Backend Service (Web Service)
- **Runtime**: Python 3.11 / Docker
- **Build Command**: `pip install -r requirements.txt && python -m alembic upgrade head`
- **Start Command**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:$PORT`
- **Database**: Add a managed Render PostgreSQL database and attach `DATABASE_URL`.

### Frontends (Static Sites)
- **Chat Widget**:
  - Build Command: `cd frontend-chat && npm install && npm run build`
  - Publish Directory: `frontend-chat/dist`
  - Env Var: `VITE_API_URL=https://your-backend.onrender.com`
- **Agent Dashboard**:
  - Build Command: `cd frontend-dashboard && npm install && npm run build`
  - Publish Directory: `frontend-dashboard/dist`
  - Env Var: `VITE_API_URL=https://your-backend.onrender.com`

---

## 🚂 2. Deploying on Railway

1. **Deploy from GitHub Repo**:
   - Link your repository to Railway.
   - Railway will auto-detect the root `Dockerfile` and `docker-compose.yml`.
2. **Add PostgreSQL Plugin**:
   - In Railway canvas, click `New` -> `Database` -> `PostgreSQL`.
   - Railway injects `DATABASE_URL` directly into the backend service.
3. **Configure Environment Variables**:
   - Set `ANTHROPIC_API_KEY`, `USE_LLM_RESPONSES=true`, `JWT_SECRET`.

---

## 🪁 3. Deploying on Fly.io (fly.toml)

```toml
# fly.toml
app = "novacart-support-backend"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8000"
  USE_LLM_RESPONSES = "true"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = "stop"
  auto_start_machines = true
  min_machines_running = 1

[[vm]]
  memory = "1gb"
  cpu_kind = "shared"
  cpus = 1
```

Deploy commands:
```bash
fly launch
fly secrets set ANTHROPIC_API_KEY="sk-ant-..." JWT_SECRET="..."
fly deploy
```

---

## 🐳 4. Self-Hosted Linux Production (Gunicorn + Uvicorn Workers + Nginx)

On a Linux VPS (Ubuntu/Debian):
```bash
# Start backend under Gunicorn with 4 workers
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000
```
