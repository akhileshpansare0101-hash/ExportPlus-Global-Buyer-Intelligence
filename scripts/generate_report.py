import os
import sys
from datetime import datetime

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, BACKEND_DIR)

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from database import Base, SessionLocal, engine
from models import Buyer
from services import build_analytics_summary

DOCS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
SHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
OUT_PDF = os.path.join(DOCS_DIR, "ExportPlus_Project_Report.pdf")

NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#1D4ED8")
CYAN = colors.HexColor("#0284C7")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
AMBER_BG = colors.HexColor("#FEF3C7")
AMBER_TXT = colors.HexColor("#92400E")


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(0.65 * inch, 0.42 * inch, "ExportPlus — Global Buyer Intelligence & Export Management System | JP IT STAFFING LLC Assignment")
    canvas.drawRightString(A4[0] - 0.65 * inch, 0.42 * inch, f"Page {doc.page}")
    canvas.restoreState()


def load_scaled_image(path: str, max_w: float, max_h: float):
    if not os.path.exists(path):
        return None
    with PILImage.open(path) as im:
        w, h = im.size
    ratio = min(max_w / w, max_h / h)
    return Image(path, width=w * ratio, height=h * ratio)


def build_report():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        buyers = db.query(Buyer).all()
        summary = build_analytics_summary(buyers)
    finally:
        db.close()

    kpis = summary["kpis"]
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26, leading=32, textColor=NAVY, alignment=TA_LEFT, spaceAfter=10)
    subtitle_style = ParagraphStyle("CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=12.5, leading=18, textColor=BLUE, spaceAfter=16)
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.8, leading=14.2, textColor=colors.HexColor("#1E293B"), alignment=TA_JUSTIFY, spaceAfter=6)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=14, firstLineIndent=-8, spaceAfter=3.5, alignment=TA_LEFT)
    caption = ParagraphStyle("Caption", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.5, leading=11, textColor=SLATE, alignment=TA_CENTER, spaceBefore=4, spaceAfter=10)
    note_style = ParagraphStyle("Note", parent=styles["Normal"], fontName="Helvetica", fontSize=8.8, leading=12.5, textColor=AMBER_TXT)

    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="ExportPlus Project Report",
    )

    story = []

    # ---- COVER PAGE ----
    story.append(Spacer(1, 0.7 * inch))
    badge_tbl = Table([["JP IT STAFFING LLC  •  INTERNSHIP ASSIGNMENT"]], colWidths=[3.8 * inch])
    badge_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(badge_tbl)
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph("ExportPlus:<br/>Global Buyer Intelligence &amp;<br/>Export Management System", title_style))
    story.append(Paragraph("Full-Stack Business Intelligence Dashboard for API-Based &amp; Manual International Buyer Discovery, Email Verification, Outreach Tracking &amp; Export Reporting", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=CYAN, spaceAfter=22))

    meta_rows = [
        ["Project Name", "ExportPlus (Global Buyer Intelligence & Export Management System)"],
        ["Assigned By", "JP IT STAFFING LLC"],
        ["Reference Video", "https://youtu.be/_ixy46sPpmY (Knowledge World)"],
        ["Technology Stack", "React.js, Tailwind CSS, Recharts, FastAPI, SQLAlchemy, SQLite/MySQL, Pandas, openpyxl"],
        ["Report Generated", datetime.now().strftime("%B %d, %Y")],
        ["Dataset Disclosure", f"{kpis['total_buyers']} sample records clearly labeled DEMO DATA (.example RFC-2606 domains)"],
    ]
    meta_tbl = Table(meta_rows, colWidths=[1.8 * inch, 5.1 * inch])
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.2),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 0.35 * inch))

    # Honest notice box on cover
    notice_tbl = Table(
        [[Paragraph(
            "<b>Transparency Notice:</b> All seeded buyer companies and contacts in this demonstration are synthetic <b>DEMO DATA</b> using RFC-2606 <code>.example</code> domains. "
            "External discovery APIs (ImportYeti, Apollo.io, Hunter.io, Volza/Panjiva) and the Gmail API run in honest <b>Demo / Draft-Export Mode</b> without fabricating live external connections.",
            note_style
        )]],
        colWidths=[6.9 * inch]
    )
    notice_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#F59E0B")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(notice_tbl)
    story.append(Spacer(1, 0.45 * inch))

    # Snapshot KPI table on cover
    kpi_grid = [
        ["Total Buyers (DEMO)", "Verified Emails", "Contacted Buyers", "Responses", "Interested"],
        [str(kpis["total_buyers"]), f"{kpis['verified_emails']} ({kpis['verification_rate']}%)", str(kpis["contacted_buyers"]), f"{kpis['responses_received']} ({kpis['response_rate']}%)", str(kpis["interested_buyers"])],
    ]
    kpi_tbl = Table(kpi_grid, colWidths=[1.38 * inch] * 5)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 13.5),
        ("TEXTCOLOR", (0, 1), (-1, 1), BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(kpi_tbl)
    story.append(PageBreak())

    # ---- SECTION 1 & 2: INTRO & OBJECTIVE ----
    story.append(Paragraph("1. Project Introduction", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "Expanding into global markets requires exporters and business development teams to systematically identify qualified international buyers, "
        "verify contact details before outreach, maintain structured communication logs, and generate decision-ready market reports. "
        "In practice, buyer data is fragmented across trade intelligence APIs, customs shipment databases, search engines, LinkedIn, business directories, "
        "and spreadsheets. <b>ExportPlus</b> unifies those workflows into a single SaaS-style Business Intelligence web application designed for Indian export products.",
        body,
    ))

    story.append(Paragraph("2. Project Objectives", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    for item in [
        "Build a centralized, responsive dashboard combining both <b>API-based</b> and <b>manual buyer discovery</b> workflows.",
        "Support full CRUD management with search, multi-column sorting, cross-filtering, and SQLite/MySQL-compatible persistence.",
        "Implement automated data hygiene: email syntax/role/disposable validation and duplicate detection prior to database import.",
        "Enable personalized email outreach using reusable merge-tag templates, draft previews, CSV draft exports, follow-up reminders, and honest Gmail API status reporting.",
        "Deliver Pandas-powered analytics reports and styled multi-sheet Excel (.xlsx) and CSV downloads.",
        "Demonstrate clear UI/UX polish including light/dark themes, mobile responsiveness, and transparent DEMO DATA labeling.",
    ]:
        story.append(Paragraph(f"•  {item}", bullet))

    # ---- SECTION 3: VIDEO SUMMARY ----
    story.append(Paragraph("3. Reference Video Summary", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "<b>Title:</b> API EXPORT &amp; MANUAL EXPORT TRICKS TO GET BUYERS IN DIFFERENT COUNTRIES<br/>"
        "<b>Channel:</b> Knowledge World (@knowledgeworld6254)  |  <b>URL:</b> https://youtu.be/_ixy46sPpmY",
        body,
    ))
    story.append(Paragraph(
        "Based on the video's publicly available title, channel description, and the assignment brief, the training emphasizes combining automated "
        "and manual prospecting techniques rather than collecting unverified contact lists:",
        body,
    ))
    for item in [
        "<b>API Export vs. Manual Export:</b> Contrasts structured API-based data extraction with targeted manual research across search engines and directories.",
        "<b>Multi-Channel Buyer Discovery:</b> Sourcing importers, wholesalers, and distributors via Google, LinkedIn, Facebook business pages, ImportYeti shipment records, trade directories, and company websites.",
        "<b>Database Structuring &amp; Excel Export:</b> Organizing scattered prospect fields (company, decision-maker, location, contact info, source) into a searchable database exportable to Excel/CSV.",
        "<b>Verification &amp; Outreach Discipline:</b> Filtering invalid emails before marketing outreach and focusing on relevant buyer relationships with follow-up tracking.",
    ]:
        story.append(Paragraph(f"•  {item}", bullet))

    # ---- SECTION 4: DASHBOARD FEATURES ----
    story.append(Paragraph("4. Dashboard Features &amp; Modules", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    feat_rows = [
        ["Module", "Key Capabilities Implemented"],
        ["Executive Dashboard", "6 KPI cards with conversion rates, country distribution bar chart, acquisition source donut chart, outreach funnel, monthly pipeline trend line, product chart, and live cross-filters."],
        ["Buyer Management", "Full CRUD modal (13+ fields), instant search, multi-facet filtering (country, product, source, email check, outreach status), sortable columns, pagination, and filtered CSV/Excel export."],
        ["API Discovery", "Provider configuration cards (ImportYeti, Apollo.io, Hunter.io, Volza/Panjiva, Custom REST), product & country demo search, email validation flags, duplicate detection, selective import, and audit logs."],
        ["Manual Discovery", "Dedicated channel cards for Google, LinkedIn, Facebook, ImportYeti, Trade Directory, and Company Website with live per-channel counts and structured capture form."],
        ["Email & Outreach", "Local syntax/disposable/role email verifier, template CRUD with {{merge_tags}}, personalized draft previews, mailto links, CSV draft export, bulk status updates, follow-up reminders, and activity log."],
        ["Reports & Export", "Pandas-generated Country, Product, Email Verification, and Outreach reports with charts, individual CSV/XLSX downloads, and a styled 5-sheet Excel workbook."],
    ]
    feat_tbl = Table(feat_rows, colWidths=[1.65 * inch, 5.25 * inch])
    feat_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(feat_tbl)

    # ---- SECTION 5: TECHNOLOGY STACK ----
    story.append(Paragraph("5. Technology Stack", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    tech_rows = [
        ["Layer", "Technology", "Role in ExportPlus"],
        ["Frontend", "React 18 + Vite 6 + Tailwind CSS", "Responsive SPA with sidebar navigation, light/dark themes, and reusable UI components."],
        ["Charts", "Recharts 2", "Interactive bar, donut, horizontal funnel, and line charts with dynamic tooltips."],
        ["Backend API", "Python 3.13 + FastAPI + Pydantic v2", "High-performance REST endpoints, validation, CORS, and streaming file responses."],
        ["Database", "SQLAlchemy 2.0 (SQLite / MySQL)", "Zero-setup local SQLite default; switches to MySQL via DATABASE_URL + pymysql."],
        ["Analytics & Export", "Pandas + openpyxl", "Dynamic KPI/report aggregations, UTF-8 CSV exports, and styled 5-sheet Excel workbooks."],
        ["PDF Report", "ReportLab + Pillow", "Automated PDF generation embedding live database metrics and screenshots."],
    ]
    tech_tbl = Table(tech_rows, colWidths=[1.35 * inch, 2.25 * inch, 3.3 * inch])
    tech_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(tech_tbl)

    # ---- SECTION 6: END-TO-END WORKFLOW ----
    story.append(Paragraph("6. End-to-End Business Workflow", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    wf_steps = [
        ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"],
        ["Discover Buyers\n(API Demo & Manual)", "Validate & Dedupe\n(Syntax + DB Check)", "Verify Contacts\n(Flag Invalid/Role)", "Outreach & Follow-Up\n(Templates / Drafts)", "Report & Export\n(Excel / CSV / BI)"],
    ]
    wf_tbl = Table(wf_steps, colWidths=[1.38 * inch] * 5)
    wf_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), CYAN),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.75, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(wf_tbl)

    # ---- SECTION 7: LIVE SCREENSHOTS ----
    story.append(PageBreak())
    story.append(Paragraph("7. Live Application Screenshots", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=10))
    story.append(Paragraph(
        "The screenshots below were captured from the live running ExportPlus application (React frontend on localhost:5173 connected to FastAPI on localhost:8000).",
        body,
    ))

    shots = [
        ("01_dashboard_light.png", "Figure 1: Executive Dashboard (Light Mode) — KPI Cards, Country Chart, Sources Donut & Funnel"),
        ("02_dashboard_dark.png", "Figure 2: Executive Dashboard (Dark Mode) — Persisted Theme Support Across Recharts & Cards"),
        ("03_buyer_management.png", "Figure 3: Buyer Management — CRUD Table with Search, Multi-Facet Filters, Sorting & CSV/Excel Export"),
        ("04_api_discovery.png", "Figure 4: API-Based Buyer Discovery — Transparent Demo Mode, Validation Flags & Duplicate Detection"),
        ("05_manual_discovery.png", "Figure 5: Manual Buyer Discovery — Source Channel Cards & Structured Capture Form"),
        ("06_email_outreach.png", "Figure 6: Email Verification & Outreach — Templates, Draft Previews, Honest Gmail Status & Follow-Ups"),
        ("07_reports_export.png", "Figure 7: Reports & Export — Pandas Aggregations & Multi-Sheet Styled Excel Workbook Downloads"),
        ("08_mobile_dashboard.png", "Figure 8: Mobile Responsive View — Adaptive Header, Drawer Navigation & Stacked KPI Layout"),
    ]

    for idx, (fname, cap_text) in enumerate(shots):
        fpath = os.path.join(SHOTS_DIR, fname)
        max_w = 3.1 * inch if "mobile" in fname else 6.7 * inch
        max_h = 4.2 * inch if "mobile" in fname else 3.75 * inch
        img = load_scaled_image(fpath, max_w, max_h)
        if img:
            block = [img, Paragraph(cap_text, caption), Spacer(1, 0.14 * inch)]
            story.append(KeepTogether(block))
            if idx in (1, 3, 5):
                story.append(PageBreak())

    # ---- SECTION 8: CONCLUSION ----
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("8. Conclusion &amp; Future Enhancements", h1))
    story.append(HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "<b>ExportPlus</b> delivers an end-to-end, recruiter- and stakeholder-ready demonstration of modern full-stack engineering and practical export analytics. "
        "It directly bridges the gap between raw buyer discovery and actionable outreach while remaining strictly transparent about DEMO DATA and unconfigured external APIs.",
        body,
    ))
    story.append(Paragraph("Recommended production extensions once credentials are provided:", h2))
    for item in [
        "Activate live outbound HTTP connectors for ImportYeti, Apollo.io, Hunter.io, or Panjiva/Volza using environment-managed API keys.",
        "Enable OAuth 2.0 Gmail API integration for authorized email dispatch and automated reply webhook tracking.",
        "Add role-based authentication (JWT) and switch <code>DATABASE_URL</code> to a managed MySQL 8 instance for multi-user teams.",
        "Schedule automated follow-up reminders via Celery/APScheduler and integrate HS-code tariff intelligence.",
    ]:
        story.append(Paragraph(f"•  {item}", bullet))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Generated PDF report at: {OUT_PDF}")


if __name__ == "__main__":
    build_report()
