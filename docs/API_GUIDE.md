# API Quick Guide

Base URL: `http://localhost:8000/api`

## Authentication

Register a company owner:

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H 'Content-Type: application/json' \
  -d '{
    "company_name": "Acme Labs",
    "first_name": "Nurooz",
    "last_name": "Amin",
    "email": "nurooz@acme.test",
    "password": "StrongPass123!"
  }'
```

Sign in:

```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"owner@flowpilot.local","password":"FlowPilot123!"}'
```

Use the returned access token:

```bash
export TOKEN='paste-access-token'
curl http://localhost:8000/api/dashboard/ \
  -H "Authorization: Bearer $TOKEN"
```

Refresh:

```bash
curl -X POST http://localhost:8000/api/auth/token/refresh/ \
  -H 'Content-Type: application/json' \
  -d '{"refresh":"paste-refresh-token"}'
```

## Common endpoints

| Endpoint | Purpose |
|---|---|
| `/auth/me/` | Current profile |
| `/companies/` | Current company settings |
| `/team/` | Team members |
| `/customers/` | Customer CRUD |
| `/leads/` | Lead pipeline CRUD |
| `/tasks/` | Task CRUD and progress |
| `/tickets/` | Support tickets |
| `/ticket-messages/` | Ticket replies/internal notes |
| `/documents/` | Upload and process documents |
| `/activity/` | Audit trail |
| `/dashboard/` | Company analytics |
| `/reports/csv/?resource=leads` | CSV export |
| `/reports/pdf/` | Executive PDF report |
| `/ai/chat/` | Grounded AI assistant |
| `/plans/` | Subscription plans |
| `/billing/checkout/` | Create Stripe Checkout Session |
| `/billing/webhook/` | Stripe webhook receiver |
| `/docs/` | Swagger UI |

List endpoints support pagination, `search`, filters and ordering where applicable. Swagger displays the complete generated schema.
