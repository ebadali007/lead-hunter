import asyncio
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from config import settings
from database import DatabaseManager
import workers.autopilot as autopilot_mod
import workers.email_worker as email_worker_mod


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_step1.db"
    test_mgr = DatabaseManager(db_path=str(db_file))
    monkeypatch.setattr("database.db", test_mgr)
    monkeypatch.setattr(email_worker_mod, "db", test_mgr)
    monkeypatch.setattr(autopilot_mod, "db", test_mgr)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "DAILY_EMAIL_LIMIT", 25)
    return test_mgr


def test_migration_backfill_stops_duplicate_spam_leads(tmp_path):
    """Simulate legacy DB with 23 duplicate logs like antlerkitchenbar.com and verify backfill locks sequence."""
    db_file = tmp_path / "legacy.db"
    conn = sqlite3.connect(db_file)
    conn.executescript(
        """
        CREATE TABLE leads (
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
            email_sent INTEGER DEFAULT 1,
            whatsapp_sent INTEGER DEFAULT 0,
            status TEXT DEFAULT 'CONTACTED',
            is_hot_lead INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE outreach_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            channel TEXT NOT NULL,
            recipient TEXT NOT NULL,
            subject TEXT DEFAULT '',
            message_body TEXT NOT NULL,
            delivery_status TEXT DEFAULT 'SENT',
            error_message TEXT DEFAULT '',
            sent_date TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            channel TEXT NOT NULL,
            sender TEXT NOT NULL,
            sender_address TEXT DEFAULT '',
            message_text TEXT NOT NULL,
            detected_intent TEXT DEFAULT 'GENERAL',
            external_msg_id TEXT DEFAULT '',
            learned_insight TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE daily_reports (id INTEGER PRIMARY KEY AUTOINCREMENT, report_date TEXT UNIQUE NOT NULL);
        CREATE TABLE activity_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, level TEXT, module TEXT, message TEXT, created_at TEXT);
        CREATE TABLE customer_requests (id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER, business_name TEXT);
        CREATE TABLE autopilot_state (
            id INTEGER PRIMARY KEY,
            rotation_index INTEGER DEFAULT 0,
            current_city TEXT DEFAULT '',
            current_category TEXT DEFAULT '',
            total_cycles_completed INTEGER DEFAULT 0,
            last_run_at TEXT DEFAULT '',
            is_enabled INTEGER DEFAULT 1,
            daily_quota_target INTEGER DEFAULT 60
        );
        """
    )
    conn.execute(
        "INSERT INTO leads (business_name, email, email_sent, status, created_at, updated_at) VALUES (?, ?, 1, 'CONTACTED', '2026-12-01 10:00:00', '2026-12-15 10:00:00')",
        ("Antler Kitchen", "info@antlerkitchenbar.com"),
    )
    for i in range(23):
        conn.execute(
            "INSERT INTO outreach_logs (lead_id, channel, recipient, subject, message_body, delivery_status, sent_date, created_at) VALUES (1, 'EMAIL', 'info@antlerkitchenbar.com', 's', 'b', 'SENT', '2026-12-10', '2026-12-10 10:00:00')"
        )
    conn.commit()
    conn.close()

    mgr = DatabaseManager(db_path=str(db_file))
    lead = mgr.get_lead_by_id(1)
    assert lead["followup_count"] == 22
    assert lead["last_emailed_at"] == "2026-12-10 10:00:00"
    assert lead["status"] == "SEQUENCE_COMPLETE"
    assert mgr.get_leads_needing_followup(now_dt=datetime(2026, 12, 26, 12, 0)) == []

    # Idempotency check: re-initializing does not break or reset counts
    mgr2 = DatabaseManager(db_path=str(db_file))
    assert mgr2.get_lead_by_id(1)["followup_count"] == 22


def test_30_autopilot_cycles_max_3_emails(temp_db, monkeypatch):
    """Simulate 30 daily autopilot cycles over fake time; assert max 3 emails total (Day 0, Day 4, Day 10) and no double logs."""
    lead_id = temp_db.insert_lead(
        {
            "business_name": "Bistro Lyon",
            "category": "Restaurant",
            "location": "Lyon, France",
            "email": "bonjour@bistrolyon.fr",
            "website": "",
            "status": "AUDITED",
        }
    )

    t0 = datetime(2026, 11, 2, 10, 0, 0)  # Monday

    # Mock external I/O (replies polling, maps scraping, website auditor, AI pitch)
    monkeypatch.setattr(autopilot_mod.orchestrator, "poll_all_replies_once", AsyncMock(return_value=0))
    monkeypatch.setattr(autopilot_mod.maps_scraper, "scrape_google_maps", AsyncMock(return_value=[]))
    monkeypatch.setattr(
        autopilot_mod.ai_engine,
        "generate_followup_pitch",
        AsyncMock(side_effect=lambda lead, step: {"subject": f"followup {step}", "body": f"Body {step}"}),
    )

    async def _run_30_days():
        with patch.object(email_worker_mod, "_send_gmail_smtp") as smtp_mock:
            # Cycle 0 (Day 0): send initial email
            res0 = await email_worker_mod.email_worker.send_email(
                lead_id=lead_id,
                to_email="bonjour@bistrolyon.fr",
                subject="site web pour Bistro Lyon",
                body="Bonjour...",
                is_reply=False,
                is_followup=False,
                now_dt=t0,
            )
            assert res0["status"] == "DRY_RUN"

            # Cycles 1..30 (Days 1..30): run autopilot cycle each day
            for day in range(1, 31):
                fake_now = t0 + timedelta(days=day)
                await autopilot_mod.autopilot.run_cycle(batch_limit=5, is_cloud=True, now_dt=fake_now)

            # SMTP must NEVER be called while DRY_RUN=True
            smtp_mock.assert_not_called()

    asyncio.run(_run_30_days())

    with temp_db.get_conn() as conn:
        logs = conn.execute(
            "SELECT * FROM outreach_logs WHERE lead_id = ? ORDER BY id ASC", (lead_id,)
        ).fetchall()
        dates = [r["sent_date"] for r in logs]

    # Exactly 3 emails: Day 0 (Nov 2), Day 4 (Nov 6), Day 10 (Nov 12)
    assert len(logs) == 3
    assert dates == ["2026-11-02", "2026-11-06", "2026-11-12"]
    assert all(r["delivery_status"] == "DRY_RUN" for r in logs)

    lead = temp_db.get_lead_by_id(lead_id)
    assert lead["followup_count"] == 2
    assert lead["status"] == "SEQUENCE_COMPLETE"


def test_duplicate_guard_cooldown_and_dnc(temp_db):
    """Verify hard safety net blocks 4th email, <72h repeat, and do_not_contact leads/domains."""
    lead_id = temp_db.insert_lead(
        {
            "business_name": "Salon Bella",
            "category": "Salon",
            "location": "Milan, Italy",
            "email": "ciao@salonbella.it",
        }
    )
    t0 = datetime(2026, 11, 2, 10, 0, 0)

    async def _checks():
        r1 = await email_worker_mod.email_worker.send_email(
            lead_id=lead_id, to_email="ciao@salonbella.it", subject="s1", body="b1", now_dt=t0
        )
        assert r1["ok"] is True

        # Within 72h -> blocked even if called directly
        r_cool = await email_worker_mod.email_worker.send_email(
            lead_id=lead_id, to_email="ciao@salonbella.it", subject="s2", body="b2", now_dt=t0 + timedelta(hours=48)
        )
        assert r_cool["status"] == "BLOCKED_DUPLICATE_GUARD"

        # 2 more spaced >72h apart reach total=3, then 4th is blocked
        r2 = await email_worker_mod.email_worker.send_email(
            lead_id=lead_id, to_email="ciao@salonbella.it", subject="s2", body="b2", is_followup=True, now_dt=t0 + timedelta(hours=96)
        )
        r3 = await email_worker_mod.email_worker.send_email(
            lead_id=lead_id, to_email="ciao@salonbella.it", subject="s3", body="b3", is_followup=True, now_dt=t0 + timedelta(hours=240)
        )
        assert r2["ok"] and r3["ok"]

        r4 = await email_worker_mod.email_worker.send_email(
            lead_id=lead_id, to_email="ciao@salonbella.it", subject="s4", body="b4", is_followup=True, now_dt=t0 + timedelta(hours=400)
        )
        assert r4["status"] == "BLOCKED_DUPLICATE_GUARD"

        # Domain-level do_not_contact guard
        lead_dnc = temp_db.insert_lead(
            {"business_name": "Clinic A", "email": "frontdesk@clinica.fr"}
        )
        with temp_db.get_conn() as conn:
            conn.execute("UPDATE leads SET do_not_contact = 1 WHERE id = ?", (lead_dnc,))
        r_dnc = await email_worker_mod.email_worker.send_email(
            lead_id=0, to_email="owner@clinica.fr", subject="hi", body="hi", now_dt=t0
        )
        assert r_dnc["status"] == "BLOCKED_DUPLICATE_GUARD"

    asyncio.run(_checks())
