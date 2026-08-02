# FlowPilot AI Architecture

## System boundaries

FlowPilot is a monorepo with a stateless React client and a Django REST API. PostgreSQL stores transactional business data, Redis carries Celery messages/results, and uploaded documents live in Django storage. External integrations are isolated behind service modules so Stripe, OpenAI, Gemini, email and file storage can be replaced without changing the business models.

```text
React/Tailwind SPA
        |
        | HTTPS + JWT
        v
Django REST Framework + Swagger
   |        |          |
   |        |          +--> Stripe Checkout/Webhooks
   |        +-------------> OpenAI/Gemini adapter + RAG retrieval
   +----------------------> PostgreSQL
   |
   +--> Redis --> Celery worker --> email/document extraction
```

## Tenant isolation

Every business-owned table extends `TenantModel`, which adds a mandatory `company` foreign key. `TenantModelViewSet` always filters API querysets by `request.user.company` and assigns the company server-side during creation. Client-supplied company IDs are never accepted by tenant serializers. Object lookup therefore cannot retrieve a record belonging to another company.

Additional validation checks ensure related users, customers, tickets and tasks belong to the same company.

## Role matrix

| Capability | Owner | Admin | Manager | Employee |
|---|---:|---:|---:|---:|
| View company data | Yes | Yes | Yes | Yes |
| Edit company settings | Yes | Yes | No | No |
| Manage team members | Yes | Yes* | No | No |
| Create/edit CRM records | Yes | Yes | Yes | Read-only |
| Assign/delete tasks | Yes | Yes | Yes | No |
| Update assigned tasks | Yes | Yes | Yes | Yes |
| Create/update tickets | Yes | Yes | Yes | Yes |
| Delete tickets/documents | Yes | Yes | Yes | No |
| Manage billing | Yes | Yes | No | No |

`*` Admins cannot create another owner or admin; only an owner can assign the Admin role.

## Main Django apps

- `accounts`: email-based custom user, JWT onboarding and team management
- `companies`: company workspace profile
- `crm`: customers and sales leads
- `work`: tasks, dashboard aggregations and reports
- `support`: tickets and ticket conversations
- `documents`: uploads and asynchronous text extraction
- `audit`: tenant-scoped activity logs
- `billing`: plans, subscriptions, Checkout and webhook idempotency
- `assistant`: conversations, RAG context and provider adapters
- `common`: tenant base models, pagination, permissions and viewset behavior

## AI/RAG flow

1. A company member uploads a supported document.
2. Celery extracts text and marks the document ready.
3. The assistant tokenizes the question and scores only documents owned by the current company.
4. Relevant snippets and company dashboard metrics form the grounding context.
5. The configured OpenAI or Gemini provider generates an answer; demo mode provides a deterministic local response.
6. Conversation messages and document source references are stored inside the same tenant.

This demo uses lightweight keyword retrieval to stay self-contained. A production extension can replace it with PostgreSQL `pgvector`, a managed vector database, embeddings and chunk-level citations.

## Billing flow

The backend creates Stripe Checkout Sessions only for Owner/Admin users. Company and plan IDs are stored in Checkout and subscription metadata. Webhooks verify signatures, store each Stripe event ID once, and update the tenant subscription record idempotently.

## Deployment modes

- `docker-compose.yml`: development with source mounts and Vite hot reload
- `docker-compose.prod.yml`: Gunicorn backend, Celery, PostgreSQL, Redis and an Nginx-served frontend build
- Native development: SQLite fallback, local Django and Vite processes

For production, replace local media storage with S3-compatible storage and place both services behind HTTPS.
