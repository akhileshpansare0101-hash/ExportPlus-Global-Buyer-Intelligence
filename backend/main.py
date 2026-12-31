import io
import math
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import List, Optional

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine, get_database_info, get_db
from models import ApiConnection, ApiImportLog, Buyer, EmailTemplate, OutreachLog
from schemas import (
    DISCOVERY_SOURCES,
    EMAIL_VERIFICATION_STATUSES,
    OUTREACH_STATUSES,
    PRODUCT_CATEGORIES,
    ApiConnectionOut,
    ApiConnectionUpdate,
    ApiImportRequest,
    ApiSearchRequest,
    BuyerCreate,
    BuyerListResponse,
    BuyerOut,
    BuyerUpdate,
    EmailTemplateCreate,
    EmailTemplateOut,
    EmailTemplateUpdate,
    EmailVerifyRequest,
    OutreachActionRequest,
    OutreachLogOut,
    RenderEmailRequest,
)
from seed import seed_database
from services import (
    apply_buyer_filters,
    build_analytics_summary,
    build_buyers_excel_bytes,
    build_report_excel_bytes,
    build_report_rows,
    buyers_to_dataframe,
    check_duplicate_buyer,
    generate_demo_api_candidates,
    get_gmail_status,
    render_template_text,
    validate_email_syntax,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="ExportPlus — Global Buyer Intelligence & Export Management API",
    description="Backend API for buyer intelligence, API & manual discovery, email verification/outreach tracking, and Excel/CSV export reporting.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "ExportPlus API",
        "database": get_database_info(),
        "gmail_api": get_gmail_status(),
        "demo_data_notice": "Seeded sample records are clearly marked as DEMO DATA using RFC-2606 .example domains.",
    }


@app.get("/api/meta")
def get_meta(db: Session = Depends(get_db)):
    countries = sorted({r[0] for r in db.query(Buyer.country).distinct().all() if r[0]})
    return {
        "discovery_sources": DISCOVERY_SOURCES,
        "verification_statuses": EMAIL_VERIFICATION_STATUSES,
        "outreach_statuses": OUTREACH_STATUSES,
        "product_categories": PRODUCT_CATEGORIES,
        "countries": countries,
        "database": get_database_info(),
        "gmail_api": get_gmail_status(),
    }


# ---------------------------------------------------------------------------
# Analytics Dashboard
# ---------------------------------------------------------------------------
@app.get("/api/analytics/summary")
def analytics_summary(
    search: Optional[str] = None,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = apply_buyer_filters(
        db.query(Buyer),
        search=search,
        country=country,
        product_category=product_category,
        source=source,
        verification_status=verification_status,
        outreach_status=outreach_status,
    )
    buyers = q.all()
    return build_analytics_summary(buyers)


# ---------------------------------------------------------------------------
# Buyer CRUD Management
# ---------------------------------------------------------------------------
SORTABLE_FIELDS = {
    "id": Buyer.id,
    "company_name": Buyer.company_name,
    "contact_person": Buyer.contact_person,
    "country": Buyer.country,
    "city": Buyer.city,
    "product_category": Buyer.product_category,
    "discovery_source": Buyer.discovery_source,
    "email_verification_status": Buyer.email_verification_status,
    "outreach_status": Buyer.outreach_status,
    "follow_up_date": Buyer.follow_up_date,
    "created_at": Buyer.created_at,
}


@app.get("/api/buyers", response_model=BuyerListResponse)
def list_buyers(
    search: Optional[str] = None,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = apply_buyer_filters(
        db.query(Buyer),
        search=search,
        country=country,
        product_category=product_category,
        source=source,
        verification_status=verification_status,
        outreach_status=outreach_status,
    )
    total = q.count()
    col = SORTABLE_FIELDS.get(sort_by, Buyer.created_at)
    order = asc(col) if sort_dir.lower() == "asc" else desc(col)
    items = q.order_by(order, desc(Buyer.id)).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = max(1, math.ceil(total / page_size))
    return BuyerListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@app.get("/api/buyers/{buyer_id}", response_model=BuyerOut)
def get_buyer(buyer_id: int, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    return buyer


@app.post("/api/buyers", response_model=BuyerOut, status_code=201)
def create_buyer(payload: BuyerCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    # Auto-run local syntax verification if caller leaves note blank
    if data.get("email") and not data.get("verification_note"):
        v_status, v_note = validate_email_syntax(data["email"])
        if data.get("email_verification_status") in ("", "Unverified", None):
            data["email_verification_status"] = v_status
        data["verification_note"] = v_note
    buyer = Buyer(**data)
    db.add(buyer)
    db.commit()
    db.refresh(buyer)
    return buyer


@app.put("/api/buyers/{buyer_id}", response_model=BuyerOut)
def update_buyer(buyer_id: int, payload: BuyerUpdate, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")

    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(buyer, k, v)
    buyer.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(buyer)
    return buyer


@app.delete("/api/buyers/{buyer_id}")
def delete_buyer(buyer_id: int, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    db.delete(buyer)
    db.commit()
    return {"deleted": True, "id": buyer_id}


# ---------------------------------------------------------------------------
# API-Based Buyer Discovery
# ---------------------------------------------------------------------------
def _conn_to_out(conn: ApiConnection) -> ApiConnectionOut:
    env_present = bool(conn.env_key_name and os.getenv(conn.env_key_name, "").strip())
    is_live = env_present or bool(conn.api_key_preview)
    status = "Live Key Configured (Unverified)" if is_live else "Demo Mode"
    return ApiConnectionOut(
        id=conn.id,
        provider_name=conn.provider_name,
        category=conn.category,
        base_url=conn.base_url,
        env_key_name=conn.env_key_name,
        api_key_preview=conn.api_key_preview or ("ENV_KEY_SET" if env_present else ""),
        is_enabled=conn.is_enabled,
        status=status,
        notes=conn.notes,
        is_live_connected=False,  # Honest: no live outbound handshake performed
        last_checked=conn.last_checked,
        updated_at=conn.updated_at,
    )


@app.get("/api/discovery/api/connections", response_model=List[ApiConnectionOut])
def list_api_connections(db: Session = Depends(get_db)):
    conns = db.query(ApiConnection).order_by(ApiConnection.id).all()
    return [_conn_to_out(c) for c in conns]


@app.put("/api/discovery/api/connections/{conn_id}", response_model=ApiConnectionOut)
def update_api_connection(conn_id: int, payload: ApiConnectionUpdate, db: Session = Depends(get_db)):
    conn = db.query(ApiConnection).filter(ApiConnection.id == conn_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="API connection not found")
    if payload.base_url is not None:
        conn.base_url = payload.base_url.strip()
    if payload.is_enabled is not None:
        conn.is_enabled = payload.is_enabled
    if payload.notes is not None:
        conn.notes = payload.notes
    if payload.api_key_input is not None:
        raw = payload.api_key_input.strip()
        if raw == "":
            conn.api_key_preview = ""
            conn.status = "Demo Mode"
        else:
            masked = ("*" * max(0, len(raw) - 4)) + raw[-4:] if len(raw) > 4 else "****"
            conn.api_key_preview = masked
            conn.status = "Key Saved (No Live Handshake)"
    conn.last_checked = datetime.now(timezone.utc)
    db.commit()
    db.refresh(conn)
    return _conn_to_out(conn)


@app.post("/api/discovery/api/search")
def search_api_buyers(payload: ApiSearchRequest, db: Session = Depends(get_db)):
    conn = db.query(ApiConnection).filter(ApiConnection.provider_name == payload.provider_name).first()
    candidates = generate_demo_api_candidates(
        db=db,
        provider_name=payload.provider_name,
        product_category=payload.product_category,
        country=payload.country,
        limit=payload.limit,
    )
    duplicates = sum(1 for c in candidates if c["is_duplicate"])
    invalid = sum(1 for c in candidates if c["validation_issues"])

    return {
        "mode": "demo",
        "is_live_api": False,
        "provider_name": payload.provider_name,
        "provider_status": _conn_to_out(conn).status if conn else "Demo Mode",
        "notice": (
            f"External API credentials for {payload.provider_name} are not connected to a live endpoint. "
            "Showing clearly labeled DEMO DATA results so you can test validation, duplicate detection, and import workflows."
        ),
        "summary": {
            "fetched": len(candidates),
            "duplicates": duplicates,
            "with_validation_issues": invalid,
            "ready_to_import": sum(1 for c in candidates if not c["is_duplicate"] and c["email_verification_status"] != "Invalid"),
        },
        "results": candidates,
    }


@app.post("/api/discovery/api/import")
def import_api_buyers(payload: ApiImportRequest, db: Session = Depends(get_db)):
    imported = 0
    duplicates_skipped = 0
    invalid_skipped = 0
    imported_ids: List[int] = []

    for rec in payload.records:
        v_status, v_note = validate_email_syntax(rec.email)
        if payload.skip_invalid and v_status == "Invalid":
            invalid_skipped += 1
            continue

        dup = check_duplicate_buyer(db, rec.company_name, rec.country, rec.email)
        if dup and payload.skip_duplicates:
            duplicates_skipped += 1
            continue

        buyer = Buyer(
            company_name=rec.company_name.strip(),
            contact_person=rec.contact_person.strip(),
            country=rec.country.strip(),
            city=rec.city.strip(),
            product_category=rec.product_category.strip(),
            business_website=rec.business_website.strip(),
            email=rec.email.strip(),
            phone=rec.phone.strip(),
            linkedin_url=rec.linkedin_url.strip(),
            discovery_source=rec.discovery_source or "API Discovery",
            email_verification_status=v_status,
            verification_note=v_note,
            outreach_status="Not Contacted",
            notes=rec.notes or f"Imported via {payload.provider_name} (DEMO DATA mode).",
            is_demo=True,
        )
        db.add(buyer)
        db.flush()
        imported_ids.append(buyer.id)
        imported += 1

    log = ApiImportLog(
        provider_name=payload.provider_name,
        query_product=payload.query_product,
        query_country=payload.query_country,
        mode="demo",
        fetched_count=len(payload.records),
        imported_count=imported,
        duplicate_count=duplicates_skipped,
        invalid_count=invalid_skipped,
    )
    db.add(log)
    db.commit()

    return {
        "imported_count": imported,
        "duplicate_count": duplicates_skipped,
        "invalid_skipped": invalid_skipped,
        "imported_ids": imported_ids,
        "log_id": log.id,
    }


@app.get("/api/discovery/api/imports")
def list_api_imports(db: Session = Depends(get_db)):
    logs = db.query(ApiImportLog).order_by(desc(ApiImportLog.created_at)).limit(25).all()
    return [
        {
            "id": l.id,
            "provider_name": l.provider_name,
            "query_product": l.query_product,
            "query_country": l.query_country,
            "mode": l.mode,
            "fetched_count": l.fetched_count,
            "imported_count": l.imported_count,
            "duplicate_count": l.duplicate_count,
            "invalid_count": l.invalid_count,
            "created_at": l.created_at,
        }
        for l in logs
    ]


# ---------------------------------------------------------------------------
# Email Verification, Templates & Outreach
# ---------------------------------------------------------------------------
@app.get("/api/email/gmail-status")
def gmail_status():
    return get_gmail_status()


@app.post("/api/email/verify")
def verify_emails(payload: EmailVerifyRequest, db: Session = Depends(get_db)):
    if payload.email is not None:
        status, note = validate_email_syntax(payload.email)
        return {
            "email": payload.email,
            "status": status,
            "note": note,
            "live_smtp_connected": False,
        }

    q = db.query(Buyer)
    if payload.buyer_ids:
        q = q.filter(Buyer.id.in_(payload.buyer_ids))
    buyers = q.all()
    counts = {"Verified": 0, "Unverified": 0, "Invalid": 0, "Pending": 0}
    for b in buyers:
        status, note = validate_email_syntax(b.email)
        b.email_verification_status = status
        b.verification_note = note
        counts[status] = counts.get(status, 0) + 1
    db.commit()
    return {
        "checked_count": len(buyers),
        "counts": counts,
        "live_smtp_connected": False,
        "note": "Performed local syntax, role-based, and disposable-domain verification. Connect a verifier API key for live MX/SMTP checks.",
    }


@app.get("/api/email/templates", response_model=List[EmailTemplateOut])
def list_templates(db: Session = Depends(get_db)):
    return db.query(EmailTemplate).order_by(desc(EmailTemplate.updated_at)).all()


@app.post("/api/email/templates", response_model=EmailTemplateOut, status_code=201)
def create_template(payload: EmailTemplateCreate, db: Session = Depends(get_db)):
    existing = db.query(EmailTemplate).filter(EmailTemplate.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Template with this name already exists")
    tpl = EmailTemplate(**payload.model_dump(), is_demo=False)
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


@app.put("/api/email/templates/{template_id}", response_model=EmailTemplateOut)
def update_template(template_id: int, payload: EmailTemplateUpdate, db: Session = Depends(get_db)):
    tpl = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(tpl, k, v)
    tpl.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(tpl)
    return tpl


@app.delete("/api/email/templates/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    tpl = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    db.delete(tpl)
    db.commit()
    return {"deleted": True, "id": template_id}


@app.post("/api/email/render")
def render_emails(payload: RenderEmailRequest, db: Session = Depends(get_db)):
    tpl = db.query(EmailTemplate).filter(EmailTemplate.id == payload.template_id).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    buyers = db.query(Buyer).filter(Buyer.id.in_(payload.buyer_ids)).all()
    previews = []
    for b in buyers:
        previews.append({
            "buyer_id": b.id,
            "company_name": b.company_name,
            "contact_person": b.contact_person,
            "email": b.email,
            "verification_status": b.email_verification_status,
            "subject": render_template_text(tpl.subject, b, payload.sender_name, payload.sender_company),
            "body": render_template_text(tpl.body, b, payload.sender_name, payload.sender_company),
        })
    return {"template_name": tpl.name, "gmail_api": get_gmail_status(), "previews": previews}


@app.post("/api/email/outreach")
def record_outreach(payload: OutreachActionRequest, db: Session = Depends(get_db)):
    if not payload.buyer_ids:
        raise HTTPException(status_code=400, detail="Select at least one buyer")
    buyers = db.query(Buyer).filter(Buyer.id.in_(payload.buyer_ids)).all()
    for b in buyers:
        b.outreach_status = payload.status
        if payload.follow_up_date is not None:
            b.follow_up_date = payload.follow_up_date or None
        b.updated_at = datetime.now(timezone.utc)
        db.add(OutreachLog(
            buyer_id=b.id,
            template_id=payload.template_id,
            channel=payload.channel,
            subject=payload.subject or f"Outreach update ({payload.status})",
            status=payload.status,
            notes=payload.notes,
        ))
    db.commit()
    return {
        "updated_count": len(buyers),
        "status": payload.status,
        "gmail_connected": get_gmail_status()["connected"],
    }


@app.get("/api/email/outreach-logs", response_model=List[OutreachLogOut])
def list_outreach_logs(limit: int = Query(30, ge=1, le=200), db: Session = Depends(get_db)):
    logs = db.query(OutreachLog).order_by(desc(OutreachLog.sent_at)).limit(limit).all()
    results = []
    for l in logs:
        results.append(OutreachLogOut(
            id=l.id,
            buyer_id=l.buyer_id,
            company_name=l.buyer.company_name if l.buyer else "",
            email=l.buyer.email if l.buyer else "",
            template_id=l.template_id,
            channel=l.channel,
            subject=l.subject,
            status=l.status,
            notes=l.notes,
            sent_at=l.sent_at,
        ))
    return results


@app.get("/api/email/follow-ups", response_model=List[BuyerOut])
def list_follow_ups(db: Session = Depends(get_db)):
    return (
        db.query(Buyer)
        .filter((Buyer.outreach_status == "Follow-Up Needed") | (Buyer.follow_up_date.isnot(None)))
        .order_by(asc(Buyer.follow_up_date), desc(Buyer.updated_at))
        .all()
    )


# ---------------------------------------------------------------------------
# Reports & Excel / CSV Exports
# ---------------------------------------------------------------------------
@app.get("/api/reports/{report_type}")
def get_report(
    report_type: str,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    if report_type not in ("country", "product", "verification", "outreach"):
        raise HTTPException(status_code=400, detail="Invalid report type")
    buyers = apply_buyer_filters(
        db.query(Buyer),
        country=country,
        product_category=product_category,
        source=source,
        verification_status=verification_status,
        outreach_status=outreach_status,
    ).all()
    return {
        "report_type": report_type,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(buyers),
        "rows": build_report_rows(buyers, report_type),
    }


@app.get("/api/export/buyers.csv")
def export_buyers_csv(
    search: Optional[str] = None,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    buyers = apply_buyer_filters(
        db.query(Buyer),
        search=search,
        country=country,
        product_category=product_category,
        source=source,
        verification_status=verification_status,
        outreach_status=outreach_status,
    ).order_by(desc(Buyer.created_at)).all()
    df = buyers_to_dataframe(buyers)
    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="exportplus_buyers_demo.csv"'},
    )


@app.get("/api/export/buyers.xlsx")
def export_buyers_xlsx(
    search: Optional[str] = None,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    buyers = apply_buyer_filters(
        db.query(Buyer),
        search=search,
        country=country,
        product_category=product_category,
        source=source,
        verification_status=verification_status,
        outreach_status=outreach_status,
    ).order_by(desc(Buyer.created_at)).all()
    xlsx_bytes = build_buyers_excel_bytes(buyers)
    return StreamingResponse(
        io.BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="exportplus_buyers_report_demo.xlsx"'},
    )


@app.get("/api/export/report/{report_type}.csv")
def export_report_csv(report_type: str, db: Session = Depends(get_db)):
    if report_type not in ("country", "product", "verification", "outreach"):
        raise HTTPException(status_code=400, detail="Invalid report type")
    buyers = db.query(Buyer).all()
    rows = build_report_rows(buyers, report_type)
    csv_bytes = pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="exportplus_{report_type}_report.csv"'},
    )


@app.get("/api/export/report/{report_type}.xlsx")
def export_report_xlsx(report_type: str, db: Session = Depends(get_db)):
    if report_type not in ("country", "product", "verification", "outreach"):
        raise HTTPException(status_code=400, detail="Invalid report type")
    buyers = db.query(Buyer).all()
    xlsx_bytes = build_report_excel_bytes(buyers, report_type)
    return StreamingResponse(
        io.BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="exportplus_{report_type}_report.xlsx"'},
    )


@app.post("/api/export/email-drafts.csv")
def export_email_drafts_csv(payload: RenderEmailRequest, db: Session = Depends(get_db)):
    tpl = db.query(EmailTemplate).filter(EmailTemplate.id == payload.template_id).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    buyers = db.query(Buyer).filter(Buyer.id.in_(payload.buyer_ids)).all()
    rows = []
    for b in buyers:
        rows.append({
            "Buyer ID": b.id,
            "Company Name": b.company_name,
            "Contact Person": b.contact_person,
            "To Email": b.email,
            "Verification Status": b.email_verification_status,
            "Country": b.country,
            "Product Category": b.product_category,
            "Subject": render_template_text(tpl.subject, b, payload.sender_name, payload.sender_company),
            "Body": render_template_text(tpl.body, b, payload.sender_name, payload.sender_company),
            "Data Label": "DEMO DATA" if b.is_demo else "USER ENTERED",
        })
    csv_bytes = pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="exportplus_email_drafts.csv"'},
    )
