import asyncio
from datetime import datetime
from email import message_from_string
from unittest.mock import patch

import pytest

from config import settings
from database import DatabaseManager
import workers.ai_engine as ai_engine_mod
import workers.email_worker as email_worker_mod
import workers.orchestrator as orchestrator_mod


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    mgr = DatabaseManager(db_path=str(tmp_path / "test_step6.db"))
    for mod in (ai_engine_mod, email_worker_mod, orchestrator_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "append_self_learning_insight", lambda _s: None)
    monkeypatch.setattr(settings, "GMAIL_ADDRESS", "zai@customstudio.eu")
    monkeypatch.setattr(settings, "SMTP_USER", "zai@customstudio.eu")
    monkeypatch.setattr(settings, "SENDER_EMAIL", "zai@customstudio.eu")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "")
    monkeypatch.setattr(settings, "SMTP_ACCOUNTS_JSON", "")
    monkeypatch.setattr(settings, "SENDER_NAME", "Zai Ebad")
    monkeypatch.setattr(settings, "AGENCY_NAME", "Zai Digital")
    email_worker_mod.email_worker.imap_auth_failed = False
    return mgr


def test_compliance_footer_appended_and_headers_present(test_db, monkeypatch):
    lid = test_db.insert_lead(
        {
            "business_name": "Bistro Lyon",
            "location": "Lyon, France",
            "country": "FR",
            "language": "fr",
            "email": "bonjour@bistrolyon.fr",
        }
    )

    # 1. Verify DRY_RUN stores localized French compliance footer on cold email
    mon_morning = datetime(2026, 11, 2, 10, 0, 0)
    res = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid,
            to_email="bonjour@bistrolyon.fr",
            subject="site web pour Bistro Lyon",
            body="Bonjour, message court.",
            is_reply=False,
            now_dt=mon_morning,
        )
    )
    assert res["status"] == "DRY_RUN"
    logs = test_db.get_outreach_logs(limit=5)
    assert "Google Maps" in logs[0]["message_body"]
    assert "STOP" in logs[0]["message_body"]

    # 2. Verify plain-text MIME + List-Unsubscribe + Message-ID + Date headers
    monkeypatch.setattr(settings, "GMAIL_APP_PASSWORD", "abcd1234efgh5678")
    captured = {}

    def fake_smtp(to_addrs, raw_msg, timeout=30):
        captured["raw"] = raw_msg
        return True, "SENT"

    with patch.object(email_worker_mod, "_send_gmail_smtp", side_effect=fake_smtp):
        ok, _ = email_worker_mod.email_worker._send_smtp_sync(
            to_email="bonjour@bistrolyon.fr",
            subject="site web pour Bistro Lyon",
            body=logs[0]["message_body"],
            bypass_bounce_guard=True,
            use_rich_audit_layout=False,
            attach_screenshot=False,
        )
        assert ok is True

    parsed = message_from_string(captured["raw"])
    assert parsed.get_content_type() == "text/plain"
    assert "<mailto:zai@customstudio.eu?subject=unsubscribe>" in (parsed.get("List-Unsubscribe") or "")
    assert parsed.get("Message-ID")
    assert parsed.get("Date")


def test_suppression_list_opt_out_import_and_export(test_db):
    lid = test_db.insert_lead(
        {
            "business_name": "Salon Paris",
            "location": "Lyon, France",
            "country": "FR",
            "language": "fr",
            "email": "contact@salonparis.fr",
        }
    )

    # Reply STOP -> adds to suppression_list (email + domain)
    asyncio.run(
        orchestrator_mod.orchestrator.process_incoming_reply(
            lead=test_db.get_lead_by_id(lid),
            channel="EMAIL",
            sender_address="contact@salonparis.fr",
            message_text="STOP",
        )
    )
    suppressed, reason = test_db.is_suppressed("contact@salonparis.fr")
    assert suppressed is True
    assert reason == "NOT_INTERESTED"

    # Another address on same business domain is also suppressed
    sup_dom, _ = test_db.is_suppressed("autre@salonparis.fr")
    assert sup_dom is True

    # Sending to suppressed address fails with BLOCKED_DUPLICATE_GUARD
    r_blk = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid,
            to_email="contact@salonparis.fr",
            subject="test",
            body="test",
        )
    )
    assert r_blk["status"] == "BLOCKED_DUPLICATE_GUARD"

    # Manual import & CSV export
    imported = test_db.import_suppression_entries("opt1@testbiz.es\n@blockeddom.it, opt2@other.pt")
    assert imported == 3
    assert test_db.is_suppressed("opt1@testbiz.es")[0] is True
    assert test_db.is_suppressed("any@blockeddom.it")[0] is True
    csv_out = test_db.export_suppression_csv()
    assert "opt1@testbiz.es" in csv_out
    assert "blockeddom.it" in csv_out
