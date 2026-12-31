from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from models import ApiConnection, ApiImportLog, Buyer, EmailTemplate, OutreachLog

DEMO_BUYERS = [
    # United States
    ("Harborview Spice Imports LLC", "Rachel Bennett", "United States", "Houston", "Spices & Herbs", "ImportYeti", "Verified", "Interested", "2027-01-05"),
    ("Liberty Loom Apparel Group", "David Thompson", "United States", "New York", "Textiles & Apparel", "LinkedIn", "Verified", "Replied", "2027-01-03"),
    ("Golden Grain Distributors Inc.", "Marcus Carter", "United States", "Chicago", "Basmati Rice & Grains", "API Discovery", "Verified", "Sent", "2027-01-04"),
    ("Pacific Craft & Decor LLC", "Emily Brooks", "United States", "Los Angeles", "Handicrafts & Home Decor", "ImportYeti", "Unverified", "Follow-Up Needed", "2026-12-29"),
    ("Canyon Ridge Botanicals Co.", "Nathan Foster", "United States", "Denver", "Ayurvedic Products", "Google", "Pending", "Drafted", "2027-01-08"),
    ("IronForge Auto Components USA", "Greg Sullivan", "United States", "Detroit", "Engineering & Auto Parts", "Trade Directory", "Verified", "Sent", "2027-01-06"),
    ("Hudson Valley Tea Traders", "Claire Morales", "United States", "Newark", "Organic Tea & Coffee", "Company Website", "Invalid", "Not Contacted", None),
    ("Summit Wellness Nutrition Inc.", "Kevin Parker", "United States", "Austin", "Pharmaceuticals & Nutraceuticals", "LinkedIn", "Verified", "Interested", "2027-01-02"),

    # United Kingdom
    ("Thames Spice & Pantry Ltd", "Oliver Grant", "United Kingdom", "London", "Spices & Herbs", "ImportYeti", "Verified", "Interested", "2027-01-04"),
    ("Savile Cotton Trading Ltd", "Hannah Hughes", "United Kingdom", "Manchester", "Textiles & Apparel", "LinkedIn", "Verified", "Replied", "2027-01-07"),
    ("Cotswold Heritage Crafts UK", "Sophie Turner", "United Kingdom", "Bristol", "Handicrafts & Home Decor", "Facebook", "Unverified", "Not Contacted", None),
    ("Midlands Leatherworks Ltd", "Liam Fletcher", "United Kingdom", "Birmingham", "Leather Goods", "Trade Directory", "Verified", "Sent", "2027-01-09"),
    ("Albion Royal Rice Importers", "Aisha Khan", "United Kingdom", "London", "Basmati Rice & Grains", "Google", "Pending", "Follow-Up Needed", "2026-12-28"),

    # Germany
    ("Hanseatic Gewurz GmbH", "Lukas Weber", "Germany", "Hamburg", "Spices & Herbs", "API Discovery", "Verified", "Interested", "2027-01-06"),
    ("RheinTextil Sourcing GmbH", "Katrin Fischer", "Germany", "Frankfurt", "Textiles & Apparel", "LinkedIn", "Verified", "Sent", "2027-01-10"),
    ("Bavaria Precision Parts AG", "Stefan Braun", "Germany", "Munich", "Engineering & Auto Parts", "Trade Directory", "Verified", "Replied", "2027-01-05"),
    ("Bremen BioTee Handels GmbH", "Julia Hoffman", "Germany", "Bremen", "Organic Tea & Coffee", "Company Website", "Unverified", "Drafted", None),
    ("NordLeder Wholesale GmbH", "Tobias Richter", "Germany", "Hamburg", "Leather Goods", "Google", "Invalid", "Not Contacted", None),

    # UAE
    ("Al-Bahr Foodstuff Trading LLC", "Omar Al-Mansoor", "UAE", "Dubai", "Basmati Rice & Grains", "Trade Directory", "Verified", "Interested", "2027-01-03"),
    ("Desert Pearl Gems & Jewelry", "Fatima Al-Hashimi", "UAE", "Dubai", "Gems & Jewelry", "LinkedIn", "Verified", "Replied", "2027-01-04"),
    ("Crescent Gulf Apparel Co.", "Tariq Hassan", "UAE", "Sharjah", "Textiles & Apparel", "Facebook", "Verified", "Follow-Up Needed", "2026-12-30"),
    ("Emirates Spice Souk Wholesale", "Zainab Malik", "UAE", "Abu Dhabi", "Spices & Herbs", "Google", "Unverified", "Sent", "2027-01-08"),
    ("Horizon Gulf Pharma LLC", "Faisal Siddiqui", "UAE", "Dubai", "Pharmaceuticals & Nutraceuticals", "API Discovery", "Pending", "Drafted", None),

    # Canada
    ("Maple Leaf Ethnic Foods Ltd", "Priya Sharma", "Canada", "Toronto", "Basmati Rice & Grains", "API Discovery", "Verified", "Sent", "2027-01-05"),
    ("NorthCoast Organic Tea Co.", "Daniel Reed", "Canada", "Vancouver", "Organic Tea & Coffee", "Company Website", "Verified", "Interested", "2027-01-02"),
    ("St. Lawrence Artisan Imports", "Isabelle Roy", "Canada", "Montreal", "Handicrafts & Home Decor", "Facebook", "Unverified", "Not Contacted", None),
    ("GreatLakes Herbal Supply", "Aaron Mitchell", "Canada", "Toronto", "Ayurvedic Products", "Google", "Verified", "Follow-Up Needed", "2026-12-27"),

    # Australia
    ("Southern Cross Textiles Pty", "Charlotte Evans", "Australia", "Sydney", "Textiles & Apparel", "LinkedIn", "Verified", "Replied", "2027-01-06"),
    ("Yarra Valley Spice House", "Jack Wilson", "Australia", "Melbourne", "Spices & Herbs", "ImportYeti", "Verified", "Sent", "2027-01-09"),
    ("Coral Bay Homewares Pty Ltd", "Mia Roberts", "Australia", "Brisbane", "Handicrafts & Home Decor", "Facebook", "Unverified", "Not Interested", None),
    ("OzMotion Engineering Imports", "Noah Clarke", "Australia", "Melbourne", "Engineering & Auto Parts", "Trade Directory", "Pending", "Drafted", None),

    # Netherlands
    ("Rotterdam Bulk Spices BV", "Sander Dijk", "Netherlands", "Rotterdam", "Spices & Herbs", "API Discovery", "Verified", "Interested", "2027-01-04"),
    ("CanalHouse Leather Supply BV", "Anouk Vermeer", "Netherlands", "Amsterdam", "Leather Goods", "Company Website", "Verified", "Sent", "2027-01-07"),
    ("Lowlands Organic Imports BV", "Bram Bakker", "Netherlands", "Utrecht", "Organic Tea & Coffee", "Google", "Unverified", "Follow-Up Needed", "2026-12-30"),

    # France
    ("Maison Coton Paris SAS", "Camille Moreau", "France", "Paris", "Textiles & Apparel", "LinkedIn", "Verified", "Replied", "2027-01-05"),
    ("Marseille Epices Import SARL", "Antoine Laurent", "France", "Marseille", "Spices & Herbs", "Trade Directory", "Pending", "Not Contacted", None),
    ("Lumiere Artisan Bijoux SAS", "Chloe Girard", "France", "Lyon", "Gems & Jewelry", "Facebook", "Invalid", "Not Contacted", None),

    # Singapore
    ("Straits Gateway Trading Pte", "Wei Ming Tan", "Singapore", "Singapore", "Pharmaceuticals & Nutraceuticals", "API Discovery", "Verified", "Interested", "2027-01-03"),
    ("Marina Spice & Grain Pte Ltd", "Nurul Huda", "Singapore", "Singapore", "Basmati Rice & Grains", "Trade Directory", "Verified", "Sent", "2027-01-08"),

    # Japan
    ("Pacific Lotus Tea Trading KK", "Hiroshi Sato", "Japan", "Tokyo", "Organic Tea & Coffee", "Company Website", "Verified", "Interested", "2027-01-04"),
    ("Kansai Leather Craft Co.", "Yuki Tanaka", "Japan", "Osaka", "Leather Goods", "Google", "Pending", "Sent", "2027-01-11"),
    ("Nippon Auto Parts Sourcing KK", "Kenji Watanabe", "Japan", "Yokohama", "Engineering & Auto Parts", "API Discovery", "Verified", "Replied", "2027-01-06"),

    # Saudi Arabia
    ("Red Sea Grains & Foods Est", "Abdullah Al-Qahtani", "Saudi Arabia", "Jeddah", "Basmati Rice & Grains", "Trade Directory", "Verified", "Sent", "2027-01-09"),
    ("Riyadh Herbal Wellness Co.", "Nadia Al-Harbi", "Saudi Arabia", "Riyadh", "Ayurvedic Products", "Google", "Unverified", "Not Contacted", None),

    # Italy
    ("Milano Moda Pelle SRL", "Marco Rossi", "Italy", "Milan", "Leather Goods", "LinkedIn", "Verified", "Interested", "2027-01-05"),
]


def seed_database(db: Session):
    if db.query(Buyer).count() == 0:
        now = datetime.now(timezone.utc)
        for idx, row in enumerate(DEMO_BUYERS):
            company, contact, country, city, product, source, verif, outreach, follow_up = row
            slug = "".join(ch.lower() for ch in company if ch.isalnum())[:16]
            first = contact.split()[0].lower()
            last = contact.split()[-1].lower().replace("-", "")

            if verif == "Invalid":
                email = f"{first}.{last}@{slug}-demo"  # intentionally invalid syntax
                v_note = "Invalid email format (missing TLD) — demo error record"
            elif verif == "Unverified":
                email = f"info@{slug}-demo.example"
                v_note = "Role-based demo address (.example) — syntax valid only"
            elif verif == "Pending":
                email = f"{first}@{slug}-demo.example"
                v_note = "Valid syntax — awaiting external verifier API check"
            else:
                email = f"{first}.{last}@{slug}-demo.example"
                v_note = "Demo syntax check passed (.example RFC-2606 domain)"

            # Spread created_at over past 5 months for realistic trend chart
            days_ago = (idx * 3) % 140
            created = now - timedelta(days=days_ago)

            buyer = Buyer(
                company_name=company,
                contact_person=contact,
                country=country,
                city=city,
                product_category=product,
                business_website=f"https://www.{slug}-demo.example",
                email=email,
                phone=f"+1-555-{100 + (idx * 17) % 899:03d}-{1000 + (idx * 131) % 8999:04d}",
                linkedin_url=f"https://www.linkedin.com/company/{slug}-demo",
                discovery_source=source,
                email_verification_status=verif,
                verification_note=v_note,
                outreach_status=outreach,
                follow_up_date=follow_up,
                notes=f"DEMO DATA record representing a typical {product.lower()} importer in {city}, {country} found via {source}.",
                is_demo=True,
                created_at=created,
                updated_at=created,
            )
            db.add(buyer)
        db.commit()

    if db.query(ApiConnection).count() == 0:
        providers = [
            ("ImportYeti API", "Shipment Data", "https://api.importyeti.com/v1", "IMPORTYETI_API_KEY", "US bill-of-lading customs shipment data lookup. Running in Demo Mode until API key is provided."),
            ("Apollo.io API", "B2B Contacts", "https://api.apollo.io/v1", "APOLLO_API_KEY", "B2B decision-maker contact enrichment. Running in Demo Mode until API key is provided."),
            ("Hunter.io API", "Email Verification", "https://api.hunter.io/v2", "HUNTER_API_KEY", "Domain email discovery and verification. Running in Demo Mode until API key is provided."),
            ("Volza / Panjiva Trade API", "Global Customs", "https://api.trade-provider.example/v1", "TRADE_API_KEY", "Global EXIM buyer shipment records across US, EU, Gulf, and APAC. Running in Demo Mode."),
            ("Custom REST Webhook", "Custom Integration", "", "CUSTOM_BUYER_API_KEY", "Configure any internal CRM or third-party REST endpoint returning buyer JSON arrays."),
        ]
        for name, cat, url, env_key, note in providers:
            db.add(ApiConnection(
                provider_name=name,
                category=cat,
                base_url=url,
                env_key_name=env_key,
                api_key_preview="",
                is_enabled=True,
                status="Demo Mode",
                notes=note,
            ))
        db.commit()

    if db.query(EmailTemplate).count() == 0:
        templates = [
            (
                "Initial Export Introduction",
                "Initial Outreach",
                "Indian {{product_category}} Supply Partnership — {{company_name}}",
                "Hello {{contact_person}},\n\nI came across {{company_name}} while researching leading importers of {{product_category}} in {{country}}. At {{sender_company}}, we connect verified Indian manufacturers with international distributors seeking consistent export quality, reliable lead times, and competitive FOB/CIF pricing.\n\nWould you be open to receiving our latest product catalog, certifications, and sample pricing sheet for {{city}} deliveries?\n\nBest regards,\n{{sender_name}}\n{{sender_company}}",
            ),
            (
                "Follow-Up #1 (Catalog & Pricing)",
                "Follow-Up",
                "Re: {{product_category}} catalog & sample inquiry for {{company_name}}",
                "Hi {{contact_person}},\n\nFollowing up briefly on my earlier note regarding Indian {{product_category}} sourcing for {{company_name}}.\n\nWe currently support importers across {{country}} with flexible MOQ options and export documentation assistance. Happy to share a tailored price sheet or schedule a quick 15-minute intro call this week.\n\nWarm regards,\n{{sender_name}}\n{{sender_company}}",
            ),
            (
                "Sample Shipment Offer",
                "Sample Offer",
                "Ready-to-ship {{product_category}} samples for {{company_name}}",
                "Dear {{contact_person}},\n\nIf {{company_name}} is reviewing new Indian suppliers for the upcoming quarter, we can dispatch a quality-inspection sample kit for {{product_category}} directly to {{city}}, {{country}}.\n\nPlease reply with your preferred specifications or grades, and I will prepare the quotation.\n\nRegards,\n{{sender_name}}\n{{sender_company}}",
            ),
        ]
        for name, cat, subj, body in templates:
            db.add(EmailTemplate(name=name, category=cat, subject=subj, body=body, is_demo=True))
        db.commit()

    if db.query(ApiImportLog).count() == 0:
        now = datetime.now(timezone.utc)
        db.add_all([
            ApiImportLog(
                provider_name="ImportYeti API",
                query_product="Spices & Herbs",
                query_country="United States",
                mode="demo",
                fetched_count=8,
                imported_count=6,
                duplicate_count=1,
                invalid_count=1,
                created_at=now - timedelta(days=9),
            ),
            ApiImportLog(
                provider_name="Apollo.io API",
                query_product="Basmati Rice & Grains",
                query_country="Canada",
                mode="demo",
                fetched_count=6,
                imported_count=5,
                duplicate_count=1,
                invalid_count=0,
                created_at=now - timedelta(days=4),
            ),
        ])
        db.commit()

    if db.query(OutreachLog).count() == 0:
        sample_buyers = db.query(Buyer).filter(
            Buyer.outreach_status.in_(["Sent", "Replied", "Interested"])
        ).limit(8).all()
        first_tpl = db.query(EmailTemplate).first()
        now = datetime.now(timezone.utc)
        for idx, b in enumerate(sample_buyers):
            db.add(OutreachLog(
                buyer_id=b.id,
                template_id=first_tpl.id if first_tpl else None,
                channel="Draft / Export (DEMO)",
                subject=f"Indian {b.product_category} Supply Partnership — {b.company_name}",
                status=b.outreach_status,
                notes="Seeded demo outreach history record.",
                sent_at=now - timedelta(days=(idx + 1) * 2),
            ))
        db.commit()
