# ExportPlus — Project Architecture

## 1. High-Level Overview

**ExportPlus (Global Buyer Intelligence & Export Management System)** is a full-stack SaaS-style Business Intelligence application combining international buyer discovery (API-based and manual research), email syntax verification, personalized outreach tracking, and Pandas-powered reporting/export workflows.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    React.js + Vite + Tailwind CSS                       │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────────┐  │
│  │  Dashboard   │ │Buyer Manager │ │API & Manual  │ │Email, Outreach │  │
│  │  (Recharts)  │ │   (CRUD)     │ │  Discovery   │ │  & Reports     │  │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └────────┬───────┘  │
└─────────┼────────────────┼────────────────┼──────────────────┼──────────┘
          │                │  REST / JSON   │  (Vite /api proxy)
          ▼                ▼                ▼                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       Python FastAPI Backend                            │
│  • main.py      — REST endpoints, CORS, validation, streaming exports   │
│  • schemas.py   — Pydantic v2 request/response contracts                │
│  • services.py  — Pandas analytics, openpyxl exports, dedupe & email    │
│  • seed.py      — Clearly labeled DEMO DATA initializer (.example)      │
│  • models.py    — SQLAlchemy ORM schema (5 normalized tables)           │
└─────────────────────────────────┬───────────────────────────────────────┘
                                  │ SQLAlchemy 2.0 ORM
                                  ▼
              ┌───────────────────────────────────────┐
              │  SQLite (default: exportplus.db)      │
              │  MySQL-compatible via DATABASE_URL    │
              │  (mysql+pymysql://user:pass@host/db)  │
              └───────────────────────────────────────┘
```

## 2. Database Schema (SQLAlchemy ORM)

All tables are defined in [models.py](file:///Users/akhileshmac/ExportPulse/backend/models.py) using dialect-agnostic SQLAlchemy column types so switching from SQLite to MySQL requires only setting `DATABASE_URL` in `.env`.

| Table | Purpose | Key Columns |
| --- | --- | --- |
| `buyers` | Core international buyer directory | `company_name`, `contact_person`, `country`, `city`, `product_category`, `business_website`, `email`, `phone`, `linkedin_url`, `discovery_source`, `email_verification_status`, `outreach_status`, `follow_up_date`, `is_demo` |
| `api_connections` | External discovery API provider configs | `provider_name`, `category`, `base_url`, `env_key_name`, `api_key_preview`, `status` (`Demo Mode`), `last_checked` |
| `api_import_logs` | Audit trail for API import jobs | `provider_name`, `query_product`, `query_country`, `mode`, `fetched_count`, `imported_count`, `duplicate_count`, `invalid_count` |
| `email_templates` | Reusable outreach templates | `name`, `category`, `subject`, `body`, `is_demo` (supports `{{merge_tags}}`) |
| `outreach_logs` | Historical log of draft/status updates | `buyer_id` (FK), `template_id` (FK), `channel`, `subject`, `status`, `notes`, `sent_at` |

## 3. Core Data Processing Pipelines

### A. API-Based Discovery (Transparent Demo Mode)
1. User picks a provider (ImportYeti API, Apollo.io API, Hunter.io API, Volza/Panjiva, or Custom REST), product category, and target country.
2. When no live outbound credentials are active, the backend honestly flags `is_live_api: false` and `mode: "demo"`, generating synthetic RFC-2606 `.example` candidate records.
3. Each candidate passes through:
   - **Email syntax validator** (`validate_email_syntax` — checks regex, disposable domains, role-based inboxes).
   - **Duplicate detector** (`check_duplicate_buyer` — matches normalized email or normalized `company_name + country` against existing database rows).
4. Users selectively import clean records; counts are persisted in `api_import_logs`.

### B. Manual Buyer Discovery
Supports structured capture across Google, LinkedIn, Facebook business pages, ImportYeti, Trade Directories, and Company Websites with explicit source attribution and follow-up reminder scheduling.

### C. Email Verification & Outreach Workflow
- Local validation checks email format, missing values, disposable domains, and role-based addresses — honestly reporting that live SMTP/MX checks require an external verifier key.
- Gmail API status endpoint (`GET /api/email/gmail-status`) verifies environment variables before claiming connectivity. By default, users get personalized draft previews, `mailto:` quick-launch links, bulk CSV draft exports, and manual status logging.

### D. Analytics & Exports (Pandas + openpyxl)
- `GET /api/analytics/summary` computes real-time KPIs, country/source/product breakdowns, outreach funnel counts, and monthly trends directly from filtered SQLAlchemy query results via Pandas.
- `GET /api/export/buyers.xlsx` streams a styled **5-sheet Excel workbook** (`Buyers (DEMO)`, `Country Report`, `Product Report`, `Email Verification`, `Outreach Summary`) with frozen headers, auto-filters, and column auto-sizing.

## 4. SQLite to MySQL Migration Guide

1. Create an empty MySQL database:
   ```sql
   CREATE DATABASE exportplus CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Set `DATABASE_URL` in `backend/.env`:
   ```env
   DATABASE_URL=mysql+pymysql://root:password@localhost:3306/exportplus
   ```
3. Restart FastAPI (`uvicorn main:app --reload`). SQLAlchemy automatically creates all tables and seeds demo records if the database is empty.
