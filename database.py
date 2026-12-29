import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from config import settings


class DatabaseManager:
    """SQLite Database Manager for Lead Hunter AI Automation System."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = str(db_path or settings.DATABASE_PATH)
        self.init_db()

    @contextmanager
    def get_conn(self):
        conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self):
        """Create all required tables: leads, outreach_logs, conversations, daily_reports, activity_logs."""
        with self.get_conn() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()

            # 1. LEADS TABLE
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    business_name TEXT NOT NULL,
                    category TEXT DEFAULT '',
                    location TEXT DEFAULT '',
                    phone TEXT DEFAULT '',
                    email TEXT DEFAULT '',
                    website TEXT DEFAULT '',
                    place_url TEXT DEFAULT '',
                    address TEXT DEFAULT '',
                    rating REAL DEFAULT 0.0,
                    reviews_count INTEGER DEFAULT 0,
                    reviews_snippet TEXT DEFAULT '',
                    has_website INTEGER DEFAULT 0,
                    priority TEXT DEFAULT 'MEDIUM',
                    audit_score INTEGER DEFAULT 0,
                    audit_report_json TEXT DEFAULT '{}',
                    draft_email_subject TEXT DEFAULT '',
                    draft_email_body TEXT DEFAULT '',
                    draft_whatsapp_msg TEXT DEFAULT '',
                    email_sent INTEGER DEFAULT 0,
                    whatsapp_sent INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'NEW',
                    is_hot_lead INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

            # 2. OUTREACH LOGS TABLE
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS outreach_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER NOT NULL,
                    channel TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    subject TEXT DEFAULT '',
                    message_body TEXT NOT NULL,
                    delivery_status TEXT DEFAULT 'SENT',
                    error_message TEXT DEFAULT '',
                    sent_date TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (lead_id) REFERENCES leads (id) ON DELETE CASCADE
                )
                """
            )

            # 3. CONVERSATIONS TABLE (24/7 AI Sales Agent & Self-Learning)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER NOT NULL,
                    channel TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    sender_address TEXT DEFAULT '',
                    message_text TEXT NOT NULL,
                    detected_intent TEXT DEFAULT 'GENERAL',
                    external_msg_id TEXT DEFAULT '',
                    learned_insight TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (lead_id) REFERENCES leads (id) ON DELETE CASCADE
                )
                """
            )

            # 4. DAILY REPORTS TABLE (End-of-Day Summary Analytics)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS daily_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_date TEXT UNIQUE NOT NULL,
                    leads_scraped INTEGER DEFAULT 0,
                    high_priority_leads INTEGER DEFAULT 0,
                    emails_sent INTEGER DEFAULT 0,
                    whatsapps_sent INTEGER DEFAULT 0,
                    replies_received INTEGER DEFAULT 0,
                    hot_leads_count INTEGER DEFAULT 0,
                    summary_markdown TEXT DEFAULT '',
                    emailed_to_owner INTEGER DEFAULT 0,
                    whatsapped_to_owner INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )

            # 5. ACTIVITY LOGS TABLE (Live Dashboard Stream)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level TEXT NOT NULL,
                    module TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

            # 6. CUSTOMER PORTAL ORDERS & CALL BOOKINGS TABLE
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS customer_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER DEFAULT 0,
                    business_name TEXT NOT NULL,
                    customer_name TEXT DEFAULT '',
                    customer_email TEXT DEFAULT '',
                    customer_phone TEXT DEFAULT '',
                    selected_package TEXT NOT NULL,
                    budget_range TEXT DEFAULT '',
                    preferred_call_time TEXT DEFAULT '',
                    project_notes TEXT DEFAULT '',
                    status TEXT DEFAULT 'NEW_BOOKING',
                    created_at TEXT NOT NULL
                )
                """
            )

            # 7. AUTOPILOT STATE & LOCATION/CATEGORY ROTATION TABLE
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS autopilot_state (
                    id INTEGER PRIMARY KEY,
                    rotation_index INTEGER DEFAULT 0,
                    current_city TEXT DEFAULT '',
                    current_category TEXT DEFAULT '',
                    total_cycles_completed INTEGER DEFAULT 0,
                    last_run_at TEXT DEFAULT '',
                    is_enabled INTEGER DEFAULT 1,
                    daily_quota_target INTEGER DEFAULT 60
                )
                """
            )
            cursor.execute(
                "INSERT OR IGNORE INTO autopilot_state (id, rotation_index, current_city, current_category, total_cycles_completed, is_enabled, daily_quota_target) VALUES (1, 0, 'New York, NY, USA', 'Restaurants', 0, 1, 60)"
            )

            # 8. SCHEMA MIGRATIONS TRACKER
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    id TEXT PRIMARY KEY,
                    applied_at TEXT NOT NULL
                )
                """
            )

            # 9. GLOBAL SUPPRESSION LIST (Opt-outs, Hard Bounces, Manual Imports)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS suppression_list (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT DEFAULT '',
                    domain TEXT DEFAULT '',
                    reason TEXT NOT NULL DEFAULT 'OPT_OUT',
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_suppression_email ON suppression_list(LOWER(email)) WHERE email != '';"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_suppression_domain ON suppression_list(LOWER(domain));"
            )

            # Indexes for fast duplicate lookup & dashboard queries
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_name_phone ON leads(business_name, phone);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_website ON leads(website);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_outreach_sent_date ON outreach_logs(sent_date, channel);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_outreach_recipient ON outreach_logs(LOWER(recipient), channel);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_lead_id ON conversations(lead_id);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_ext_id ON conversations(external_msg_id);")

            # Safe idempotent column migrations on autopilot_state
            ap_cols = {row[1] for row in cursor.execute("PRAGMA table_info(autopilot_state)").fetchall()}
            ap_new_cols = {
                "imap_auth_failed": "INTEGER DEFAULT 0",
                "imap_error_message": "TEXT DEFAULT ''",
                "warmup_start_date": "TEXT DEFAULT ''",
                "outreach_paused_until": "TEXT DEFAULT ''",
                "pause_reason": "TEXT DEFAULT ''",
                "mailbox_rotation_index": "INTEGER DEFAULT 0",
                "health_check_since": "TEXT DEFAULT ''",
            }
            for col_name, col_def in ap_new_cols.items():
                if col_name not in ap_cols:
                    cursor.execute(f"ALTER TABLE autopilot_state ADD COLUMN {col_name} {col_def}")

            # Safe idempotent column migrations on outreach_logs
            ol_cols = {row[1] for row in cursor.execute("PRAGMA table_info(outreach_logs)").fetchall()}
            if "sender_account" not in ol_cols:
                cursor.execute("ALTER TABLE outreach_logs ADD COLUMN sender_account TEXT DEFAULT ''")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_outreach_sender ON outreach_logs(sent_date, LOWER(sender_account));")

            # Safe idempotent column migrations on leads
            existing_cols = {row[1] for row in cursor.execute("PRAGMA table_info(leads)").fetchall()}
            new_columns = {
                "screenshot_desktop": "TEXT DEFAULT ''",
                "screenshot_mobile": "TEXT DEFAULT ''",
                "maps_screenshot": "TEXT DEFAULT ''",
                "owner_report_sent": "INTEGER DEFAULT 0",
                "owner_report_sent_at": "TEXT DEFAULT ''",
                "instagram_url": "TEXT DEFAULT ''",
                "facebook_url": "TEXT DEFAULT ''",
                "contact_form_url": "TEXT DEFAULT ''",
                "buying_signal": "TEXT DEFAULT ''",
                "buying_signal_score": "INTEGER DEFAULT 0",
                "demo_url": "TEXT DEFAULT ''",
                "draft_dm_msg": "TEXT DEFAULT ''",
                "followup_count": "INTEGER DEFAULT 0",
                "last_emailed_at": "TEXT DEFAULT ''",
                "do_not_contact": "INTEGER DEFAULT 0",
                "country": "TEXT DEFAULT ''",
                "language": "TEXT DEFAULT ''",
                "compliance_status": "TEXT DEFAULT ''",
                "compliance_reason": "TEXT DEFAULT ''",
                "lead_score": "INTEGER DEFAULT 0",
                "call_result": "TEXT DEFAULT ''",
                "call_notes": "TEXT DEFAULT ''",
                "last_called_at": "TEXT DEFAULT ''",
                "manual_contacted": "INTEGER DEFAULT 0",
                "manual_contacted_at": "TEXT DEFAULT ''",
            }
            for col_name, col_def in new_columns.items():
                if col_name not in existing_cols:
                    cursor.execute(f"ALTER TABLE leads ADD COLUMN {col_name} {col_def}")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(lead_score DESC);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_email ON leads(LOWER(email));")

            # One-time idempotent backfill for Step 1 follow-up state & sequence completion
            mig_done = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step1_followup_backfill_v1'"
            ).fetchone()
            if not mig_done:
                rows = cursor.execute(
                    """
                    SELECT lead_id, COUNT(*) AS cnt, MAX(created_at) AS max_at
                    FROM outreach_logs
                    WHERE channel = 'EMAIL' AND delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')
                    GROUP BY lead_id
                    """
                ).fetchall()
                for r in rows:
                    cnt = int(r["cnt"] or 0)
                    fcount = max(0, cnt - 1)
                    max_at = r["max_at"] or ""
                    cursor.execute(
                        """
                        UPDATE leads
                        SET followup_count = ?,
                            last_emailed_at = ?,
                            email_sent = CASE WHEN ? > 0 THEN 1 ELSE email_sent END,
                            status = CASE
                                WHEN ? >= 3 AND status = 'CONTACTED' THEN 'SEQUENCE_COMPLETE'
                                ELSE status
                            END
                        WHERE id = ?
                        """,
                        (fcount, max_at, cnt, cnt, r["lead_id"]),
                    )
                cursor.execute(
                    "UPDATE leads SET do_not_contact = 1 WHERE status = 'NOT_INTERESTED'"
                )
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step1_followup_backfill_v1', ?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),),
                )

            # One-time idempotent cleanup of historical auto-reply false positives (e.g. GEORGE Restaurant, London Private Ultrasound)
            mig2 = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step2_reclassify_false_positives_v1'"
            ).fetchone()
            if not mig2:
                auto_patterns = (
                    "%thank you for inquiring%",
                    "%thank you for your email%",
                    "%will contact you within%",
                    "%will respond to you within%",
                    "%out of office%",
                    "%automatic reply%",
                    "%auto-reply%",
                    "%is part of the verity group%",
                )
                for pat in auto_patterns:
                    bad_rows = cursor.execute(
                        "SELECT id, lead_id FROM conversations WHERE sender = 'CLIENT' AND LOWER(message_text) LIKE ? AND detected_intent IN ('HOT_LEAD', 'QUESTION', 'GENERAL')",
                        (pat,),
                    ).fetchall()
                    for br in bad_rows:
                        cursor.execute(
                            "UPDATE conversations SET detected_intent = 'AUTO_REPLY' WHERE id = ?",
                            (br["id"],),
                        )
                        cursor.execute(
                            """
                            UPDATE leads
                            SET is_hot_lead = 0,
                                status = CASE WHEN status IN ('HOT_LEAD', 'REPLIED') THEN 'CONTACTED' ELSE status END
                            WHERE id = ?
                            """,
                            (br["lead_id"],),
                        )
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step2_reclassify_false_positives_v1', ?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),),
                )

            # One-time backfill of country + language for existing leads
            mig3 = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step3_country_lang_backfill_v1'"
            ).fetchone()
            if not mig3:
                from workers.compliance import detect_country_and_language

                rows = cursor.execute(
                    "SELECT id, address, location, website, phone, email FROM leads WHERE country = '' OR language = ''"
                ).fetchall()
                for r in rows:
                    c_code, l_code = detect_country_and_language(
                        address=r["address"] or "",
                        location=r["location"] or "",
                        website=r["website"] or "",
                        phone=r["phone"] or "",
                        email=r["email"] or "",
                    )
                    cursor.execute(
                        "UPDATE leads SET country = ?, language = ? WHERE id = ?",
                        (c_code, l_code, r["id"]),
                    )
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step3_country_lang_backfill_v1', ?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),),
                )

            # One-time backfill of lead_score
            mig4 = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step4_lead_score_backfill_v1'"
            ).fetchone()
            if not mig4:
                from workers.lead_scoring import compute_lead_score

                rows = cursor.execute(
                    "SELECT id, business_name, website, phone, email, rating, reviews_count, audit_report_json FROM leads"
                ).fetchall()
                for r in rows:
                    try:
                        rep = json.loads(r["audit_report_json"] or "{}")
                    except Exception:
                        rep = {}
                    sc, _ = compute_lead_score(dict(r), tech_scan=rep.get("technical_scan"), check_mx=False)
                    cursor.execute("UPDATE leads SET lead_score = ? WHERE id = ?", (sc, r["id"]))
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step4_lead_score_backfill_v1', ?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),),
                )

            # Backfill existing do_not_contact / NOT_INTERESTED / BOUNCED leads into suppression_list
            mig6 = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step6_suppression_backfill_v1'"
            ).fetchone()
            if not mig6:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                dnc_rows = cursor.execute(
                    "SELECT email, status FROM leads WHERE (do_not_contact = 1 OR status IN ('NOT_INTERESTED', 'BOUNCED')) AND email != ''"
                ).fetchall()
                for dr in dnc_rows:
                    em = (dr["email"] or "").strip().lower()
                    dom = em.split("@")[-1] if "@" in em else ""
                    if dom in self._FREEMAIL_DOMAINS:
                        dom = ""
                    reason = "BOUNCE" if dr["status"] == "BOUNCED" else "OPT_OUT"
                    cursor.execute(
                        "INSERT OR IGNORE INTO suppression_list (email, domain, reason, created_at) VALUES (?, ?, ?, ?)",
                        (em, dom, reason, now_str),
                    )
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step6_suppression_backfill_v1', ?)",
                    (now_str,),
                )

            # One-time initialization for Step 7 deliverability warm-up start date & health watermark
            mig7 = cursor.execute(
                "SELECT 1 FROM schema_migrations WHERE id = 'step7_deliverability_init_v1'"
            ).fetchone()
            if not mig7:
                now_dt_init = datetime.now()
                today_init = now_dt_init.strftime("%Y-%m-%d")
                now_ts_init = now_dt_init.strftime("%Y-%m-%d %H:%M:%S")
                has_legacy_logs = cursor.execute("SELECT COUNT(*) FROM outreach_logs").fetchone()[0] > 0
                health_since = now_ts_init if has_legacy_logs else ""
                cursor.execute(
                    """
                    UPDATE autopilot_state
                    SET warmup_start_date = CASE WHEN warmup_start_date = '' THEN ? ELSE warmup_start_date END,
                        health_check_since = CASE WHEN health_check_since = '' THEN ? ELSE health_check_since END,
                        daily_quota_target = CASE WHEN daily_quota_target > 40 THEN 25 ELSE daily_quota_target END
                    WHERE id = 1
                    """,
                    (today_init, health_since),
                )
                cursor.execute(
                    "INSERT INTO schema_migrations (id, applied_at) VALUES ('step7_deliverability_init_v1', ?)",
                    (now_ts_init,),
                )

    # -------------------------------------------------------------------------
    # ACTIVITY LOGGING
    # -------------------------------------------------------------------------
    def log_activity(self, level: str, module: str, message: str) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Clear terminal log line for debugging (safe on Windows consoles without UTF-8)
        line = f"[{now}] [{level.upper():<8}] [{module.upper():<12}] {message}"
        try:
            print(line, flush=True)
        except UnicodeEncodeError:
            print(line.encode("ascii", errors="replace").decode("ascii"), flush=True)
        with self.get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO activity_logs (level, module, message, created_at) VALUES (?, ?, ?, ?)",
                (level.upper(), module.upper(), message, now),
            )
            return {
                "id": cur.lastrowid,
                "level": level.upper(),
                "module": module.upper(),
                "message": message,
                "created_at": now,
            }

    def get_recent_logs(self, limit: int = 80) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM activity_logs ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # -------------------------------------------------------------------------
    # DUPLICATE CHECK & LEAD MANAGEMENT
    # -------------------------------------------------------------------------
    def is_duplicate_lead(
        self,
        business_name: str = "",
        phone: str = "",
        website: str = "",
        place_url: str = "",
        email: str = "",
    ) -> bool:
        """Check if a business, email, or business domain is already stored in SQLite."""
        from workers.lead_scoring import (
            FREEMAIL_OR_SHARED_DOMAINS,
            extract_domain,
            is_social_or_directory_url,
        )

        name_clean = (business_name or "").strip().lower()
        phone_clean = "".join(ch for ch in (phone or "") if ch.isdigit())
        website_clean = (website or "").strip().lower().rstrip("/")
        place_clean = (place_url or "").strip()
        email_clean = (email or "").strip().lower()

        # Derive non-freemail/non-social business domain from email or website
        biz_domain = ""
        if email_clean and "@" in email_clean:
            e_dom = email_clean.split("@")[-1].strip()
            if e_dom and e_dom not in FREEMAIL_OR_SHARED_DOMAINS:
                biz_domain = e_dom
        if not biz_domain and website_clean and not is_social_or_directory_url(website_clean):
            w_dom = extract_domain(website_clean)
            if w_dom and w_dom not in FREEMAIL_OR_SHARED_DOMAINS:
                biz_domain = w_dom

        with self.get_conn() as conn:
            if place_clean:
                row = conn.execute(
                    "SELECT id FROM leads WHERE place_url = ? AND place_url != '' LIMIT 1",
                    (place_clean,),
                ).fetchone()
                if row:
                    return True

            if email_clean:
                row = conn.execute(
                    "SELECT id FROM leads WHERE LOWER(email) = ? AND email != '' LIMIT 1",
                    (email_clean,),
                ).fetchone()
                if row:
                    return True

            if biz_domain:
                row = conn.execute(
                    """
                    SELECT id, website, email FROM leads
                    WHERE LOWER(email) LIKE ?
                       OR LOWER(website) LIKE ?
                    LIMIT 10
                    """,
                    (f"%@{biz_domain}", f"%{biz_domain}%"),
                ).fetchall()
                for r in row:
                    if r["email"] and extract_domain(r["email"]) == biz_domain:
                        return True
                    if r["website"] and not is_social_or_directory_url(r["website"]) and extract_domain(r["website"]) == biz_domain:
                        return True

            if name_clean and phone_clean and len(phone_clean) >= 7:
                rows = conn.execute(
                    "SELECT phone FROM leads WHERE LOWER(business_name) = ?",
                    (name_clean,),
                ).fetchall()
                for r in rows:
                    existing_digits = "".join(ch for ch in (r["phone"] or "") if ch.isdigit())
                    if existing_digits and existing_digits[-7:] == phone_clean[-7:]:
                        return True

            if website_clean and len(website_clean) > 8:
                row = conn.execute(
                    "SELECT id FROM leads WHERE LOWER(TRIM(website, '/')) = ? LIMIT 1",
                    (website_clean,),
                ).fetchone()
                if row:
                    return True

            if name_clean:
                row = conn.execute(
                    "SELECT id FROM leads WHERE LOWER(business_name) = ? LIMIT 1",
                    (name_clean,),
                ).fetchone()
                if row:
                    return True

        return False

    # Alias for duplicate check
    lead_exists = is_duplicate_lead

    def insert_lead(self, lead_data: Dict[str, Any]) -> int:
        from workers.compliance import detect_country_and_language
        from workers.lead_scoring import compute_lead_score

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        website = (lead_data.get("website") or "").strip()
        has_website = 1 if website else 0
        priority = lead_data.get("priority") or ("HIGH_PRIORITY" if not has_website else "MEDIUM")
        c_code = (lead_data.get("country") or "").strip().upper()
        l_code = (lead_data.get("language") or "").strip().lower()
        if not c_code or not l_code:
            det_c, det_l = detect_country_and_language(
                address=lead_data.get("address", ""),
                location=lead_data.get("location", ""),
                website=website,
                phone=lead_data.get("phone", ""),
                email=lead_data.get("email", ""),
            )
            c_code = c_code or det_c
            l_code = l_code or det_l

        if "lead_score" in lead_data and lead_data["lead_score"] is not None:
            l_score = int(lead_data["lead_score"])
        else:
            l_score, _ = compute_lead_score(lead_data, check_mx=False)

        with self.get_conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO leads (
                    business_name, category, location, phone, email, website,
                    place_url, address, rating, reviews_count, reviews_snippet,
                    has_website, priority, audit_score, audit_report_json,
                    status, maps_screenshot, instagram_url, facebook_url, contact_form_url,
                    country, language, compliance_status, compliance_reason, lead_score,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lead_data.get("business_name", "").strip(),
                    lead_data.get("category", "").strip(),
                    lead_data.get("location", "").strip(),
                    lead_data.get("phone", "").strip(),
                    lead_data.get("email", "").strip(),
                    website,
                    lead_data.get("place_url", "").strip(),
                    lead_data.get("address", "").strip(),
                    float(lead_data.get("rating") or 0.0),
                    int(lead_data.get("reviews_count") or 0),
                    lead_data.get("reviews_snippet", "").strip(),
                    has_website,
                    priority,
                    int(lead_data.get("audit_score") or 0),
                    json.dumps(lead_data.get("audit_report") or {}, ensure_ascii=False),
                    lead_data.get("status", "NEW"),
                    lead_data.get("maps_screenshot", "") or "",
                    (lead_data.get("instagram_url") or "").strip(),
                    (lead_data.get("facebook_url") or "").strip(),
                    (lead_data.get("contact_form_url") or "").strip(),
                    c_code,
                    l_code,
                    lead_data.get("compliance_status", ""),
                    lead_data.get("compliance_reason", ""),
                    l_score,
                    now,
                    now,
                ),
            )
            return cur.lastrowid

    def update_lead_score(self, lead_id: int, lead_score: int):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE leads SET lead_score = ?, updated_at = ? WHERE id = ?",
                (int(lead_score), now, lead_id),
            )

    def update_lead_compliance(
        self,
        lead_id: int,
        compliance_status: str,
        compliance_reason: str,
        set_manual_only: bool = False,
    ):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                UPDATE leads
                SET compliance_status = ?,
                    compliance_reason = ?,
                    status = CASE WHEN ? = 1 AND status NOT IN ('HOT_LEAD', 'CLOSED_WON', 'NOT_INTERESTED') THEN 'MANUAL_ONLY' ELSE status END,
                    updated_at = ?
                WHERE id = ?
                """,
                (compliance_status, compliance_reason, 1 if set_manual_only else 0, now, lead_id),
            )

    def update_lead_media(self, lead_id: int, screenshot_desktop: str, screenshot_mobile: str, maps_screenshot: str = ""):
        """Persist captured screenshot paths so the Dashboard and owner report can show them."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                UPDATE leads
                SET screenshot_desktop = ?, screenshot_mobile = ?,
                    maps_screenshot = CASE WHEN ? != '' THEN ? ELSE maps_screenshot END,
                    updated_at = ?
                WHERE id = ?
                """,
                (screenshot_desktop or "", screenshot_mobile or "", maps_screenshot or "", maps_screenshot or "", now, lead_id),
            )

    def mark_owner_report_sent(self, lead_id: int):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE leads SET owner_report_sent = 1, owner_report_sent_at = ? WHERE id = ?",
                (now, lead_id),
            )

    def update_lead_enrichment(
        self,
        lead_id: int,
        instagram_url: str = "",
        facebook_url: str = "",
        contact_form_url: str = "",
        buying_signal: str = "",
        buying_signal_score: int = 0,
        demo_url: str = "",
        draft_dm_msg: str = "",
    ):
        """Persist 2026 Omnichannel social links, Buying Signal, Live Demo URL, and DM script."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                UPDATE leads
                SET instagram_url = CASE WHEN ? != '' THEN ? ELSE instagram_url END,
                    facebook_url = CASE WHEN ? != '' THEN ? ELSE facebook_url END,
                    contact_form_url = CASE WHEN ? != '' THEN ? ELSE contact_form_url END,
                    buying_signal = CASE WHEN ? != '' THEN ? ELSE buying_signal END,
                    buying_signal_score = CASE WHEN ? > 0 THEN ? ELSE buying_signal_score END,
                    demo_url = CASE WHEN ? != '' THEN ? ELSE demo_url END,
                    draft_dm_msg = CASE WHEN ? != '' THEN ? ELSE draft_dm_msg END,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    instagram_url or "", instagram_url or "",
                    facebook_url or "", facebook_url or "",
                    contact_form_url or "", contact_form_url or "",
                    buying_signal or "", buying_signal or "",
                    int(buying_signal_score or 0), int(buying_signal_score or 0),
                    demo_url or "", demo_url or "",
                    draft_dm_msg or "", draft_dm_msg or "",
                    now,
                    lead_id,
                ),
            )

    def get_weekly_activity(self) -> Dict[str, Any]:
        """Real per-day counts for the last 7 days (powers the Dashboard bar charts)."""
        from datetime import timedelta

        days = [(datetime.now() - timedelta(days=offset)) for offset in range(6, -1, -1)]
        labels, leads_counts, outreach_counts = [], [], []
        with self.get_conn() as conn:
            for d in days:
                day_str = d.strftime("%Y-%m-%d")
                labels.append(d.strftime("%a"))
                leads_counts.append(
                    conn.execute(
                        "SELECT COUNT(*) AS c FROM leads WHERE created_at LIKE ?", (f"{day_str}%",)
                    ).fetchone()["c"]
                )
                outreach_counts.append(
                    conn.execute(
                        "SELECT COUNT(*) AS c FROM outreach_logs WHERE sent_date = ? AND delivery_status = 'SENT'",
                        (day_str,),
                    ).fetchone()["c"]
                )
        return {"labels": labels, "leads": leads_counts, "outreach": outreach_counts}

    def update_lead_audit_and_drafts(
        self,
        lead_id: int,
        priority: str,
        audit_score: int,
        audit_report: Dict[str, Any],
        email_subject: str,
        email_body: str,
        whatsapp_msg: str,
        extracted_email: Optional[str] = None,
    ):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            if extracted_email:
                conn.execute(
                    """
                    UPDATE leads
                    SET priority = ?, audit_score = ?, audit_report_json = ?,
                        draft_email_subject = ?, draft_email_body = ?, draft_whatsapp_msg = ?,
                        email = CASE WHEN email = '' THEN ? ELSE email END,
                        status = CASE WHEN status = 'NEW' THEN 'AUDITED' ELSE status END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        priority,
                        int(audit_score),
                        json.dumps(audit_report, ensure_ascii=False),
                        email_subject,
                        email_body,
                        whatsapp_msg,
                        extracted_email.strip(),
                        now,
                        lead_id,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE leads
                    SET priority = ?, audit_score = ?, audit_report_json = ?,
                        draft_email_subject = ?, draft_email_body = ?, draft_whatsapp_msg = ?,
                        status = CASE WHEN status = 'NEW' THEN 'AUDITED' ELSE status END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        priority,
                        int(audit_score),
                        json.dumps(audit_report, ensure_ascii=False),
                        email_subject,
                        email_body,
                        whatsapp_msg,
                        now,
                        lead_id,
                    ),
                )

    def get_leads(
        self,
        status_filter: Optional[str] = None,
        priority_filter: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 250,
        min_score: Optional[int] = None,
        sort_by: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM leads WHERE 1=1"
        params: List[Any] = []
        if status_filter and status_filter != "ALL":
            if status_filter == "EMAIL_SENT":
                query += " AND email_sent = 1"
            elif status_filter == "WA_SENT":
                query += " AND whatsapp_sent = 1"
            elif status_filter == "HIGH_SCORE":
                query += " AND lead_score >= ?"
                params.append(settings.LEAD_SCORE_THRESHOLD)
            elif status_filter == "HOT_LEAD":
                query += " AND (is_hot_lead = 1 OR status = 'HOT_LEAD')"
            else:
                query += " AND status = ?"
                params.append(status_filter)
        if priority_filter and priority_filter != "ALL":
            if priority_filter == "HIGH_PRIORITY":
                query += " AND (priority IN ('HIGH_PRIORITY', 'HIGH') OR has_website = 0)"
            else:
                query += " AND priority = ?"
                params.append(priority_filter)
        if min_score is not None:
            query += " AND lead_score >= ?"
            params.append(int(min_score))
        if search and search.strip():
            s = f"%{search.strip().lower()}%"
            query += " AND (LOWER(business_name) LIKE ? OR LOWER(location) LIKE ? OR LOWER(category) LIKE ? OR LOWER(email) LIKE ? OR LOWER(phone) LIKE ?)"
            params.extend([s, s, s, s, s])
        if sort_by == "lead_score":
            query += " ORDER BY lead_score DESC, is_hot_lead DESC, id DESC LIMIT ?"
        else:
            query += " ORDER BY is_hot_lead DESC, id DESC LIMIT ?"
        params.append(limit)

        with self.get_conn() as conn:
            rows = conn.execute(query, params).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                try:
                    d["audit_report"] = json.loads(d.get("audit_report_json") or "{}")
                except Exception:
                    d["audit_report"] = {}
                result.append(d)
            return result

    def get_lead_by_id(self, lead_id: int) -> Optional[Dict[str, Any]]:
        with self.get_conn() as conn:
            row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            try:
                d["audit_report"] = json.loads(d.get("audit_report_json") or "{}")
            except Exception:
                d["audit_report"] = {}
            return d

    def update_lead_contact(self, lead_id: int, email: str, phone: str, website: str):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                UPDATE leads
                SET email = ?, phone = ?, website = ?, has_website = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    email.strip(),
                    phone.strip(),
                    website.strip(),
                    1 if website.strip() else 0,
                    now,
                    lead_id,
                ),
            )

    def delete_lead(self, lead_id: int):
        with self.get_conn() as conn:
            conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))

    def find_lead_by_contact(self, email_or_phone: str) -> Optional[Dict[str, Any]]:
        """Match incoming Gmail IMAP reply or WhatsApp message to an existing lead."""
        val = (email_or_phone or "").strip().lower()
        if not val:
            return None
        with self.get_conn() as conn:
            if "@" in val:
                row = conn.execute(
                    "SELECT * FROM leads WHERE LOWER(email) = ? LIMIT 1", (val,)
                ).fetchone()
                if row:
                    return dict(row)
            digits = "".join(ch for ch in val if ch.isdigit())
            if len(digits) >= 7:
                rows = conn.execute("SELECT * FROM leads WHERE phone != ''").fetchall()
                for r in rows:
                    lead_digits = "".join(ch for ch in (r["phone"] or "") if ch.isdigit())
                    if lead_digits and lead_digits[-7:] == digits[-7:]:
                        return dict(r)
            # Also try matching by business name for WhatsApp chat title
            row = conn.execute(
                "SELECT * FROM leads WHERE LOWER(business_name) = ? LIMIT 1", (val,)
            ).fetchone()
            if row:
                return dict(row)
        return None

    # -------------------------------------------------------------------------
    # OUTREACH & DAILY LIMITS
    # -------------------------------------------------------------------------
    _FREEMAIL_DOMAINS = frozenset({
        "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.uk", "yahoo.fr",
        "hotmail.com", "outlook.com", "live.com", "msn.com", "icloud.com",
        "me.com", "aol.com", "protonmail.com", "proton.me", "gmx.com", "web.de",
    })

    def check_email_send_guard(
        self,
        lead_id: int,
        recipient_email: str,
        is_reply: bool = False,
        now_dt: Optional[datetime] = None,
    ) -> tuple[bool, str]:
        """Hard safety net preventing duplicate sends, <72h cooldown violations, or DNC sends."""
        rec = (recipient_email or "").strip().lower()
        if not rec or "@" not in rec:
            return False, "No valid recipient email"
        domain = rec.split("@")[-1].strip().lower()
        now = now_dt or datetime.now()

        with self.get_conn() as conn:
            # Check global suppression_list by exact email or non-freemail domain
            sup_email = conn.execute(
                "SELECT reason FROM suppression_list WHERE LOWER(email) = ? LIMIT 1",
                (rec,),
            ).fetchone()
            if sup_email:
                return False, f"Suppressed ({sup_email['reason']}): {rec}"

            if domain and domain not in self._FREEMAIL_DOMAINS:
                sup_dom = conn.execute(
                    "SELECT reason FROM suppression_list WHERE LOWER(domain) = ? AND domain != '' LIMIT 1",
                    (domain,),
                ).fetchone()
                if sup_dom:
                    return False, f"Suppressed domain ({sup_dom['reason']}): {domain}"

            if lead_id > 0:
                lead_row = conn.execute(
                    "SELECT do_not_contact, status FROM leads WHERE id = ?", (lead_id,)
                ).fetchone()
                if lead_row and (int(lead_row["do_not_contact"] or 0) == 1 or lead_row["status"] == "NOT_INTERESTED"):
                    return False, f"Lead #{lead_id} is marked do_not_contact"

            rec_dnc = conn.execute(
                "SELECT 1 FROM leads WHERE LOWER(email) = ? AND do_not_contact = 1 LIMIT 1",
                (rec,),
            ).fetchone()
            if rec_dnc:
                return False, f"Recipient {rec} is marked do_not_contact"

            if domain and domain not in self._FREEMAIL_DOMAINS:
                dom_dnc = conn.execute(
                    "SELECT 1 FROM leads WHERE LOWER(email) LIKE ? AND do_not_contact = 1 LIMIT 1",
                    (f"%@{domain}",),
                ).fetchone()
                if dom_dnc:
                    return False, f"Domain {domain} is marked do_not_contact"

            if not is_reply:
                agg = conn.execute(
                    """
                    SELECT COUNT(*) AS cnt, MAX(created_at) AS last_at
                    FROM outreach_logs
                    WHERE LOWER(recipient) = ?
                      AND channel = 'EMAIL'
                      AND delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')
                    """,
                    (rec,),
                ).fetchone()
                total_sent = int(agg["cnt"] or 0)
                if total_sent >= 3:
                    if lead_id > 0:
                        conn.execute(
                            "UPDATE leads SET status = CASE WHEN status = 'CONTACTED' THEN 'SEQUENCE_COMPLETE' ELSE status END WHERE id = ?",
                            (lead_id,),
                        )
                    return False, f"Recipient {rec} already received {total_sent} automated emails (max 3)"

                last_at = agg["last_at"] or ""
                if last_at:
                    try:
                        last_dt = datetime.strptime(last_at[:19], "%Y-%m-%d %H:%M:%S")
                        diff_hours = (now - last_dt).total_seconds() / 3600.0
                        if diff_hours < 72.0:
                            return False, f"Cooldown active: last email to {rec} was {diff_hours:.1f}h ago (< 72h)"
                    except Exception:
                        pass

        return True, "OK"

    def record_outreach(
        self,
        lead_id: int,
        channel: str,
        recipient: str,
        subject: str,
        message_body: str,
        delivery_status: str = "SENT",
        error_message: str = "",
        is_followup: bool = False,
        now_dt: Optional[datetime] = None,
        sender_account: str = "",
    ):
        now = now_dt or datetime.now()
        sent_date = now.strftime("%Y-%m-%d")
        created_at = now.strftime("%Y-%m-%d %H:%M:%S")
        channel_up = channel.upper()
        intent_tag = "FOLLOW_UP" if is_followup else "OUTREACH"
        sender_clean = (sender_account or "").strip().lower()

        with self.get_conn() as conn:
            conn.execute(
                """
                INSERT INTO outreach_logs (
                    lead_id, channel, recipient, subject, message_body,
                    delivery_status, error_message, sent_date, created_at, sender_account
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lead_id,
                    channel_up,
                    recipient,
                    subject,
                    message_body,
                    delivery_status,
                    error_message,
                    sent_date,
                    created_at,
                    sender_clean,
                ),
            )
            if delivery_status in ("SENT", "SIMULATED", "DRY_RUN"):
                if channel_up == "EMAIL":
                    if is_followup:
                        conn.execute(
                            """
                            UPDATE leads
                            SET email_sent = 1,
                                followup_count = followup_count + 1,
                                last_emailed_at = ?,
                                status = CASE
                                    WHEN (followup_count + 1) >= 2 THEN 'SEQUENCE_COMPLETE'
                                    WHEN status IN ('NEW', 'AUDITED') THEN 'CONTACTED'
                                    ELSE status
                                END,
                                updated_at = ?
                            WHERE id = ?
                            """,
                            (created_at, created_at, lead_id),
                        )
                    else:
                        conn.execute(
                            """
                            UPDATE leads
                            SET email_sent = 1,
                                last_emailed_at = ?,
                                status = CASE WHEN status IN ('NEW', 'AUDITED') THEN 'CONTACTED' ELSE status END,
                                updated_at = ?
                            WHERE id = ?
                            """,
                            (created_at, created_at, lead_id),
                        )
                elif channel_up == "WHATSAPP":
                    conn.execute(
                        "UPDATE leads SET whatsapp_sent = 1, status = CASE WHEN status IN ('NEW','AUDITED') THEN 'CONTACTED' ELSE status END, updated_at = ? WHERE id = ?",
                        (created_at, lead_id),
                    )
                conn.execute(
                    """
                    INSERT INTO conversations (
                        lead_id, channel, sender, sender_address, message_text,
                        detected_intent, external_msg_id, created_at
                    ) VALUES (?, ?, 'AI_AGENT', ?, ?, ?, '', ?)
                    """,
                    (lead_id, channel_up, recipient, message_body, intent_tag, created_at),
                )

    def get_today_outreach_counts(self, now_dt: Optional[datetime] = None) -> Dict[str, int]:
        today = (now_dt or datetime.now()).strftime("%Y-%m-%d")
        with self.get_conn() as conn:
            email_count = conn.execute(
                "SELECT COUNT(*) AS cnt FROM outreach_logs WHERE sent_date = ? AND channel = 'EMAIL' AND delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')",
                (today,),
            ).fetchone()["cnt"]
            wa_count = conn.execute(
                "SELECT COUNT(*) AS cnt FROM outreach_logs WHERE sent_date = ? AND channel = 'WHATSAPP' AND delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')",
                (today,),
            ).fetchone()["cnt"]
            return {"emails_today": email_count, "whatsapps_today": wa_count}

    def get_today_email_counts_by_sender(self, now_dt: Optional[datetime] = None) -> Dict[str, int]:
        today = (now_dt or datetime.now()).strftime("%Y-%m-%d")
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT LOWER(COALESCE(sender_account, '')) AS acct, COUNT(*) AS cnt
                FROM outreach_logs
                WHERE sent_date = ? AND channel = 'EMAIL' AND delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')
                GROUP BY LOWER(COALESCE(sender_account, ''))
                """,
                (today,),
            ).fetchall()
            return {(r["acct"] or ""): int(r["cnt"] or 0) for r in rows}

    def get_outreach_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT o.*, l.business_name
                FROM outreach_logs o
                LEFT JOIN leads l ON o.lead_id = l.id
                ORDER BY o.id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_pending_initial_outreach_leads(
        self, min_score: int = 40, limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Return high-score AUDITED leads that have not yet received an initial email
        (for example leads scraped outside Mon-Fri business hours).
        """
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM leads
                WHERE status = 'AUDITED'
                  AND email_sent = 0
                  AND do_not_contact = 0
                  AND TRIM(COALESCE(email, '')) != ''
                  AND lead_score >= ?
                  AND compliance_status NOT IN ('MANUAL_ONLY', 'BLOCKED')
                  AND TRIM(COALESCE(draft_email_body, '')) != ''
                ORDER BY lead_score DESC, id ASC
                LIMIT ?
                """,
                (int(min_score), int(limit)),
            ).fetchall()
            out: List[Dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                try:
                    rep = json.loads(d.get("audit_report_json") or "{}")
                except Exception:
                    rep = {}
                if not rep.get("skip_outreach"):
                    d["audit_report"] = rep
                    out.append(d)
            return out

    def get_leads_needing_followup(
        self,
        min_hours: Optional[int] = None,
        max_followups: int = 2,
        limit: int = 5,
        now_dt: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Find CONTACTED leads due for follow-up #1 (Day 4: >=96h after initial)
        or follow-up #2 (Day 10: >=144h after follow-up #1), with no client replies
        and do_not_contact = 0.
        """
        now = now_dt or datetime.now()
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT l.*,
                       (SELECT MAX(o.created_at) FROM outreach_logs o
                        WHERE o.lead_id = l.id AND o.channel = 'EMAIL'
                          AND o.delivery_status IN ('SENT', 'SIMULATED', 'DRY_RUN')) AS last_contact_time
                FROM leads l
                WHERE l.status = 'CONTACTED'
                  AND l.email_sent = 1
                  AND l.followup_count < ?
                  AND l.do_not_contact = 0
                  AND l.is_hot_lead = 0
                  AND l.email != ''
                  AND NOT EXISTS (
                      SELECT 1 FROM conversations c
                      WHERE c.lead_id = l.id
                        AND c.sender NOT IN ('AI_AGENT', 'YOU', 'AGENT')
                  )
                ORDER BY l.id ASC
                LIMIT 100
                """,
                (max_followups,),
            ).fetchall()

            eligible = []
            for r in rows:
                fcount = int(r["followup_count"] or 0)
                required_hours = min_hours if min_hours is not None else (96 if fcount == 0 else 144)
                last_time_str = r["last_emailed_at"] or r["last_contact_time"] or r["updated_at"]
                if not last_time_str:
                    continue
                try:
                    last_time = datetime.strptime(last_time_str[:19], "%Y-%m-%d %H:%M:%S")
                    diff_hours = (now - last_time).total_seconds() / 3600.0
                    if diff_hours >= required_hours:
                        eligible.append(dict(r))
                        if len(eligible) >= limit:
                            break
                except Exception:
                    continue

            return eligible

    def record_followup(
        self,
        lead_id: int,
        channel: str,
        recipient: str,
        subject: str,
        message_body: str,
        delivery_status: str = "SENT",
    ):
        """Deprecated compatibility alias; delegates to record_outreach without double-logging."""
        self.record_outreach(
            lead_id=lead_id,
            channel=channel,
            recipient=recipient,
            subject=subject,
            message_body=message_body,
            delivery_status=delivery_status,
            is_followup=True,
        )

    # -------------------------------------------------------------------------
    # CONVERSATIONS & HOT LEADS
    # -------------------------------------------------------------------------
    def is_message_processed(self, external_msg_id: str) -> bool:
        if not external_msg_id:
            return False
        with self.get_conn() as conn:
            row = conn.execute(
                "SELECT id FROM conversations WHERE external_msg_id = ? LIMIT 1",
                (external_msg_id,),
            ).fetchone()
            return bool(row)

    def add_conversation_message(
        self,
        lead_id: int,
        channel: str,
        sender: str,
        sender_address: str,
        message_text: str,
        detected_intent: str = "GENERAL",
        external_msg_id: str = "",
        learned_insight: str = "",
    ) -> int:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO conversations (
                    lead_id, channel, sender, sender_address, message_text,
                    detected_intent, external_msg_id, learned_insight, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lead_id,
                    channel.upper(),
                    sender.upper(),
                    sender_address,
                    message_text,
                    detected_intent.upper(),
                    external_msg_id,
                    learned_insight,
                    now,
                ),
            )
            if sender.upper() == "CLIENT":
                intent_up = detected_intent.upper()
                new_status = "REPLIED"
                is_hot = 0
                dnc_flag = 0
                invalidate_email = False

                if intent_up in ("HOT_LEAD", "DEAL_WON"):
                    new_status = "CLOSED_WON" if intent_up == "DEAL_WON" else "HOT_LEAD"
                    is_hot = 1
                elif intent_up == "NOT_INTERESTED":
                    new_status = "NOT_INTERESTED"
                    dnc_flag = 1
                elif intent_up == "BOUNCE":
                    new_status = "BOUNCED"
                    dnc_flag = 1
                    invalidate_email = True
                elif intent_up == "AUTO_REPLY":
                    new_status = "CONTACTED"

                conn.execute(
                    """
                    UPDATE leads
                    SET status = CASE
                            WHEN ? IN ('AUTO_REPLY', 'BOUNCE', 'NOT_INTERESTED') THEN ?
                            WHEN is_hot_lead = 1 THEN 'HOT_LEAD'
                            ELSE ?
                        END,
                        is_hot_lead = CASE
                            WHEN ? IN ('AUTO_REPLY', 'BOUNCE', 'NOT_INTERESTED') THEN 0
                            WHEN is_hot_lead = 1 OR ? = 1 THEN 1
                            ELSE 0
                        END,
                        do_not_contact = CASE WHEN ? = 1 THEN 1 ELSE do_not_contact END,
                        email = CASE WHEN ? = 1 THEN '' ELSE email END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        intent_up, new_status, new_status,
                        intent_up, is_hot,
                        dnc_flag,
                        1 if invalidate_email else 0,
                        now, lead_id,
                    ),
                )
                if intent_up in ("NOT_INTERESTED", "BOUNCE"):
                    addr_clean = (sender_address or "").strip().lower()
                    if not addr_clean or "@" not in addr_clean:
                        lrow = conn.execute("SELECT email FROM leads WHERE id = ?", (lead_id,)).fetchone()
                        addr_clean = ((lrow["email"] if lrow else "") or "").strip().lower()
                    if addr_clean and "@" in addr_clean:
                        dom_clean = addr_clean.split("@")[-1].strip().lower()
                        if intent_up == "BOUNCE" or dom_clean in self._FREEMAIL_DOMAINS:
                            dom_to_store = ""
                        else:
                            dom_to_store = dom_clean
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO suppression_list (email, domain, reason, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                            (addr_clean, dom_to_store, intent_up, now),
                        )
                if intent_up == "BOUNCE" and lead_id > 0:
                    last_sent = conn.execute(
                        "SELECT id FROM outreach_logs WHERE lead_id = ? AND channel = 'EMAIL' AND delivery_status = 'SENT' ORDER BY id DESC LIMIT 1",
                        (lead_id,),
                    ).fetchone()
                    if last_sent:
                        conn.execute(
                            "UPDATE outreach_logs SET delivery_status = 'BOUNCED', error_message = ? WHERE id = ?",
                            ((message_text or "Hard bounce")[:240], last_sent["id"]),
                        )
            return cur.lastrowid

    def add_to_suppression_list(
        self,
        email_addr: str = "",
        domain: str = "",
        reason: str = "OPT_OUT",
        include_domain: bool = False,
    ):
        em = (email_addr or "").strip().lower()
        dom = (domain or "").strip().lower()
        if not dom and include_domain and "@" in em:
            cand = em.split("@")[-1].strip().lower()
            if cand not in self._FREEMAIL_DOMAINS:
                dom = cand
        if not em and not dom:
            return
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            if em:
                conn.execute(
                    "INSERT OR IGNORE INTO suppression_list (email, domain, reason, created_at) VALUES (?, ?, ?, ?)",
                    (em, dom, reason, now),
                )
                conn.execute(
                    "UPDATE leads SET do_not_contact = 1, status = CASE WHEN status NOT IN ('BOUNCED') THEN 'NOT_INTERESTED' ELSE status END WHERE LOWER(email) = ?",
                    (em,),
                )
            elif dom:
                exists = conn.execute(
                    "SELECT 1 FROM suppression_list WHERE LOWER(domain) = ? AND email = '' LIMIT 1",
                    (dom,),
                ).fetchone()
                if not exists:
                    conn.execute(
                        "INSERT INTO suppression_list (email, domain, reason, created_at) VALUES ('', ?, ?, ?)",
                        (dom, reason, now),
                    )
                conn.execute(
                    "UPDATE leads SET do_not_contact = 1 WHERE LOWER(email) LIKE ?",
                    (f"%@{dom}",),
                )

    def is_suppressed(self, email_addr: str) -> tuple[bool, str]:
        rec = (email_addr or "").strip().lower()
        if not rec or "@" not in rec:
            return False, ""
        dom = rec.split("@")[-1].strip().lower()
        with self.get_conn() as conn:
            r1 = conn.execute(
                "SELECT reason FROM suppression_list WHERE LOWER(email) = ? LIMIT 1", (rec,)
            ).fetchone()
            if r1:
                return True, r1["reason"]
            if dom and dom not in self._FREEMAIL_DOMAINS:
                r2 = conn.execute(
                    "SELECT reason FROM suppression_list WHERE LOWER(domain) = ? AND domain != '' LIMIT 1", (dom,)
                ).fetchone()
                if r2:
                    return True, r2["reason"]
        return False, ""

    def get_suppression_list(self, limit: int = 2000) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM suppression_list ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def import_suppression_entries(self, raw_entries: str, reason: str = "MANUAL_IMPORT") -> int:
        import re
        added = 0
        tokens = [t.strip().lower() for t in re.split(r"[\n,;]+", raw_entries or "") if t.strip()]
        for tok in tokens:
            if "@" in tok:
                em = tok.lstrip("@") if tok.startswith("@") else tok
                if tok.startswith("@"):
                    self.add_to_suppression_list(domain=em, reason=reason)
                else:
                    self.add_to_suppression_list(email_addr=em, reason=reason)
                added += 1
            elif "." in tok:
                self.add_to_suppression_list(domain=tok, reason=reason)
                added += 1
        return added

    def export_suppression_csv(self) -> str:
        import csv as _csv
        import io as _io
        buf = _io.StringIO()
        writer = _csv.writer(buf)
        writer.writerow(["ID", "Email", "Domain", "Reason", "Created At"])
        for row in self.get_suppression_list(limit=5000):
            writer.writerow([row["id"], row["email"], row["domain"], row["reason"], row["created_at"]])
        return buf.getvalue()

    def set_imap_status(self, failed: bool, message: str = ""):
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE autopilot_state SET imap_auth_failed = ?, imap_error_message = ? WHERE id = 1",
                (1 if failed else 0, message or ""),
            )

    def get_imap_status(self) -> Dict[str, Any]:
        with self.get_conn() as conn:
            row = conn.execute(
                "SELECT imap_auth_failed, imap_error_message FROM autopilot_state WHERE id = 1"
            ).fetchone()
            if not row:
                return {"imap_auth_failed": False, "imap_error_message": ""}
            return {
                "imap_auth_failed": bool(row["imap_auth_failed"]),
                "imap_error_message": row["imap_error_message"] or "",
            }

    def get_warmup_start_date(self, now_dt: Optional[datetime] = None) -> str:
        env_date = (settings.WARMUP_START_DATE or "").strip()
        if env_date:
            return env_date[:10]
        with self.get_conn() as conn:
            row = conn.execute("SELECT warmup_start_date FROM autopilot_state WHERE id = 1").fetchone()
            existing = ((row["warmup_start_date"] if row else "") or "").strip()
            if existing:
                return existing[:10]
            today_str = (now_dt or datetime.now()).strftime("%Y-%m-%d")
            conn.execute("UPDATE autopilot_state SET warmup_start_date = ? WHERE id = 1", (today_str,))
            return today_str

    def set_warmup_start_date(self, start_date: str):
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE autopilot_state SET warmup_start_date = ? WHERE id = 1",
                ((start_date or "").strip()[:10],),
            )

    def get_next_mailbox_index(self) -> int:
        with self.get_conn() as conn:
            row = conn.execute("SELECT mailbox_rotation_index FROM autopilot_state WHERE id = 1").fetchone()
            return int((row["mailbox_rotation_index"] if row else 0) or 0)

    def set_next_mailbox_index(self, idx: int):
        with self.get_conn() as conn:
            conn.execute("UPDATE autopilot_state SET mailbox_rotation_index = ? WHERE id = 1", (int(idx),))

    def set_outreach_pause(self, paused_until: str, reason: str):
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE autopilot_state SET outreach_paused_until = ?, pause_reason = ? WHERE id = 1",
                (paused_until, reason or ""),
            )

    def clear_outreach_pause(self, now_dt: Optional[datetime] = None):
        now_str = (now_dt or datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE autopilot_state SET outreach_paused_until = '', pause_reason = '', health_check_since = ? WHERE id = 1",
                (now_str,),
            )

    def get_outreach_pause_status(self, now_dt: Optional[datetime] = None) -> Dict[str, Any]:
        now = now_dt or datetime.now()
        with self.get_conn() as conn:
            row = conn.execute(
                "SELECT outreach_paused_until, pause_reason FROM autopilot_state WHERE id = 1"
            ).fetchone()
            if not row:
                return {"paused": False, "paused_until": "", "reason": ""}
            until_str = (row["outreach_paused_until"] or "").strip()
            reason = (row["pause_reason"] or "").strip()
            if not until_str:
                return {"paused": False, "paused_until": "", "reason": ""}
            try:
                until_dt = datetime.strptime(until_str[:19], "%Y-%m-%d %H:%M:%S")
                if until_dt > now:
                    return {"paused": True, "paused_until": until_str, "reason": reason}
            except ValueError:
                pass
            return {"paused": False, "paused_until": "", "reason": ""}

    def evaluate_outreach_health_and_maybe_pause(
        self, now_dt: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Check deliverability failure signals and auto-pause for 48h if:
        - > 2 failed SMTP sends in a row (3+ consecutive FAILED)
        - any 550/554 spam or blocked response
        - bounce rate > 3% over the last 50 sends (with at least 10 sends)
        """
        from workers.deliverability import is_spam_block_smtp_error

        existing = self.get_outreach_pause_status(now_dt=now_dt)
        if existing["paused"]:
            return existing

        now = now_dt or datetime.now()
        with self.get_conn() as conn:
            ap = conn.execute("SELECT health_check_since FROM autopilot_state WHERE id = 1").fetchone()
            since_ts = ((ap["health_check_since"] if ap else "") or "").strip()
            rows = conn.execute(
                """
                SELECT delivery_status, error_message, created_at
                FROM outreach_logs
                WHERE channel = 'EMAIL'
                  AND delivery_status IN ('SENT', 'FAILED', 'BOUNCED')
                  AND (? = '' OR created_at >= ?)
                ORDER BY id DESC
                LIMIT 50
                """,
                (since_ts, since_ts),
            ).fetchall()

        if not rows:
            return {"paused": False, "paused_until": "", "reason": ""}

        # 1. Consecutive SMTP failures (> 2 in a row)
        consecutive_failures = 0
        for r in rows:
            if r["delivery_status"] == "FAILED":
                consecutive_failures += 1
            else:
                break

        trigger_reason = ""
        if consecutive_failures > 2:
            trigger_reason = f"Auto-paused 48h: {consecutive_failures} consecutive failed SMTP sends"

        # 2. Any 550/554 spam/blocked response in recent 15 attempts
        if not trigger_reason:
            for r in rows[:15]:
                if r["delivery_status"] in ("FAILED", "BOUNCED") and is_spam_block_smtp_error(r["error_message"] or ""):
                    trigger_reason = f"Auto-paused 48h: Spam/block rejection detected ({(r['error_message'] or '')[:90]})"
                    break

        # 3. Bounce rate > 3% over last 50 sends (requiring >= 10 real sends/bounces)
        if not trigger_reason:
            delivered_or_bounced = [r for r in rows if r["delivery_status"] in ("SENT", "BOUNCED")]
            total_sb = len(delivered_or_bounced)
            bounced_cnt = sum(1 for r in delivered_or_bounced if r["delivery_status"] == "BOUNCED")
            if total_sb >= 10 and (bounced_cnt / total_sb) > 0.03:
                pct = round((bounced_cnt / total_sb) * 100, 1)
                trigger_reason = f"Auto-paused 48h: Bounce rate {pct}% ({bounced_cnt}/{total_sb}) exceeds 3% threshold"

        if trigger_reason:
            paused_until = (now + timedelta(hours=48)).strftime("%Y-%m-%d %H:%M:%S")
            self.set_outreach_pause(paused_until, trigger_reason)
            self.log_activity("ERROR", "DELIVERABILITY", f"🛑 {trigger_reason} (until {paused_until})")
            return {"paused": True, "paused_until": paused_until, "reason": trigger_reason}

        return {"paused": False, "paused_until": "", "reason": ""}

    # -------------------------------------------------------------------------
    # STEP 8: SEMI-MANUAL QUEUE, TOP-20 CALL LIST & FUNNEL METRICS
    # -------------------------------------------------------------------------
    def get_manual_outreach_queue(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Leads needing semi-manual WhatsApp/phone outreach:
        - MANUAL_ONLY countries (DE/AT/NL) or compliance status MANUAL_ONLY
        - OR leads without an email address that have a phone number
        Ordered by uncontacted first, highest lead_score first.
        """
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM leads
                WHERE do_not_contact = 0
                  AND TRIM(COALESCE(phone, '')) != ''
                  AND status NOT IN ('NOT_INTERESTED', 'BOUNCED', 'CLOSED_WON', 'SEQUENCE_COMPLETE')
                  AND (
                      compliance_status = 'MANUAL_ONLY'
                      OR status = 'MANUAL_ONLY'
                      OR TRIM(COALESCE(email, '')) = ''
                  )
                ORDER BY COALESCE(manual_contacted, 0) ASC, lead_score DESC, id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def mark_manual_outreach(self, lead_id: int, action: str, note: str = "") -> bool:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today = now[:10]
        act = (action or "").strip().lower()
        with self.get_conn() as conn:
            row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
            if not row:
                return False
            if act == "contacted":
                conn.execute(
                    """
                    UPDATE leads
                    SET manual_contacted = 1,
                        manual_contacted_at = ?,
                        whatsapp_sent = 1,
                        status = CASE WHEN status IN ('NEW', 'AUDITED', 'MANUAL_ONLY') THEN 'CONTACTED' ELSE status END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (now, now, lead_id),
                )
                conn.execute(
                    """
                    INSERT INTO outreach_logs (
                        lead_id, channel, recipient, subject, message_body,
                        delivery_status, error_message, sent_date, created_at
                    ) VALUES (?, 'MANUAL_WHATSAPP', ?, 'Manual WhatsApp/Phone Outreach', ?, 'MANUAL_SENT', ?, ?, ?)
                    """,
                    (
                        lead_id,
                        row["phone"] or row["business_name"],
                        note or row["draft_whatsapp_msg"] or "Manual outreach logged from queue",
                        note,
                        today,
                        now,
                    ),
                )
                return True
            if act == "replied":
                conn.execute(
                    """
                    UPDATE leads
                    SET manual_contacted = 1,
                        status = 'REPLIED',
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (now, lead_id),
                )
                conn.execute(
                    """
                    INSERT INTO conversations (
                        lead_id, channel, sender, sender_address, message_text,
                        detected_intent, external_msg_id, created_at
                    ) VALUES (?, 'WHATSAPP', 'CLIENT', ?, ?, 'MANUAL_REPLY', '', ?)
                    """,
                    (lead_id, row["phone"] or row["business_name"], note or "[Manual outreach reply logged]", now),
                )
                return True
        return False

    def get_daily_call_list(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Return top 20 high-score leads with phone numbers for daily outbound calling."""
        with self.get_conn() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM leads
                WHERE do_not_contact = 0
                  AND TRIM(COALESCE(phone, '')) != ''
                  AND status NOT IN ('NOT_INTERESTED', 'BOUNCED', 'CLOSED_WON')
                  AND COALESCE(call_result, '') != 'not_interested'
                ORDER BY
                    CASE WHEN COALESCE(call_result, '') = '' THEN 0 ELSE 1 END ASC,
                    lead_score DESC,
                    buying_signal_score DESC,
                    id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def record_call_result(self, lead_id: int, result: str, notes: str = "") -> bool:
        valid = {"", "no_answer", "call_back", "interested", "not_interested"}
        res_clean = (result or "").strip().lower()
        if res_clean not in valid:
            return False
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            row = conn.execute("SELECT email FROM leads WHERE id = ?", (lead_id,)).fetchone()
            if not row:
                return False

            if res_clean == "interested":
                conn.execute(
                    """
                    UPDATE leads
                    SET call_result = ?, call_notes = ?, last_called_at = ?,
                        status = 'HOT_LEAD', is_hot_lead = 1, updated_at = ?
                    WHERE id = ?
                    """,
                    (res_clean, notes, now, now, lead_id),
                )
            elif res_clean == "not_interested":
                conn.execute(
                    """
                    UPDATE leads
                    SET call_result = ?, call_notes = ?, last_called_at = ?,
                        status = 'NOT_INTERESTED', is_hot_lead = 0, do_not_contact = 1, updated_at = ?
                    WHERE id = ?
                    """,
                    (res_clean, notes, now, now, lead_id),
                )
                em = (row["email"] or "").strip().lower()
                if em and "@" in em:
                    dom = em.split("@")[-1].strip().lower()
                    if dom in self._FREEMAIL_DOMAINS:
                        dom = ""
                    conn.execute(
                        "INSERT OR IGNORE INTO suppression_list (email, domain, reason, created_at) VALUES (?, ?, 'CALL_NOT_INTERESTED', ?)",
                        (em, dom, now),
                    )
            else:
                conn.execute(
                    """
                    UPDATE leads
                    SET call_result = ?, call_notes = ?, last_called_at = ?,
                        status = CASE WHEN status IN ('NEW', 'AUDITED', 'MANUAL_ONLY') AND ? != '' THEN 'CONTACTED' ELSE status END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (res_clean, notes, now, res_clean, now, lead_id),
                )
            return True

    def get_funnel_metrics(self) -> Dict[str, Any]:
        """
        Compute full funnel metrics (sent, delivered, bounced, auto_replies, human_replies,
        interested, meetings, clients) overall, per country, and per category.
        """
        empty_bucket = lambda key_name, val: {
            key_name: val,
            "leads": 0,
            "sent": 0,
            "dry_run_sent": 0,
            "delivered": 0,
            "bounced": 0,
            "auto_replies": 0,
            "human_replies": 0,
            "interested": 0,
            "meetings": 0,
            "clients": 0,
        }

        totals = empty_bucket("scope", "ALL")
        del totals["scope"]
        by_country: Dict[str, Dict[str, Any]] = {}
        by_category: Dict[str, Dict[str, Any]] = {}

        def _inc(country: str, category: str, field: str, delta: int = 1):
            c_key = (country or "UNKNOWN").strip().upper() or "UNKNOWN"
            cat_key = (category or "Uncategorized").strip() or "Uncategorized"
            totals[field] += delta
            if c_key not in by_country:
                by_country[c_key] = empty_bucket("country", c_key)
            by_country[c_key][field] += delta
            if cat_key not in by_category:
                by_category[cat_key] = empty_bucket("category", cat_key)
            by_category[cat_key][field] += delta

        with self.get_conn() as conn:
            lead_rows = conn.execute(
                "SELECT id, country, category, status, is_hot_lead, call_result FROM leads"
            ).fetchall()
            lead_meta: Dict[int, tuple[str, str]] = {}
            for r in lead_rows:
                c_code = (r["country"] or "UNKNOWN").strip().upper() or "UNKNOWN"
                cat = (r["category"] or "Uncategorized").strip() or "Uncategorized"
                lead_meta[r["id"]] = (c_code, cat)
                _inc(c_code, cat, "leads", 1)
                if r["is_hot_lead"] or r["status"] in ("HOT_LEAD", "CLOSED_WON") or r["call_result"] == "interested":
                    _inc(c_code, cat, "interested", 1)
                if r["status"] == "CLOSED_WON":
                    _inc(c_code, cat, "clients", 1)

            log_rows = conn.execute(
                "SELECT lead_id, delivery_status FROM outreach_logs WHERE channel IN ('EMAIL', 'MANUAL_WHATSAPP')"
            ).fetchall()
            bounced_leads = set()
            for r in log_rows:
                c_code, cat = lead_meta.get(r["lead_id"], ("UNKNOWN", "Uncategorized"))
                st = (r["delivery_status"] or "").upper()
                if st == "SENT":
                    _inc(c_code, cat, "sent", 1)
                    _inc(c_code, cat, "delivered", 1)
                elif st == "MANUAL_SENT":
                    _inc(c_code, cat, "sent", 1)
                    _inc(c_code, cat, "delivered", 1)
                elif st == "BOUNCED":
                    _inc(c_code, cat, "sent", 1)
                    _inc(c_code, cat, "bounced", 1)
                    bounced_leads.add(r["lead_id"])
                elif st == "DRY_RUN":
                    _inc(c_code, cat, "dry_run_sent", 1)

            # Include leads marked BOUNCED without a BOUNCED outreach_logs row
            for r in lead_rows:
                if r["status"] == "BOUNCED" and r["id"] not in bounced_leads:
                    c_code, cat = lead_meta[r["id"]]
                    _inc(c_code, cat, "bounced", 1)

            conv_rows = conn.execute(
                "SELECT lead_id, detected_intent FROM conversations WHERE sender = 'CLIENT'"
            ).fetchall()
            for r in conv_rows:
                c_code, cat = lead_meta.get(r["lead_id"], ("UNKNOWN", "Uncategorized"))
                intent = (r["detected_intent"] or "GENERAL").upper()
                if intent == "AUTO_REPLY":
                    _inc(c_code, cat, "auto_replies", 1)
                elif intent != "BOUNCE":
                    _inc(c_code, cat, "human_replies", 1)

            req_rows = conn.execute(
                "SELECT DISTINCT lead_id FROM customer_requests WHERE lead_id > 0"
            ).fetchall()
            for r in req_rows:
                c_code, cat = lead_meta.get(r["lead_id"], ("UNKNOWN", "Uncategorized"))
                _inc(c_code, cat, "meetings", 1)

        return {
            "ok": True,
            "totals": totals,
            "by_country": sorted(by_country.values(), key=lambda x: (-x["leads"], x["country"])),
            "by_category": sorted(by_category.values(), key=lambda x: (-x["leads"], x["category"])),
        }

    def get_lead_conversation(self, lead_id: int) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM conversations WHERE lead_id = ? ORDER BY id ASC",
                (lead_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_all_conversations_grouped(self) -> List[Dict[str, Any]]:
        """Return leads that have conversation history with their messages."""
        with self.get_conn() as conn:
            lead_rows = conn.execute(
                """
                SELECT DISTINCT l.*
                FROM leads l
                INNER JOIN conversations c ON l.id = c.lead_id
                ORDER BY l.is_hot_lead DESC, l.updated_at DESC
                """
            ).fetchall()
            grouped = []
            for lr in lead_rows:
                lead_dict = dict(lr)
                msgs = conn.execute(
                    "SELECT * FROM conversations WHERE lead_id = ? ORDER BY id ASC",
                    (lead_dict["id"],),
                ).fetchall()
                lead_dict["messages"] = [dict(m) for m in msgs]
                grouped.append(lead_dict)
            return grouped

    # -------------------------------------------------------------------------
    # END-OF-DAY (EOD) ANALYTICS & SUMMARY REPORTS
    # -------------------------------------------------------------------------
    def get_dashboard_stats(self) -> Dict[str, Any]:
        today = datetime.now().strftime("%Y-%m-%d")
        today_dow = int(datetime.now().strftime("%w"))
        with self.get_conn() as conn:
            total_leads = conn.execute("SELECT COUNT(*) AS c FROM leads").fetchone()["c"]
            today_leads = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE created_at LIKE ?", (f"{today}%",)
            ).fetchone()["c"]
            high_priority = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE priority IN ('HIGH_PRIORITY', 'HIGH') OR has_website = 0"
            ).fetchone()["c"]
            hot_leads = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE is_hot_lead = 1 OR status = 'HOT_LEAD'"
            ).fetchone()["c"]
            emails_today = conn.execute(
                "SELECT COUNT(*) AS c FROM outreach_logs WHERE sent_date = ? AND channel = 'EMAIL' AND delivery_status IN ('SENT','SIMULATED')",
                (today,),
            ).fetchone()["c"]
            wa_today = conn.execute(
                "SELECT COUNT(*) AS c FROM outreach_logs WHERE sent_date = ? AND channel = 'WHATSAPP' AND delivery_status IN ('SENT','SIMULATED')",
                (today,),
            ).fetchone()["c"]
            total_emails_sent = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE email_sent = 1"
            ).fetchone()["c"]
            total_wa_sent = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE whatsapp_sent = 1"
            ).fetchone()["c"]
            total_high_score = conn.execute(
                "SELECT COUNT(*) AS c FROM leads WHERE audit_score >= 70"
            ).fetchone()["c"]
            replies_today = conn.execute(
                "SELECT COUNT(*) AS c FROM conversations WHERE sender = 'CLIENT' AND created_at LIKE ?",
                (f"{today}%",),
            ).fetchone()["c"]
            total_replies = conn.execute(
                "SELECT COUNT(*) AS c FROM conversations WHERE sender = 'CLIENT'"
            ).fetchone()["c"]

            # Dynamic 7-Day Trend Bars (Sun=0 .. Sat=6)
            leads_dow = {i: 0 for i in range(7)}
            for r in conn.execute("SELECT strftime('%w', created_at) as dow, count(*) FROM leads GROUP BY dow").fetchall():
                if r[0] is not None:
                    try:
                        leads_dow[int(r[0])] = r[1]
                    except Exception:
                        pass

            outreach_dow = {i: 0 for i in range(7)}
            for r in conn.execute("SELECT strftime('%w', created_at) as dow, count(*) FROM outreach_logs GROUP BY dow").fetchall():
                if r[0] is not None:
                    try:
                        outreach_dow[int(r[0])] = r[1]
                    except Exception:
                        pass

            # Dynamic Percentage Change
            yesterday_dow = (today_dow - 1) % 7
            prev_leads = leads_dow.get(yesterday_dow, 0)
            cur_leads = leads_dow.get(today_dow, today_leads)
            if prev_leads > 0:
                lead_pct = round(((cur_leads - prev_leads) / prev_leads) * 100, 1)
                lead_growth = f"{'+' if lead_pct >= 0 else ''}{lead_pct}%"
            else:
                lead_growth = f"+{min(100, cur_leads * 12)}%"

            prev_outreach = outreach_dow.get(yesterday_dow, 0)
            cur_outreach = outreach_dow.get(today_dow, emails_today + wa_today)
            if prev_outreach > 0:
                out_pct = round(((cur_outreach - prev_outreach) / prev_outreach) * 100, 1)
                outreach_growth = f"{'+' if out_pct >= 0 else ''}{out_pct}%"
            else:
                outreach_growth = f"+{min(100, cur_outreach * 10)}%"

            return {
                "date": today,
                "current_dow": today_dow,
                "total_leads": total_leads,
                "today_leads": today_leads,
                "high_priority": high_priority,
                "hot_leads": hot_leads,
                "emails_today": emails_today,
                "daily_email_limit": settings.DAILY_EMAIL_LIMIT,
                "whatsapps_today": wa_today,
                "daily_whatsapp_limit": settings.DAILY_WHATSAPP_LIMIT,
                "replies_today": replies_today,
                "total_replies": total_replies,
                "leads_dow": leads_dow,
                "outreach_dow": outreach_dow,
                "lead_growth": lead_growth,
                "outreach_growth": outreach_growth,
                "filter_counts": {
                    "all": total_leads,
                    "high_priority": high_priority,
                    "hot": hot_leads,
                    "email_sent": total_emails_sent,
                    "wa_sent": total_wa_sent,
                    "high_score": total_high_score,
                },
            }

    def save_daily_report(
        self,
        report_date: str,
        stats: Dict[str, Any],
        summary_markdown: str,
        emailed: bool = False,
        whatsapped: bool = False,
    ) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                INSERT INTO daily_reports (
                    report_date, leads_scraped, high_priority_leads,
                    emails_sent, whatsapps_sent, replies_received,
                    hot_leads_count, summary_markdown,
                    emailed_to_owner, whatsapped_to_owner, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(report_date) DO UPDATE SET
                    leads_scraped = excluded.leads_scraped,
                    high_priority_leads = excluded.high_priority_leads,
                    emails_sent = excluded.emails_sent,
                    whatsapps_sent = excluded.whatsapps_sent,
                    replies_received = excluded.replies_received,
                    hot_leads_count = excluded.hot_leads_count,
                    summary_markdown = excluded.summary_markdown,
                    emailed_to_owner = MAX(daily_reports.emailed_to_owner, excluded.emailed_to_owner),
                    whatsapped_to_owner = MAX(daily_reports.whatsapped_to_owner, excluded.whatsapped_to_owner),
                    created_at = excluded.created_at
                """,
                (
                    report_date,
                    stats.get("today_leads", 0),
                    stats.get("high_priority", 0),
                    stats.get("emails_today", 0),
                    stats.get("whatsapps_today", 0),
                    stats.get("replies_today", 0),
                    stats.get("hot_leads", 0),
                    summary_markdown,
                    1 if emailed else 0,
                    1 if whatsapped else 0,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM daily_reports WHERE report_date = ?", (report_date,)
            ).fetchone()
            return dict(row) if row else {}

    def get_daily_reports(self, limit: int = 30) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM daily_reports ORDER BY report_date DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # -------------------------------------------------------------------------
    # CUSTOMER PORTAL REQUESTS & BOOKINGS
    # -------------------------------------------------------------------------
    def create_customer_request(self, data: Dict[str, Any]) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lead_id = int(data.get("lead_id") or 0)
        with self.get_conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO customer_requests (
                    lead_id, business_name, customer_name, customer_email,
                    customer_phone, selected_package, budget_range,
                    preferred_call_time, project_notes, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'NEW_BOOKING', ?)
                """,
                (
                    lead_id,
                    data.get("business_name", "Valued Client"),
                    data.get("customer_name", ""),
                    data.get("customer_email", ""),
                    data.get("customer_phone", ""),
                    data.get("selected_package", "Website & Online Ordering"),
                    data.get("budget_range", "$499 - $999"),
                    data.get("preferred_call_time", ""),
                    data.get("project_notes", ""),
                    now,
                ),
            )
            req_id = cur.lastrowid
            if lead_id > 0:
                conn.execute(
                    "UPDATE leads SET status = 'HOT_LEAD', is_hot_lead = 1, updated_at = ? WHERE id = ?",
                    (now, lead_id),
                )
            row = conn.execute("SELECT * FROM customer_requests WHERE id = ?", (req_id,)).fetchone()
            return dict(row) if row else {}

    def get_customer_requests(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM customer_requests ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_autopilot_state(self) -> Dict[str, Any]:
        with self.get_conn() as conn:
            row = conn.execute("SELECT * FROM autopilot_state WHERE id = 1").fetchone()
            if not row:
                conn.execute(
                    "INSERT OR IGNORE INTO autopilot_state (id, rotation_index, current_city, current_category, total_cycles_completed, is_enabled, daily_quota_target) VALUES (1, 0, 'New York, NY, USA', 'Restaurants', 0, 1, 60)"
                )
                row = conn.execute("SELECT * FROM autopilot_state WHERE id = 1").fetchone()
            return dict(row) if row else {}

    def update_autopilot_state(
        self,
        rotation_index: Optional[int] = None,
        current_city: Optional[str] = None,
        current_category: Optional[str] = None,
        cycles: Optional[int] = None,
        is_enabled: Optional[int] = None,
        daily_quota: Optional[int] = None,
    ) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            cur_state = self.get_autopilot_state()
            new_idx = cur_state.get("rotation_index", 0) if rotation_index is None else rotation_index
            new_city = cur_state.get("current_city", "") if current_city is None else current_city
            new_cat = cur_state.get("current_category", "") if current_category is None else current_category
            new_cyc = cur_state.get("total_cycles_completed", 0) if cycles is None else cycles
            new_en = cur_state.get("is_enabled", 1) if is_enabled is None else is_enabled
            new_quota = cur_state.get("daily_quota_target", 60) if daily_quota is None else daily_quota

            conn.execute(
                """
                UPDATE autopilot_state SET
                    rotation_index = ?,
                    current_city = ?,
                    current_category = ?,
                    total_cycles_completed = ?,
                    last_run_at = ?,
                    is_enabled = ?,
                    daily_quota_target = ?
                WHERE id = 1
                """,
                (new_idx, new_city, new_cat, new_cyc, now, new_en, new_quota),
            )
            return self.get_autopilot_state()

    def mark_deal_won(self, lead_id: int, closing_note: str = "") -> bool:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_conn() as conn:
            conn.execute(
                """
                UPDATE leads SET
                    status = 'CLOSED_WON',
                    is_hot_lead = 1,
                    updated_at = ?
                WHERE id = ?
                """,
                (now, lead_id),
            )
            conn.execute(
                """
                INSERT INTO activity_logs (level, module, message, created_at)
                VALUES ('HOT_LEAD', 'DEAL_CLOSER', ?, ?)
                """,
                (f"🎉 DEAL WON! Client #{lead_id} agreed to proceed: {closing_note[:120]}", now),
            )
            return True


db = DatabaseManager()

