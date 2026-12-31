<div align="center">

# 🌐 ExportPlus
### Global Buyer Intelligence & Export Management System

**A full-stack SaaS-style Business Intelligence platform for discovering, verifying, contacting, and exporting international buyers for Indian export products.**

*Built for the **JP IT STAFFING LLC** Internship Assignment*

![React](https://img.shields.io/badge/Frontend-React_18_+_Vite_6-2563EB?style=for-the-badge&logo=react&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/UI-Tailwind_CSS_3-0EA5E9?style=for-the-badge&logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/DB-SQLite_/_MySQL_Ready-0F172A?style=for-the-badge&logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Analytics-Pandas_+_openpyxl-150458?style=for-the-badge&logo=pandas&logoColor=white)

![Demo Mode](https://img.shields.io/badge/Data_Label-DEMO_DATA_(RFC--2606)-F59E0B?style=flat-square)
![External APIs](https://img.shields.io/badge/External_APIs-Transparent_Demo_Mode-64748B?style=flat-square)
![Localhost](https://img.shields.io/badge/Hosting-Local_Setup_Ready-10B981?style=flat-square)
![Responsive](https://img.shields.io/badge/Layout-Desktop_%26_Mobile-8B5CF6?style=flat-square)

<p>
  <a href="#-live-preview-gallery">Screenshots</a> •
  <a href="#-end-to-end-workflow">Workflow</a> •
  <a href="#-features-by-module">Features</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-api-reference">API Docs</a> •
  <a href="docs/ExportPlus_Project_Report.pdf">PDF Report</a> •
  <a href="ExportPlus_JP_IT_Staffing_Assignment.zip">Download ZIP</a>
</p>

</div>

---

> [!IMPORTANT]
> **Honest Data & Integration Disclosure**
> - All **45 pre-seeded buyer records** are synthetic **`DEMO DATA`** using RFC-2606 safe `.example` domains — never represented as real verified companies or contacts.
> - External buyer APIs (**ImportYeti, Apollo.io, Hunter.io, Volza/Panjiva**) and the **Gmail API** run in transparent **Demo / Draft-Export Mode** until real API credentials are configured in `backend/.env`.
> - **Reference Video:** [API EXPORT & MANUAL EXPORT TRICKS TO GET BUYERS IN DIFFERENT COUNTRIES](https://youtu.be/_ixy46sPpmY) *(Knowledge World)* — summarized in the project report from publicly available title, channel, and description metadata alongside the assignment brief.

---

## 📊 Seeded Dataset Snapshot *(DEMO DATA)*

| Total Buyers | Verified Emails | Unverified / Pending | Invalid Syntax | Contacted | Responses Received | Interested Buyers | Countries Covered |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **45** | **28** *(62.2%)* | **14** | **3** | **34** | **18** *(52.9%)* | **10** *(29.4%)* | **12** |

---

## 📸 Live Preview Gallery

### Light Mode vs. Dark Mode *(Executive Dashboard)*
| Light Mode | Dark Mode |
| :---: | :---: |
| ![ExportPlus Dashboard Light Mode](docs/screenshots/01_dashboard_light.png) | ![ExportPlus Dashboard Dark Mode](docs/screenshots/02_dashboard_dark.png) |

<details>
<summary><b>🔍 Click to expand all module screenshots (Buyer Management, API Discovery, Manual Discovery, Email Outreach, Reports & Mobile)</b></summary>

<br/>

| Buyer Management (CRUD, Search & Multi-Filters) | API-Based Discovery (Demo Mode, Validation & Dedupe) |
| :---: | :---: |
| ![Buyer Management](docs/screenshots/03_buyer_management.png) | ![API Discovery](docs/screenshots/04_api_discovery.png) |

| Manual Buyer Discovery (6 Tracked Channels) | Email Verification & Outreach Workflow |
| :---: | :---: |
| ![Manual Discovery](docs/screenshots/05_manual_discovery.png) | ![Email Outreach](docs/screenshots/06_email_outreach.png) |

| Pandas Reports & Styled Excel Export | Mobile Responsive View (`390×844`) |
| :---: | :---: |
| ![Reports and Export](docs/screenshots/07_reports_export.png) | <img src="docs/screenshots/08_mobile_dashboard.png" alt="Mobile Dashboard" width="240"/> |

</details>

---

## 🔄 End-to-End Workflow

```mermaid
flowchart LR
    A["1. Discover Buyers<br/>API Demo & Manual Channels"] --> B["2. Validate & Dedupe<br/>Syntax Check + DB Match"]
    B --> C["3. Manage Database<br/>CRUD • Search • Filter • Sort"]
    C --> D["4. Verify & Outreach<br/>Templates • Drafts • Follow-Ups"]
    D --> E["5. Analyze & Export<br/>KPIs • Pandas • Excel / CSV"]
```

```mermaid
flowchart TD
    UI["React 18 + Tailwind + Recharts<br/>(localhost:5173)"] -- "REST / JSON via Vite /api proxy" --> API["FastAPI Backend + Pydantic v2<br/>(localhost:8000)"]
    API --> SVC["Services Layer<br/>Pandas Analytics • openpyxl • Email Check • Dedupe"]
    API --> ORM["SQLAlchemy 2.0 ORM<br/>5 Normalized Tables"]
    ORM --> DB["SQLite (default: exportplus.db)<br/>MySQL-compatible via DATABASE_URL"]
```

---

## ✨ Features by Module

<details open>
<summary><b>1. Executive Dashboard</b></summary>

- **6 Live KPI Cards:** Total Buyers Discovered, Verified Email Addresses, Unverified / Pending Emails, Total Contacted Buyers, Responses Received, and Interested Buyers (with dynamic conversion badges).
- **5 Interactive Recharts Visualizations:** Country Distribution Bar Chart, Buyer Acquisition Sources Donut Chart, Email Outreach Performance Funnel, Monthly Pipeline Trend Line Chart, and Product Category Distribution Bar Chart.
- **Cross-Filtering:** Filter simultaneously by **Country**, **Product Category**, **Discovery Source**, and **Email Verification Status** with instant KPI & chart recalculation.
</details>

<details>
<summary><b>2. Buyer Management (Full CRUD)</b></summary>

- Complete buyer profile fields: `company_name`, `contact_person`, `country`, `city`, `product_category`, `business_website`, `email`, `phone`, `linkedin_url`, `discovery_source`, `email_verification_status`, `outreach_status`, `follow_up_date`, `notes`, and `is_demo`.
- Real-time search, multi-facet filters, sortable columns, server-side pagination, modal add/edit/delete, and filtered **CSV** / **Excel** downloads.
</details>

<details>
<summary><b>3. API-Based Buyer Discovery</b></summary>

- Connection configuration cards for **ImportYeti API**, **Apollo.io API**, **Hunter.io API**, **Volza / Panjiva Trade API**, and **Custom REST Webhook**.
- Product & country query simulator running in honest **Demo Mode** (`is_live_api: false`).
- Automatic **email syntax validation**, **missing-field flagging**, **duplicate detection** (by normalized email and `company_name + country`), selective import, and persistent **API Import Logs**.
</details>

<details>
<summary><b>4. Manual Buyer Discovery</b></summary>

- Dedicated channel selector cards with live buyer counts for **Google**, **LinkedIn**, **Facebook**, **ImportYeti**, **Trade Directory**, and **Company Website**.
- Structured manual entry form with source attribution, follow-up reminder scheduling, and a feed of recently logged manual buyers.
</details>

<details>
<summary><b>5. Email Verification & Outreach</b></summary>

- Local email syntax, disposable-domain, and role-based (`info@`, `sales@`) validator with transparent notice that live MX/SMTP checks require an external verifier key.
- Honest **Gmail API status detector** (`GET /api/email/gmail-status`). Defaults to a working **Draft / Export workflow**.
- Reusable template manager with merge tags (`{{contact_person}}`, `{{company_name}}`, `{{country}}`, `{{city}}`, `{{product_category}}`, `{{sender_name}}`, `{{sender_company}}`).
- Multi-buyer selector, live personalized draft previews, one-click `mailto:` links, bulk CSV draft export, status updates (`Sent`, `Follow-Up Needed`, `Replied`, `Interested`), follow-up reminder queue, and outreach activity log.
</details>

<details>
<summary><b>6. Reports & Data Exports (Pandas + openpyxl)</b></summary>

- 4 aggregated Pandas reports: **Country-Wise**, **Product-Wise**, **Email Verification**, and **Outreach Performance**.
- Download individual reports as **UTF-8 CSV** or **Excel (`.xlsx`)**.
- Download a **styled 5-sheet Excel workbook** (`Buyers (DEMO)`, `Country Report`, `Product Report`, `Email Verification`, `Outreach Summary`) with frozen headers, auto-filters, and auto-sized columns.
</details>

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** *(tested on Python 3.13)*
- **Node.js 18+** & **npm** *(tested on Node v25)*

### Step 1 — Start Backend (FastAPI)
```bash
git clone https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence.git
cd ExportPlus-Global-Buyer-Intelligence/backend

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive Swagger Docs: `http://127.0.0.1:8000/docs`
- SQLite database (`backend/exportplus.db`) is **automatically created and seeded** with 45 DEMO buyers on first startup.

### Step 2 — Start Frontend (React + Vite)
Open a second terminal:
```bash
cd ExportPlus-Global-Buyer-Intelligence/frontend
npm install
npm run dev
```
- Dashboard URL: `http://127.0.0.1:5173`
- Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

<details>
<summary><b>🐬 Optional: Switch from SQLite to MySQL</b></summary>

1. Create an empty MySQL database:
   ```sql
   CREATE DATABASE exportplus CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Copy `backend/.env.example` to `backend/.env` and set:
   ```env
   DATABASE_URL=mysql+pymysql://username:password@localhost:3306/exportplus
   ```
3. Restart `uvicorn` — SQLAlchemy automatically creates all tables and seeds demo data if empty.
</details>

---

## 🔌 API Reference

<details>
<summary><b>Click to expand all REST endpoints</b></summary>

| Category | Method | Endpoint | Description |
| :--- | :---: | :--- | :--- |
| **System** | `GET` | `/api/health` | Service, database dialect, and Gmail API status |
| **System** | `GET` | `/api/meta` | Dropdown options (countries, products, sources, statuses) |
| **Analytics** | `GET` | `/api/analytics/summary` | Filtered KPIs, country/source/product breakdowns, funnel & trend |
| **Buyers** | `GET` | `/api/buyers` | Paginated, searchable, filterable, sortable buyer list |
| **Buyers** | `POST` | `/api/buyers` | Create a new buyer (auto-checks email syntax if blank) |
| **Buyers** | `PUT` | `/api/buyers/{id}` | Update buyer record |
| **Buyers** | `DELETE` | `/api/buyers/{id}` | Delete buyer record |
| **API Discovery** | `GET` | `/api/discovery/api/connections` | List configured external API providers & honest status |
| **API Discovery** | `PUT` | `/api/discovery/api/connections/{id}` | Update base URL or masked key config |
| **API Discovery** | `POST` | `/api/discovery/api/search` | Product & country query (Demo Mode + validation + dedupe) |
| **API Discovery** | `POST` | `/api/discovery/api/import` | Selective import with duplicate/invalid skipping |
| **API Discovery** | `GET` | `/api/discovery/api/imports` | Import history audit log |
| **Email** | `GET` | `/api/email/gmail-status` | Checks Gmail OAuth env vars honestly |
| **Email** | `POST` | `/api/email/verify` | Validate email syntax locally (single or bulk) |
| **Email** | `GET/POST/PUT/DELETE` | `/api/email/templates` | Manage personalized email templates |
| **Email** | `POST` | `/api/email/render` | Render personalized subject & body previews |
| **Email** | `POST` | `/api/email/outreach` | Log outreach action & update buyer status/follow-up date |
| **Email** | `GET` | `/api/email/follow-ups` | List buyers needing follow-up |
| **Reports** | `GET` | `/api/reports/{type}` | Pandas report (`country`, `product`, `verification`, `outreach`) |
| **Exports** | `GET` | `/api/export/buyers.csv` | Filtered buyers CSV download (UTF-8 BOM) |
| **Exports** | `GET` | `/api/export/buyers.xlsx` | Styled 5-sheet Excel workbook download |
| **Exports** | `GET` | `/api/export/report/{type}.{csv\|xlsx}` | Individual report download |
| **Exports** | `POST` | `/api/export/email-drafts.csv` | Personalized outreach drafts CSV export |

</details>

---

## 🗂️ Project Structure

<details>
<summary><b>Click to expand folder tree</b></summary>

```text
ExportPulse/
├── backend/
│   ├── main.py              # FastAPI routes, CORS, streaming exports
│   ├── database.py          # SQLAlchemy engine (SQLite default + MySQL compatible)
│   ├── models.py            # 5 ORM tables (buyers, api_connections, api_import_logs, email_templates, outreach_logs)
│   ├── schemas.py           # Pydantic v2 validation schemas
│   ├── services.py          # Email syntax check, dedupe, demo search, Pandas reports & Excel styling
│   ├── seed.py              # 45 clearly labeled DEMO DATA buyers + templates + API configs
│   ├── .env.example         # Optional MySQL & API credential template
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Shell, sidebar nav, theme toggle, toast notifications
│   │   ├── api.js           # REST API wrapper
│   │   ├── components/      # KpiCard, StatusBadge, BuyerModal
│   │   └── pages/           # Dashboard, Buyers, ApiDiscovery, ManualDiscovery, EmailOutreach, ReportsExport
│   ├── package.json
│   ├── vite.config.js       # /api proxy to http://127.0.0.1:8000
│   └── tailwind.config.js
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ExportPlus_Project_Report.pdf
│   └── screenshots/         # 8 live desktop & mobile PNG screenshots
├── scripts/
│   ├── generate_report.py   # ReportLab PDF generator embedding live metrics & screenshots
│   └── capture_and_qa.py    # Headless Chrome CDP QA & screenshot automation
├── ExportPlus_JP_IT_Staffing_Assignment.zip
└── README.md
```
</details>

---

## ✅ Verification & QA Checklist

- [x] **Backend E2E Smoke Suite:** Health, analytics, filtered KPIs, full CRUD (`POST` → search → `PUT` → `DELETE`), API Demo Mode search (duplicate + validation flags), template rendering, all 4 Pandas report endpoints, CSV export, and 5-sheet Excel workbook verified with `openpyxl`.
- [x] **Production Frontend Build:** `npm run build` passes cleanly with zero errors.
- [x] **Browser UI & Responsive QA (Headless Chrome CDP):** All 6 navigation views, light/dark toggle, live search, API validation queue, honest Gmail banner & draft previews, reports table, and `390×844` mobile layout verified with **`0` console errors**, **`0` failed requests**, and **`0` horizontal overflow on mobile**.
- [x] **Visual Inspection & Polish:** Screenshots inspected and refined (single-line `DEMO DATA` pills, crisp desktop table fit with no right-edge clipping).
- [x] **Deliverables Complete:** Source code, SQLite/MySQL ORM schema, `ARCHITECTURE.md`, `ExportPlus_Project_Report.pdf`, 8 live screenshots, and `ExportPlus_JP_IT_Staffing_Assignment.zip`.

---

## ☁️ Deployment Guide *(Not Yet Publicly Deployed)*

This repository is ready for cloud deployment whenever you choose to host it:

1. **Backend (Render / Railway):**
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Optional env var: `DATABASE_URL` pointing to a managed MySQL 8 database.
2. **Frontend (Vercel / Netlify):**
   - Root directory: `frontend`
   - Build command: `npm run build`
   - Output directory: `dist`
   - Configure `/api/*` rewrite to your deployed FastAPI backend URL (or wire `VITE_API_URL` in `frontend/src/api.js`).

---

## 📦 Direct Assignment Deliverable Links

| Deliverable | Link |
| :--- | :--- |
| **GitHub Repository** | [ExportPlus-Global-Buyer-Intelligence](https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence) |
| **PDF Project Report** | [View ExportPlus_Project_Report.pdf](https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence/blob/main/docs/ExportPlus_Project_Report.pdf) |
| **Source Code ZIP** | [Download ExportPlus_JP_IT_Staffing_Assignment.zip](https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence/raw/main/ExportPlus_JP_IT_Staffing_Assignment.zip) |
| **Screenshots Folder** | [Browse docs/screenshots/](https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence/tree/main/docs/screenshots) |
| **Architecture Docs** | [Read docs/ARCHITECTURE.md](https://github.com/akhileshpansare0101-hash/ExportPlus-Global-Buyer-Intelligence/blob/main/docs/ARCHITECTURE.md) |
| **Reference Video** | [YouTube Tutorial (`_ixy46sPpmY`)](https://youtu.be/_ixy46sPpmY) |

<details>
<summary><b>❓ Troubleshooting / FAQ</b></summary>

- **`vite` proxy shows `ECONNREFUSED 127.0.0.1:8000`:** Ensure the FastAPI backend is running on port `8000` in your first terminal.
- **Want to reset sample DEMO data?** Delete `backend/exportplus.db` and restart `uvicorn` — `seed.py` will recreate the clean 45-record demo dataset automatically.
- **How do I connect real APIs or Gmail later?** Copy `backend/.env.example` to `backend/.env`, add your real API keys, and extend the outbound HTTP client in `backend/services.py` / OAuth handler.
</details>

---

<div align="center">
  <sub>Built for the <b>JP IT STAFFING LLC</b> Internship Assignment • ExportPlus Global Buyer Intelligence &amp; Export Management System</sub>
</div>
