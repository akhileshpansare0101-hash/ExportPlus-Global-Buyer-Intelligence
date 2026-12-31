import io
import os
import random
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy.orm import Session

from models import Buyer

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
ROLE_PREFIXES = {"info", "sales", "contact", "admin", "support", "hello", "office", "inquiry", "enquiries"}
DISPOSABLE_DOMAINS = {"mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com", "throwaway.email"}

DEMO_CITY_MAP = {
    "United States": ["New York", "Houston", "Chicago", "Los Angeles", "Newark"],
    "United Kingdom": ["London", "Birmingham", "Manchester", "Bristol"],
    "Germany": ["Hamburg", "Frankfurt", "Munich", "Bremen"],
    "UAE": ["Dubai", "Abu Dhabi", "Sharjah"],
    "Canada": ["Toronto", "Vancouver", "Montreal"],
    "Australia": ["Sydney", "Melbourne", "Brisbane"],
    "Netherlands": ["Rotterdam", "Amsterdam", "Utrecht"],
    "France": ["Paris", "Marseille", "Lyon"],
    "Singapore": ["Singapore"],
    "Japan": ["Tokyo", "Osaka", "Yokohama"],
    "Saudi Arabia": ["Jeddah", "Riyadh", "Dammam"],
    "Italy": ["Milan", "Genoa", "Turin"],
}

DEMO_COMPANY_PREFIXES = [
    "Harborline", "Meridian", "Continental", "Pacific Crest", "Nordic Gate",
    "Atlas Trade", "Silverport", "Crestview", "GlobalLink", "Crownway",
    "Emerald Bay", "Westgate", "EuroBridge", "SummitLine", "BlueAnchor",
    "PrimeSource", "Sunridge", "Clearwater", "Northstar", "Vanguard",
]

DEMO_COMPANY_SUFFIXES = [
    "Imports LLC", "Trading Co.", "Distributors Ltd", "Sourcing GmbH",
    "Global Supply", "Wholesale Group", "Procurement Partners", "Merchants Inc.",
]

DEMO_FIRST_NAMES = [
    "Sarah", "Daniel", "Elena", "Marcus", "Hannah", "Omar", "Claire", "Hiroshi",
    "Lucas", "Priya", "Nadia", "Thomas", "Rachel", "David", "Sophie", "Tariq",
]

DEMO_LAST_NAMES = [
    "Bennett", "Keller", "Lindqvist", "Patel", "Al-Mansoor", "Moreau", "Sato",
    "Fischer", "Thompson", "Garcia", "Brooks", "Rossi", "Rahman", "Carter",
]


def validate_email_syntax(email: str) -> Tuple[str, str]:
    """
    Validates email format locally (syntax, disposable domain, role-based notice).
    Honestly notes that SMTP/MX external verification is not connected.
    """
    cleaned = (email or "").strip()
    if not cleaned:
        return "Invalid", "Missing email address"
    if not EMAIL_REGEX.match(cleaned):
        return "Invalid", "Invalid email format (syntax check failed)"

    local_part, domain = cleaned.rsplit("@", 1)
    domain_lower = domain.lower()

    if domain_lower in DISPOSABLE_DOMAINS:
        return "Invalid", f"Disposable domain detected ({domain_lower})"
    if domain_lower.endswith(".example"):
        if local_part.lower() in ROLE_PREFIXES:
            return "Unverified", "Role-based demo address (.example) — syntax valid only"
        return "Verified", "Demo syntax check passed (.example RFC-2606 domain)"
    if local_part.lower() in ROLE_PREFIXES:
        return "Pending", "Valid syntax, role-based inbox (no live SMTP verifier connected)"
    return "Pending", "Valid syntax — connect external verifier API for live MX/SMTP check"


def normalize_company_key(company_name: str, country: str) -> str:
    name = re.sub(r"[^a-z0-9]", "", (company_name or "").lower())
    ctry = re.sub(r"[^a-z0-9]", "", (country or "").lower())
    return f"{name}|{ctry}"


def check_duplicate_buyer(db: Session, company_name: str, country: str, email: str) -> Optional[Buyer]:
    if email and email.strip():
        existing_email = (
            db.query(Buyer)
            .filter(Buyer.email.ilike(email.strip()))
            .first()
        )
        if existing_email:
            return existing_email

    target_key = normalize_company_key(company_name, country)
    same_country = db.query(Buyer).filter(Buyer.country.ilike(country.strip())).all()
    for b in same_country:
        if normalize_company_key(b.company_name, b.country) == target_key:
            return b
    return None


def generate_demo_api_candidates(
    db: Session,
    provider_name: str,
    product_category: str,
    country: str,
    limit: int = 8,
) -> List[Dict]:
    """
    Produces clearly synthetic DEMO discovery records for API Discovery mode when
    external API credentials are not configured. Includes realistic validation
    and duplicate-detection flags so users can test the full import pipeline.
    """
    existing_buyers = db.query(Buyer).filter(Buyer.country.ilike(country)).all()
    cities = DEMO_CITY_MAP.get(country, ["Capital City", "Port District", "Trade Center"])
    slug_country = re.sub(r"[^a-z0-9]", "", country.lower())[:8] or "global"
    slug_product = re.sub(r"[^a-z0-9]", "", product_category.lower())[:10] or "goods"

    rng = random.Random(f"{provider_name}|{product_category}|{country}|{len(existing_buyers)}")
    candidates: List[Dict] = []

    for i in range(limit):
        # Intentionally include 1 duplicate if existing buyers exist in this country
        if i == 1 and existing_buyers:
            dup = existing_buyers[0]
            validation_status, validation_note = validate_email_syntax(dup.email)
            candidates.append({
                "temp_id": f"demo-{i+1}",
                "company_name": dup.company_name,
                "contact_person": dup.contact_person,
                "country": dup.country,
                "city": dup.city,
                "product_category": dup.product_category,
                "business_website": dup.business_website,
                "email": dup.email,
                "phone": dup.phone,
                "linkedin_url": dup.linkedin_url,
                "discovery_source": "API Discovery",
                "email_verification_status": validation_status,
                "verification_note": validation_note,
                "notes": f"DEMO API search hit via {provider_name} (matches existing buyer).",
                "is_duplicate": True,
                "duplicate_reason": f"Matches existing Buyer #{dup.id} ({dup.company_name})",
                "validation_issues": [],
                "is_demo": True,
            })
            continue

        prefix = DEMO_COMPANY_PREFIXES[(i * 3 + rng.randint(0, 6)) % len(DEMO_COMPANY_PREFIXES)]
        suffix = DEMO_COMPANY_SUFFIXES[(i + rng.randint(0, 3)) % len(DEMO_COMPANY_SUFFIXES)]
        company_name = f"{prefix} {suffix}"
        first = DEMO_FIRST_NAMES[(i * 2 + rng.randint(0, 5)) % len(DEMO_FIRST_NAMES)]
        last = DEMO_LAST_NAMES[(i * 3 + rng.randint(0, 4)) % len(DEMO_LAST_NAMES)]
        contact_person = f"{first} {last}"
        city = cities[i % len(cities)]
        domain_base = f"{prefix.lower().replace(' ', '')}-{slug_country}{i+1}"

        # Intentionally inject 1 malformed email so data validation UI is demonstrable
        issues: List[str] = []
        if i == 3 and limit >= 4:
            email = f"{first.lower()}.{last.lower()}@{domain_base}"  # Missing TLD
            phone = ""
            issues.append("Invalid email format (missing TLD)")
            issues.append("Missing phone number")
        elif i == 5 and limit >= 6:
            email = f"info@{domain_base}-demo.example"
            phone = f"+1-555-{rng.randint(100,999)}-{rng.randint(1000,9999)}"
            issues.append("Role-based inbox (info@)")
        else:
            email = f"{first.lower()}.{last.lower()}@{domain_base}-demo.example"
            phone = f"+1-555-{rng.randint(100,999)}-{rng.randint(1000,9999)}"

        v_status, v_note = validate_email_syntax(email)
        dup_match = check_duplicate_buyer(db, company_name, country, email)
        if dup_match:
            dup_reason = f"Matches existing Buyer #{dup_match.id} ({dup_match.company_name})"
            is_dup = True
        else:
            dup_reason = ""
            is_dup = False

        candidates.append({
            "temp_id": f"demo-{i+1}",
            "company_name": company_name,
            "contact_person": contact_person,
            "country": country,
            "city": city,
            "product_category": product_category,
            "business_website": f"https://www.{domain_base}-demo.example",
            "email": email,
            "phone": phone,
            "linkedin_url": f"https://www.linkedin.com/company/{domain_base}-demo",
            "discovery_source": "API Discovery",
            "email_verification_status": v_status,
            "verification_note": v_note,
            "notes": f"DEMO DATA record simulated for {provider_name} ({slug_product} / {country}). Not a live API result.",
            "is_duplicate": is_dup,
            "duplicate_reason": dup_reason,
            "validation_issues": issues,
            "is_demo": True,
        })

    return candidates


def get_gmail_status() -> Dict:
    client_id = os.getenv("GMAIL_CLIENT_ID", "").strip()
    creds_path = os.getenv("GMAIL_CREDENTIALS_PATH", "").strip()
    token_path = os.getenv("GMAIL_TOKEN_PATH", "").strip()
    connected = bool(client_id and creds_path and os.path.exists(creds_path) and token_path and os.path.exists(token_path))
    return {
        "connected": connected,
        "status": "Connected" if connected else "Not Configured (Draft/Export Mode)",
        "mode": "gmail_api" if connected else "draft_export",
        "env_vars_checked": ["GMAIL_CLIENT_ID", "GMAIL_CREDENTIALS_PATH", "GMAIL_TOKEN_PATH"],
        "message": (
            "Gmail API credentials detected and ready for authorized outreach."
            if connected
            else "Gmail API is not configured. Use personalized email previews, mailto links, CSV draft exports, and manual status tracking."
        ),
    }


def apply_buyer_filters(
    query,
    search: Optional[str] = None,
    country: Optional[str] = None,
    product_category: Optional[str] = None,
    source: Optional[str] = None,
    verification_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
):
    from sqlalchemy import or_

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Buyer.company_name.ilike(term),
                Buyer.contact_person.ilike(term),
                Buyer.email.ilike(term),
                Buyer.country.ilike(term),
                Buyer.city.ilike(term),
                Buyer.product_category.ilike(term),
                Buyer.discovery_source.ilike(term),
            )
        )
    if country and country != "All":
        query = query.filter(Buyer.country == country)
    if product_category and product_category != "All":
        query = query.filter(Buyer.product_category == product_category)
    if source and source != "All":
        query = query.filter(Buyer.discovery_source == source)
    if verification_status and verification_status != "All":
        query = query.filter(Buyer.email_verification_status == verification_status)
    if outreach_status and outreach_status != "All":
        query = query.filter(Buyer.outreach_status == outreach_status)
    return query


def buyers_to_dataframe(buyers: List[Buyer]) -> pd.DataFrame:
    rows = []
    for b in buyers:
        rows.append({
            "ID": b.id,
            "Company Name": b.company_name,
            "Contact Person": b.contact_person,
            "Country": b.country,
            "City": b.city,
            "Product Category": b.product_category,
            "Business Website": b.business_website,
            "Email Address": b.email,
            "Phone Number": b.phone,
            "LinkedIn Profile": b.linkedin_url,
            "Discovery Source": b.discovery_source,
            "Email Verification": b.email_verification_status,
            "Verification Note": b.verification_note,
            "Outreach Status": b.outreach_status,
            "Follow-Up Date": b.follow_up_date or "",
            "Notes": b.notes,
            "Data Label": "DEMO DATA" if b.is_demo else "USER ENTERED",
            "Created At": b.created_at.strftime("%Y-%m-%d %H:%M") if b.created_at else "",
        })
    if not rows:
        return pd.DataFrame(columns=[
            "ID", "Company Name", "Contact Person", "Country", "City",
            "Product Category", "Business Website", "Email Address", "Phone Number",
            "LinkedIn Profile", "Discovery Source", "Email Verification",
            "Verification Note", "Outreach Status", "Follow-Up Date", "Notes",
            "Data Label", "Created At",
        ])
    return pd.DataFrame(rows)


def build_analytics_summary(buyers: List[Buyer]) -> Dict:
    df = buyers_to_dataframe(buyers)
    total = int(len(df))
    if total == 0:
        return {
            "kpis": {
                "total_buyers": 0,
                "verified_emails": 0,
                "unverified_emails": 0,
                "invalid_emails": 0,
                "pending_emails": 0,
                "contacted_buyers": 0,
                "responses_received": 0,
                "interested_buyers": 0,
                "follow_up_due": 0,
                "verification_rate": 0.0,
                "response_rate": 0.0,
                "interest_rate": 0.0,
            },
            "by_country": [],
            "by_source": [],
            "by_product": [],
            "by_verification": [],
            "by_outreach": [],
            "outreach_funnel": [],
            "monthly_trend": [],
            "filter_options": {
                "countries": [],
                "product_categories": [],
                "sources": [],
                "verification_statuses": [],
                "outreach_statuses": [],
            },
        }

    verified = int((df["Email Verification"] == "Verified").sum())
    unverified = int((df["Email Verification"] == "Unverified").sum())
    invalid = int((df["Email Verification"] == "Invalid").sum())
    pending = int((df["Email Verification"] == "Pending").sum())

    contacted_mask = df["Outreach Status"].isin(["Sent", "Follow-Up Needed", "Replied", "Interested", "Not Interested"])
    contacted = int(contacted_mask.sum())
    responses = int(df["Outreach Status"].isin(["Replied", "Interested", "Not Interested"]).sum())
    interested = int((df["Outreach Status"] == "Interested").sum())
    follow_up_due = int((df["Outreach Status"] == "Follow-Up Needed").sum())

    def group_counts(col: str, top_n: Optional[int] = None) -> List[Dict]:
        vc = df[col].value_counts()
        if top_n:
            vc = vc.head(top_n)
        return [{"name": str(k), "value": int(v), "share": round(float(v) / total * 100, 1)} for k, v in vc.items()]

    # Monthly trend using created_at month
    df["Month"] = pd.to_datetime(df["Created At"], errors="coerce").dt.strftime("%Y-%m")
    trend_df = (
        df.groupby("Month", dropna=True)
        .agg(
            discovered=("ID", "count"),
            verified=("Email Verification", lambda s: int((s == "Verified").sum())),
            contacted=("Outreach Status", lambda s: int(s.isin(["Sent", "Follow-Up Needed", "Replied", "Interested", "Not Interested"]).sum())),
        )
        .reset_index()
        .sort_values("Month")
    )
    monthly_trend = trend_df.to_dict(orient="records")

    outreach_funnel = [
        {"stage": "Discovered", "count": total},
        {"stage": "Verified Email", "count": verified},
        {"stage": "Contacted", "count": contacted},
        {"stage": "Replied", "count": responses},
        {"stage": "Interested", "count": interested},
    ]

    return {
        "kpis": {
            "total_buyers": total,
            "verified_emails": verified,
            "unverified_emails": unverified + pending,
            "invalid_emails": invalid,
            "pending_emails": pending,
            "contacted_buyers": contacted,
            "responses_received": responses,
            "interested_buyers": interested,
            "follow_up_due": follow_up_due,
            "verification_rate": round(verified / total * 100, 1),
            "response_rate": round(responses / contacted * 100, 1) if contacted else 0.0,
            "interest_rate": round(interested / contacted * 100, 1) if contacted else 0.0,
        },
        "by_country": group_counts("Country", top_n=12),
        "by_source": group_counts("Discovery Source"),
        "by_product": group_counts("Product Category", top_n=10),
        "by_verification": group_counts("Email Verification"),
        "by_outreach": group_counts("Outreach Status"),
        "outreach_funnel": outreach_funnel,
        "monthly_trend": monthly_trend,
        "filter_options": {
            "countries": sorted(df["Country"].dropna().unique().tolist()),
            "product_categories": sorted(df["Product Category"].dropna().unique().tolist()),
            "sources": sorted(df["Discovery Source"].dropna().unique().tolist()),
            "verification_statuses": sorted(df["Email Verification"].dropna().unique().tolist()),
            "outreach_statuses": sorted(df["Outreach Status"].dropna().unique().tolist()),
        },
    }


def build_report_rows(buyers: List[Buyer], report_type: str) -> List[Dict]:
    df = buyers_to_dataframe(buyers)
    if df.empty:
        return []

    if report_type == "country":
        grouped = df.groupby("Country").agg(
            total_buyers=("ID", "count"),
            verified_emails=("Email Verification", lambda s: int((s == "Verified").sum())),
            contacted=("Outreach Status", lambda s: int(s.isin(["Sent", "Follow-Up Needed", "Replied", "Interested", "Not Interested"]).sum())),
            replied=("Outreach Status", lambda s: int(s.isin(["Replied", "Interested", "Not Interested"]).sum())),
            interested=("Outreach Status", lambda s: int((s == "Interested").sum())),
            top_product=("Product Category", lambda s: s.mode().iloc[0] if not s.mode().empty else ""),
        ).reset_index().sort_values("total_buyers", ascending=False)
        grouped["verification_rate"] = (grouped["verified_emails"] / grouped["total_buyers"] * 100).round(1)
        grouped["response_rate"] = grouped.apply(
            lambda r: round(r["replied"] / r["contacted"] * 100, 1) if r["contacted"] else 0.0, axis=1
        )
        return grouped.rename(columns={"Country": "dimension"}).to_dict(orient="records")

    if report_type == "product":
        grouped = df.groupby("Product Category").agg(
            total_buyers=("ID", "count"),
            countries_covered=("Country", "nunique"),
            verified_emails=("Email Verification", lambda s: int((s == "Verified").sum())),
            contacted=("Outreach Status", lambda s: int(s.isin(["Sent", "Follow-Up Needed", "Replied", "Interested", "Not Interested"]).sum())),
            interested=("Outreach Status", lambda s: int((s == "Interested").sum())),
            top_source=("Discovery Source", lambda s: s.mode().iloc[0] if not s.mode().empty else ""),
        ).reset_index().sort_values("total_buyers", ascending=False)
        grouped["verification_rate"] = (grouped["verified_emails"] / grouped["total_buyers"] * 100).round(1)
        return grouped.rename(columns={"Product Category": "dimension"}).to_dict(orient="records")

    if report_type == "verification":
        total = len(df)
        grouped = df.groupby("Email Verification").agg(
            total_buyers=("ID", "count"),
            contacted=("Outreach Status", lambda s: int(s.isin(["Sent", "Follow-Up Needed", "Replied", "Interested", "Not Interested"]).sum())),
            interested=("Outreach Status", lambda s: int((s == "Interested").sum())),
            top_source=("Discovery Source", lambda s: s.mode().iloc[0] if not s.mode().empty else ""),
        ).reset_index().sort_values("total_buyers", ascending=False)
        grouped["share_pct"] = (grouped["total_buyers"] / total * 100).round(1)
        return grouped.rename(columns={"Email Verification": "dimension"}).to_dict(orient="records")

    if report_type == "outreach":
        total = len(df)
        grouped = df.groupby("Outreach Status").agg(
            total_buyers=("ID", "count"),
            verified_emails=("Email Verification", lambda s: int((s == "Verified").sum())),
            countries_covered=("Country", "nunique"),
            top_source=("Discovery Source", lambda s: s.mode().iloc[0] if not s.mode().empty else ""),
        ).reset_index().sort_values("total_buyers", ascending=False)
        grouped["share_pct"] = (grouped["total_buyers"] / total * 100).round(1)
        return grouped.rename(columns={"Outreach Status": "dimension"}).to_dict(orient="records")

    raise ValueError(f"Unsupported report type: {report_type}")


def style_worksheet(ws, header_color: str = "1E3A5F"):
    fill = PatternFill(start_color=header_color, end_color=header_color, fill_type="solid")
    font = Font(color="FFFFFF", bold=True, size=10)
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for col in ws.columns:
        max_len = 12
        col_letter = col[0].column_letter
        for cell in col[:200]:
            val = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, min(len(val) + 2, 42))
        ws.column_dimensions[col_letter].width = max_len


def build_buyers_excel_bytes(buyers: List[Buyer]) -> bytes:
    df = buyers_to_dataframe(buyers)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Buyers (DEMO)", index=False)
        for sheet_name, rtype in [
            ("Country Report", "country"),
            ("Product Report", "product"),
            ("Email Verification", "verification"),
            ("Outreach Summary", "outreach"),
        ]:
            rows = build_report_rows(buyers, rtype)
            pd.DataFrame(rows).to_excel(writer, sheet_name=sheet_name, index=False)

        for ws in writer.book.worksheets:
            style_worksheet(ws)
    buf.seek(0)
    return buf.read()


def build_report_excel_bytes(buyers: List[Buyer], report_type: str) -> bytes:
    rows = build_report_rows(buyers, report_type)
    df = pd.DataFrame(rows)
    buf = io.BytesIO()
    sheet_title = f"{report_type.title()} Report"
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet_title, index=False)
        style_worksheet(writer.sheets[sheet_title])
    buf.seek(0)
    return buf.read()


def render_template_text(template_str: str, buyer: Buyer, sender_name: str, sender_company: str) -> str:
    replacements = {
        "{{contact_person}}": buyer.contact_person or "Procurement Team",
        "{{company_name}}": buyer.company_name,
        "{{country}}": buyer.country,
        "{{city}}": buyer.city or buyer.country,
        "{{product_category}}": buyer.product_category,
        "{{sender_name}}": sender_name,
        "{{sender_company}}": sender_company,
    }
    output = template_str
    for key, val in replacements.items():
        output = output.replace(key, val)
    return output
