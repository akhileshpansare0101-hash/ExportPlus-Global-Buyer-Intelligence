# ExportPlus — Global Buyer Intelligence & Export Management System

A full-stack Business Intelligence dashboard built for the **JP IT STAFFING LLC** assignment, inspired by the concepts in the reference video:

- **Reference Video:** [API EXPORT & MANUAL EXPORT TRICKS TO GET BUYERS IN DIFFERENT COUNTRIES](https://youtu.be/_ixy46sPpmY) *(Knowledge World)*

> **Honest Data & Integration Notice:** All pre-seeded companies and contacts are clearly labeled **`DEMO DATA`** and use RFC-2606 safe `.example` domains. External buyer discovery APIs (ImportYeti, Apollo.io, Hunter.io, Volza/Panjiva) and the Gmail API run in transparent **Demo / Draft-Export Mode** until real API credentials are configured.

---

## Key Features

1. **Executive Dashboard** — Interactive KPI cards (total buyers, verified/unverified emails, contacted, responses, interested), country distribution bar chart, acquisition source donut chart, outreach performance funnel, monthly trend line chart, product category chart, and live cross-filters.
2. **Buyer Management (CRUD)** — Add, edit, delete, search, multi-filter, sort, and paginate buyer records with all required fields (company, contact, country, city, product category, website, email, phone, LinkedIn, source, verification status, outreach status, follow-up date, notes).
3. **API-Based Buyer Discovery** — Provider connection configuration UI, product + country query simulator in honest Demo Mode, automated email validation, duplicate detection (`email` and `company + country`), selective import, and import audit history.
4. **Manual Buyer Discovery** — Dedicated channel capture cards and form for Google, LinkedIn, Facebook business pages, ImportYeti, Trade Directories, and Company Websites with source tracking stats.
5. **Email Verification & Outreach** — Local syntax/role/disposable email checker, reusable personalized email templates with `{{merge_tags}}`, live personalized draft previews, `mailto:` quick-open links, bulk CSV draft export, outreach status tracking, follow-up reminders, and activity log.
6. **Reports & Exports (Pandas + openpyxl)** — Country-wise, product-wise, email verification, and outreach performance reports with interactive charts plus downloadable UTF-8 CSV files and a styled 5-sheet Excel workbook (`.xlsx`).
7. **Modern SaaS UI/UX** — Responsive desktop/mobile layout, collapsible sidebar drawer, light & dark mode toggle (persisted in `localStorage`), clean typography, and toast notifications.

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | React 18, Vite 6, Tailwind CSS 3, Recharts, Lucide Icons |
| **Backend** | Python 3.13, FastAPI, Pydantic v2, Uvicorn |
| **Database** | SQLite (default local setup) via SQLAlchemy 2.0 ORM — MySQL compatible (`pymysql`) |
| **Analytics & Export** | Pandas, openpyxl (styled multi-sheet Excel & CSV) |
| **PDF Report** | ReportLab + Pillow |

---

## Project Structure

```
ExportPulse/
├── backend/
│   ├── main.py              # FastAPI routes & streaming exports
│   ├── database.py          # SQLAlchemy engine (SQLite + MySQL compatible)
│   ├── models.py            # ORM tables (buyers, api_connections, api_import_logs, email_templates, outreach_logs)
│   ├── schemas.py           # Pydantic v2 validation schemas
│   ├── services.py          # Email syntax check, dedupe, demo search, Pandas reports & Excel builder
│   ├── seed.py              # 45 clearly labeled DEMO DATA buyers + templates + API configs
│   ├── .env.example         # Optional MySQL & API credential env vars
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Shell, sidebar nav, theme toggle, notifications
│   │   ├── api.js           # REST API client
│   │   ├── components/      # KpiCard, StatusBadge, BuyerModal
│   │   └── pages/           # Dashboard, Buyers, ApiDiscovery, ManualDiscovery, EmailOutreach, ReportsExport
│   ├── package.json
│   ├── vite.config.js       # /api proxy to http://127.0.0.1:8000
│   └── tailwind.config.js
├── docs/
│   ├── ARCHITECTURE.md
│   ├── screenshots/
│   └── ExportPlus_Project_Report.pdf
├── scripts/
│   └── generate_report.py   # ReportLab PDF report generator
└── README.md
```

---

## Installation & Running Locally

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Node.js 18+ and npm (tested on Node v25)

### 1. Start the Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- API Base: `http://127.0.0.1:8000`
- Interactive Swagger Docs: `http://127.0.0.1:8000/docs`
- SQLite database `backend/exportplus.db` is automatically created and seeded on first startup.

### 2. Start the Frontend (React + Vite)

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

- Dashboard URL: `http://localhost:5173`
- Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

### 3. Switching to MySQL (Optional)

Copy `backend/.env.example` to `backend/.env` and set:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/exportplus
```

Restart the backend — SQLAlchemy will create all tables automatically.

---

## Deployment Guide

### Option A: Render / Railway (FastAPI Backend) + Vercel / Netlify (React Frontend)
1. **Backend (Render/Railway):**
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Optional env var: `DATABASE_URL` pointing to a managed MySQL instance.
2. **Frontend (Vercel/Netlify):**
   - Root directory: `frontend`
   - Build command: `npm run build`
   - Output directory: `dist`
   - Configure API rewrite/proxy from `/api/*` to your deployed FastAPI backend URL (or update `API_BASE` in `frontend/src/api.js` using `import.meta.env.VITE_API_URL`).

---

## Deliverables Included
- Complete working backend & frontend source code
- SQLAlchemy SQLite database schema with MySQL compatibility
- `docs/ARCHITECTURE.md` architecture documentation
- `docs/screenshots/` live desktop & mobile dashboard screenshots
- `docs/ExportPlus_Project_Report.pdf` polished project report
- `ExportPlus_JP_IT_Staffing_Assignment.zip` packaged source archive
