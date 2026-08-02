<div align="center">

# FlowPilot AI

### One intelligent workspace for running modern business operations

FlowPilot AI is a multi-tenant SaaS platform that helps companies manage customers, leads, employees, tasks, documents, support requests, subscriptions, analytics, and AI-assisted business questions from one secure workspace.

[![FlowPilot CI](https://github.com/Nurooz-Amin/FlowPilot-AI-SaaS/actions/workflows/ci.yml/badge.svg)](https://github.com/Nurooz-Amin/FlowPilot-AI-SaaS/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f172a.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20.svg?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg?logo=react&logoColor=111827)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)

</div>

---

## The problem

Small and growing companies often run their operations through disconnected tools:

- Customer information lives in spreadsheets.
- Leads are tracked in chat messages or personal notes.
- Tasks are assigned without clear ownership or progress visibility.
- Support requests are mixed with ordinary email conversations.
- Important documents are stored without searchable business context.
- Managers cannot see reliable operational metrics in one place.
- Generic AI tools do not understand the company's private data.
- SaaS products must keep every company's records strictly separated.

This creates duplicated work, missed follow-ups, unclear accountability, weak reporting, and security risks.

## The solution

**FlowPilot AI brings these workflows into one company-scoped platform.**

Each company receives an isolated workspace where authorized users can manage daily operations, monitor performance, process documents, and ask an AI assistant questions grounded in their own business data.

| Business problem | FlowPilot AI solution |
|---|---|
| Customer and lead data is scattered | Central CRM with customers, leads, pipeline values, status, and probability |
| Teams lack ownership and visibility | Role-based task assignment, priorities, due dates, progress, and status tracking |
| Support requests are hard to organize | Structured ticket management with ownership, priority, customer links, and workflow status |
| Documents are difficult to search and reuse | Upload, background processing, preview, download, reprocessing, and AI-assisted retrieval |
| Managers cannot see the full picture | Executive dashboard with operational metrics, trends, pipeline, task health, and team insights |
| Generic AI lacks company context | Conversational assistant grounded in company metrics, tasks, tickets, leads, and processed documents |
| Multiple businesses share one SaaS application | Tenant-aware querysets and company-scoped records prevent cross-company data access |
| Subscription handling is manual | Stripe plans, checkout sessions, subscriptions, and verified webhook processing |
| Repetitive work blocks API requests | Celery and Redis handle background email and document-processing jobs |
| Changes are difficult to trace | Activity and audit logs record important business actions |

---

## How FlowPilot AI works

```mermaid
flowchart LR
    A[Company signs up] --> B[Secure company workspace]
    B --> C[Invite team and assign roles]
    C --> D[Manage CRM, tasks, tickets and documents]
    D --> E[Background jobs process files and notifications]
    E --> F[Dashboard summarizes operations]
    F --> G[AI assistant answers company-grounded questions]
```

### Example workflow

1. A company owner creates a workspace.
2. Admins add employees and assign Owner, Admin, Manager, or Employee roles.
3. Sales teams manage customers and leads.
4. Managers assign work and monitor progress.
5. Support teams organize customer requests as tickets.
6. Employees upload business documents for processing.
7. The dashboard turns operational data into readable analytics.
8. The AI assistant answers questions such as:

```text
Which high-priority tasks are overdue?
How much value is currently in our lead pipeline?
Summarize the uploaded client proposal.
Which support tickets need immediate attention?
```

---

## Core capabilities

### Multi-tenant SaaS

- Shared application with company-scoped data isolation
- Tenant-aware API querysets
- Company ownership on business records
- Separate business visibility for every organization

### Authentication and access control

- JWT access and refresh tokens
- Owner, Admin, Manager, and Employee roles
- Permission-aware API operations
- Django Admin for controlled data management

### CRM and operations

- Customer management
- Lead pipeline tracking
- Task assignment and progress monitoring
- Due dates, priorities, statuses, and ownership
- Support ticket workflows
- Activity and audit history

### Documents and AI

- Drag-and-drop document upload
- Background text extraction
- Processing status feedback
- Preview, download, reprocess, and delete actions
- Company-scoped document retrieval
- Conversation history
- Markdown-formatted AI responses
- OpenAI, Gemini, and built-in demonstration modes

### Analytics and reporting

- Executive dashboard
- Revenue and activity trends
- Customer acquisition analytics
- Lead pipeline visualization
- Task health indicators
- Team productivity insights
- CSV and PDF report exports

### Billing and background processing

- Stripe plans and checkout
- Subscription records
- Signature-verified Stripe webhooks
- Celery workers
- Redis message broker
- Background email notifications

---

## Product interface

FlowPilot AI uses a modern SaaS dashboard designed for professional business use:

- Responsive desktop, tablet, and mobile layouts
- Professional Inter and system-based typography
- Restrained font weights for better readability
- Complete light and dark themes
- Theme-aware sidebar, cards, tables, forms, dialogs, and charts
- Gradient metric cards and interactive analytics
- Searchable business tables
- Reusable create, edit, and delete workflows
- GPT-style assistant experience with conversation history and document references

---

## System architecture

```mermaid
flowchart LR
    U[User] --> F[React + Tailwind Frontend]
    F -->|JWT / REST| B[Django REST API]
    B --> P[(PostgreSQL)]
    B --> R[(Redis)]
    R --> C[Celery Worker]
    C --> P
    C --> N[Email Notifications]
    C --> X[Document Processing]
    B --> S[Stripe]
    B --> A[AI Service Layer]
    A --> O[OpenAI]
    A --> G[Gemini]
    A --> L[Local Demo Assistant]
```

### Tenant isolation approach

FlowPilot AI uses a shared-database multi-tenant architecture. Business records belong to a company, and API querysets are filtered using the authenticated user's company. Role permissions add a second security layer for sensitive operations such as team management, documents, and billing.

This project demonstrates tenant-aware application design, but production deployments should still add organization-specific security reviews, rate limiting, monitoring, encrypted storage, and infrastructure hardening.

---

## Technology stack

### Backend

- Python 3.12
- Django 5.2
- Django REST Framework
- Simple JWT
- PostgreSQL 17
- Celery
- Redis
- Stripe
- OpenAI and Google Gemini integrations
- drf-spectacular
- ReportLab
- PyPDF
- Gunicorn

### Frontend

- React 18
- Vite
- Tailwind CSS
- React Router
- Axios
- Recharts
- Lucide React

### DevOps and testing

- Docker and Docker Compose
- Pytest and pytest-django
- GitHub Actions
- Nginx production frontend image
- Swagger/OpenAPI
- Postman collection

---

## Project structure

```text
FlowPilot-AI-SaaS/
├── .github/workflows/       # GitHub Actions CI
├── backend/
│   ├── apps/
│   │   ├── accounts/        # Users, authentication and roles
│   │   ├── companies/       # Company and tenant data
│   │   ├── crm/             # Customers and leads
│   │   ├── work/            # Tasks, reports and notifications
│   │   ├── support/         # Support tickets
│   │   ├── documents/       # Uploads and text extraction
│   │   ├── assistant/       # AI conversations and retrieval
│   │   ├── billing/         # Plans, subscriptions and Stripe
│   │   ├── audit/           # Activity logs
│   │   └── common/          # Shared models, permissions and viewsets
│   ├── config/              # Django settings and routing
│   ├── tests/               # Backend test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/components/      # Reusable UI components
│   ├── src/context/         # Authentication and theme state
│   ├── src/pages/           # Dashboard and business modules
│   ├── Dockerfile
│   ├── Dockerfile.prod
│   └── package.json
├── docs/                    # Architecture, API guide and Postman collection
├── scripts/                 # Start, reset and upgrade helpers
├── docker-compose.yml       # Local development stack
├── docker-compose.prod.yml  # Production-oriented stack
├── .env.example
└── README.md
```

---

## Quick start

### Prerequisites

- Git
- Docker Desktop with Docker Compose

### 1. Clone the repository

Using SSH:

```bash
git clone git@github.com:Nurooz-Amin/FlowPilot-AI-SaaS.git
cd FlowPilot-AI-SaaS
```

Using HTTPS:

```bash
git clone https://github.com/Nurooz-Amin/FlowPilot-AI-SaaS.git
cd FlowPilot-AI-SaaS
```

### 2. Create the environment file

```bash
cp .env.example .env
```

The example values are suitable for local demonstration. Replace all default secrets before deployment.

### 3. Start the platform

```bash
chmod +x scripts/*.sh
./scripts/start_docker.sh
```

The startup flow builds the services, waits for PostgreSQL and Redis, applies migrations, collects static files, and creates demonstration data when required.

### 4. Open the services

| Service | URL |
|---|---|
| Frontend | `http://localhost:5173` |
| REST API | `http://localhost:8000/api/` |
| Swagger UI | `http://localhost:8000/api/docs/` |
| Django Admin | `http://localhost:8000/admin/` |

### Demo account

```text
Email: owner@flowpilot.local
Password: FlowPilot123!
```

These credentials are intended only for local development.

---

## AI assistant configuration

FlowPilot supports three assistant modes:

| Mode | Purpose |
|---|---|
| `demo` | Uses built-in company summaries without an external API key |
| `openai` | Uses the configured OpenAI model |
| `gemini` | Uses the configured Google Gemini model |

### Enable OpenAI

Update `.env`:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=your_supported_model
```

### Enable Gemini

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_supported_model
```

Restart after changing the provider:

```bash
docker compose down
docker compose up --build
```

Never commit `.env`, API keys, Stripe secrets, or database backups.

---

## Stripe configuration

Add Stripe values to `.env`:

```env
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=
STRIPE_SUCCESS_URL=http://localhost:5173/settings?billing=success
STRIPE_CANCEL_URL=http://localhost:5173/settings?billing=cancelled
```

Only authorized roles can start billing operations. Stripe webhook signatures are verified before subscription records are updated.

---

## Useful commands

### Application lifecycle

```bash
# Start and rebuild
docker compose up --build

# Start in the background
docker compose up -d --build

# View running services
docker compose ps

# Follow logs
docker compose logs -f

# Stop without deleting data
docker compose down
```

Do not use `docker compose down -v` unless you intentionally want to delete PostgreSQL, Redis, and uploaded media volumes.

### Backend

```bash
# Django system check
docker compose run --rm backend python manage.py check

# Apply migrations
docker compose run --rm backend python manage.py migrate

# Run tests
docker compose run --rm backend pytest

# Create an administrator
docker compose run --rm backend python manage.py createsuperuser

# Open Django shell
docker compose exec backend python manage.py shell
```

### Frontend

```bash
docker compose run --rm frontend npm run build
```

### PostgreSQL

```bash
# Open database shell
docker compose exec db psql -U flowpilot -d flowpilot

# Create a backup
docker compose exec -T db pg_dump -U flowpilot -d flowpilot > flowpilot-backup.sql

# Restore a backup
docker compose exec -T db psql -U flowpilot -d flowpilot < flowpilot-backup.sql
```

---

## Testing and CI/CD

GitHub Actions runs backend and frontend checks on pushes and pull requests.

### Backend pipeline

- Install Python dependencies
- Compile Python files
- Run Django and Pytest checks
- Validate tenant-aware business behavior

### Frontend pipeline

- Install Node dependencies
- Build the Vite production bundle

Run the main checks locally before pushing:

```bash
docker compose run --rm backend pytest
docker compose run --rm frontend npm run build
```

---

## What this project demonstrates

FlowPilot AI was built as a portfolio project to demonstrate experience with:

- Designing REST APIs with Django REST Framework
- Building shared-database multi-tenant systems
- Implementing JWT authentication and role-based permissions
- Modelling CRM, task, document, support, billing, and audit workflows
- Integrating React applications with protected APIs
- Running PostgreSQL, Redis, Celery, Django, and React with Docker Compose
- Processing background jobs outside the request-response cycle
- Integrating Stripe checkout and webhooks
- Building company-grounded AI service boundaries
- Writing automated backend tests
- Running CI workflows with GitHub Actions
- Creating responsive, theme-aware SaaS interfaces

---

## Current limitations and next steps

FlowPilot AI is a portfolio and learning project rather than a certified production platform.

Planned improvements include:

- Vector embeddings and a dedicated vector database
- Real-time notifications
- Granular custom permissions
- Organization invitations and email verification
- Scheduled reports
- Cloud object storage
- Extended Stripe lifecycle handling
- Observability, rate limiting, and production monitoring
- Kubernetes deployment templates

---

## License

Distributed under the [MIT License](LICENSE).

## Author

**Nurooz Amin**  
Python and Django developer focused on backend engineering, AI-powered applications, REST APIs, SaaS platforms, and DevOps workflows.

- GitHub: [Nurooz-Amin](https://github.com/Nurooz-Amin)

---

<div align="center">
Built to solve fragmented business operations through one secure, AI-assisted SaaS workspace.
</div>
