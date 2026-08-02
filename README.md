# FlowPilot AI 3.0

A multi-company business-management SaaS built with Django REST Framework, PostgreSQL, React, Tailwind CSS, Celery, Redis, Stripe and a company-grounded AI assistant.

## Version 3 interface improvements

- Professional SF Pro / Inter-compatible system typography with restrained font weights
- Full-screen light and dark themes, including navigation, tables, forms, modals and analytics surfaces
- Theme-aware sidebar: light in light mode and deep navy in dark mode
- Executive dashboard inspired by modern SaaS admin products
- Soft gradient metric cards, polished tooltips, mixed charts, donut charts and horizontal pipeline charts
- Portfolio-quality sample trend data scaled from the current workspace totals
- Responsive layouts for desktop, tablet and mobile
- Existing CRM, tasks, support, documents, billing and AI features remain included

## Start a fresh installation on macOS

Install and open Docker Desktop, then run:

```bash
cd ~/Downloads/Django_Projects_by_Nurooz
unzip FlowPilot-AI-SaaS-v3.zip
cd flowpilot-ai
chmod +x scripts/*.sh
./scripts/start_docker.sh
```

Open:

- Frontend: `http://localhost:5173`
- API: `http://localhost:8000/api/`
- Swagger: `http://localhost:8000/api/docs/`
- Django Admin: `http://localhost:8000/admin/`

Demo credentials:

```text
Email: owner@flowpilot.local
Password: FlowPilot123!
```

## Upgrade your existing FlowPilot installation without deleting data

Back up PostgreSQL first:

```bash
cd ~/Downloads/Django_Projects_by_Nurooz/flowpilot-ai
docker compose exec -T db pg_dump -U flowpilot -d flowpilot > flowpilot-before-v3.sql
```

Stop the current stack without deleting volumes:

```bash
docker compose down --remove-orphans
```

Extract this ZIP over the existing project:

```bash
cd ~/Downloads/Django_Projects_by_Nurooz
unzip -o FlowPilot-AI-SaaS-v3.zip
cd flowpilot-ai
chmod +x scripts/*.sh
./scripts/upgrade_existing.sh
```

Do **not** use `docker compose down -v` during an upgrade because `-v` deletes the PostgreSQL and Redis volumes.

After the rebuild, open `http://localhost:5173`. Use the sun/moon button in the top bar to switch the complete interface theme.

## Enable real OpenAI chat

Local mode answers questions using company metrics, tasks, leads, tickets and processed documents. To use an OpenAI model, edit `.env`:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Restart:

```bash
docker compose down
docker compose up --build
```

Never commit `.env` or API keys to GitHub.

## Useful commands

```bash
# Start
./scripts/start_docker.sh

# Stop without deleting data
docker compose down

# Rebuild after code changes
docker compose up --build

# Backend tests
docker compose exec backend pytest

# Frontend production build
docker compose exec frontend npm run build

# PostgreSQL shell
docker compose exec db psql -U flowpilot -d flowpilot
```
