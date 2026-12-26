import asyncio
from datetime import datetime, timedelta, timezone
import json
import smtplib
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest

from config import settings
from database import DatabaseManager
import main as main_mod
import workers.deliverability as deliv_mod
import workers.email_worker as email_worker_mod


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    mgr = DatabaseManager(db_path=str(tmp_path / "test_step7.db"))
    for mod in (email_worker_mod, main_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "HARD_MAX_EMAIL_LIMIT", 40)
    monkeypatch.setattr(settings, "DAILY_EMAIL_LIMIT", 25)
    monkeypatch.setattr(settings, "SMTP_ACCOUNTS_JSON", "")
    monkeypatch.setattr(settings, "WARMUP_START_DATE", "")
    monkeypatch.setattr(settings, "GMAIL_ADDRESS", "founder@customstudio.eu")
    monkeypatch.setattr(settings, "GMAIL_APP_PASSWORD", "")
    monkeypatch.setattr(settings, "SMTP_USER", "founder@customstudio.eu")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "")
    monkeypatch.setattr(settings, "SENDER_EMAIL", "founder@customstudio.eu")
    email_worker_mod.email_worker.imap_auth_failed = False
    return mgr


def test_warmup_ramp_and_hard_max_cap():
    start = "2026-11-02"
    expected_first_10 = [5, 10, 10, 15, 15, 15, 20, 20, 20, 25]
    observed = []
    for day_offset in range(10):
        dt = datetime(2026, 11, 2, 10, 0) + timedelta(days=day_offset)
        cap, day_num = deliv_mod.get_warmup_daily_cap(start, configured_limit=40, now_dt=dt, hard_max=40)
        assert day_num == day_offset + 1
        observed.append(cap)
    assert observed == expected_first_10

    # Day 20 never exceeds single-mailbox hard max 40 even if configured limit is higher
    cap20, _ = deliv_mod.get_warmup_daily_cap(start, configured_limit=100, now_dt=datetime(2026, 11, 22, 10, 0), hard_max=40)
    assert cap20 == 40


def test_mon_fri_local_send_window_and_enforcement(test_db):
    # Monday 08:30 UTC -> 09:30 Paris (allowed morning slot)
    ok1, _ = deliv_mod.is_within_local_send_window("FR", now_dt=datetime(2026, 11, 2, 8, 30, tzinfo=timezone.utc))
    assert ok1 is True

    # Monday 12:30 Paris (11:30 UTC) -> lunch gap, blocked
    ok_lunch, _ = deliv_mod.is_within_local_send_window("FR", now_dt=datetime(2026, 11, 2, 11, 30, tzinfo=timezone.utc))
    assert ok_lunch is False

    # Monday 14:30 Paris (13:30 UTC) -> allowed afternoon slot
    ok_aft, _ = deliv_mod.is_within_local_send_window("FR", now_dt=datetime(2026, 11, 2, 13, 30, tzinfo=timezone.utc))
    assert ok_aft is True

    # Saturday 10:00 UTC -> weekend, blocked
    ok_wknd, r_wknd = deliv_mod.is_within_local_send_window("FR", now_dt=datetime(2026, 11, 7, 10, 0, tzinfo=timezone.utc))
    assert ok_wknd is False
    assert "OUTSIDE_SEND_WINDOW" in r_wknd

    lid = test_db.insert_lead(
        {"business_name": "Bistro Lyon", "location": "Lyon, France", "country": "FR", "language": "fr", "email": "contact@bistrolyon.fr"}
    )
    res_sat = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid,
            to_email="contact@bistrolyon.fr",
            subject="site web pour Bistro Lyon",
            body="Bonjour.",
            now_dt=datetime(2026, 11, 7, 10, 0),
        )
    )
    assert res_sat["status"] == "OUTSIDE_SEND_WINDOW"


def test_auto_pause_48h_on_failures_spam_and_bounce_rate(test_db):
    now = datetime(2026, 11, 2, 10, 0)
    lid = test_db.insert_lead(
        {"business_name": "Dentiste Paris", "location": "Lyon, France", "country": "FR", "email": "contact@dentisteparis.fr"}
    )

    # Case A: 3 consecutive FAILED SMTP sends -> triggers 48h pause
    for i in range(3):
        test_db.record_outreach(
            lead_id=lid,
            channel="EMAIL",
            recipient=f"b{i}@example.fr",
            subject="s",
            message_body="b",
            delivery_status="FAILED",
            error_message="Connection unexpectedly closed",
            now_dt=now + timedelta(minutes=i),
        )
    st_fail = test_db.evaluate_outreach_health_and_maybe_pause(now_dt=now + timedelta(minutes=5))
    assert st_fail["paused"] is True
    assert "consecutive failed" in st_fail["reason"].lower()

    # Subsequent send_email refuses while paused
    r_paused = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid, to_email="contact@dentisteparis.fr", subject="hi", body="hello", now_dt=now + timedelta(hours=2)
        )
    )
    assert r_paused["status"] == "PAUSED_DELIVERABILITY"

    # Case B: Clear pause and trigger on 550/554 spam block
    test_db.clear_outreach_pause(now_dt=now + timedelta(hours=50))
    t2 = now + timedelta(hours=51)
    test_db.record_outreach(
        lead_id=lid,
        channel="EMAIL",
        recipient="bad@test.fr",
        subject="s",
        message_body="b",
        delivery_status="FAILED",
        error_message="554 5.7.1 Message rejected as spam",
        now_dt=t2,
    )
    st_spam = test_db.evaluate_outreach_health_and_maybe_pause(now_dt=t2 + timedelta(minutes=1))
    assert st_spam["paused"] is True
    assert "spam" in st_spam["reason"].lower()

    # Case C: Clear pause and trigger on bounce rate > 3% over last 50 sends (48 SENT + 2 BOUNCED = 4%)
    test_db.clear_outreach_pause(now_dt=t2 + timedelta(hours=50))
    t3 = t2 + timedelta(hours=51)
    for idx in range(48):
        test_db.record_outreach(
            lead_id=lid,
            channel="EMAIL",
            recipient=f"ok{idx}@biz.fr",
            subject="s",
            message_body="b",
            delivery_status="SENT",
            now_dt=t3 + timedelta(minutes=idx),
        )
    for b_idx in range(2):
        test_db.record_outreach(
            lead_id=lid,
            channel="EMAIL",
            recipient=f"bnc{b_idx}@biz.fr",
            subject="s",
            message_body="b",
            delivery_status="BOUNCED",
            error_message="550 user unknown",
            now_dt=t3 + timedelta(minutes=48 + b_idx),
        )
    st_bnc = test_db.evaluate_outreach_health_and_maybe_pause(now_dt=t3 + timedelta(hours=1))
    assert st_bnc["paused"] is True
    assert "bounce rate" in st_bnc["reason"].lower()


def test_smtp_retry_backoff_and_no_retry_on_5xx_or_fake_sent(test_db, monkeypatch):
    # 1. Transient failure retries max 2 times (3 total attempts) and succeeds on 3rd attempt
    attempts = {"n": 0}

    class FakeFlakySMTP:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def ehlo(self):
            pass

        def starttls(self, **k):
            pass

        def login(self, u, p):
            pass

        def sendmail(self, frm, to, msg):
            attempts["n"] += 1
            if attempts["n"] < 3:
                raise smtplib.SMTPServerDisconnected("Connection unexpectedly closed")

    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.customstudio.eu")
    monkeypatch.setattr(settings, "SMTP_PORT", 587)
    monkeypatch.setattr(email_worker_mod, "_IPv4SMTP", FakeFlakySMTP)
    with patch("workers.email_worker.time.sleep") as mock_sleep:
        ok, info = email_worker_mod._send_gmail_smtp(
            ["a@biz.fr"],
            "raw",
            account={"host": "smtp.customstudio.eu", "port": 587, "user": "u", "password": "p", "email": "u@customstudio.eu"},
            max_retries=2,
            backoff_base=1.5,
        )
    assert ok is True
    assert info == "SENT"
    assert attempts["n"] == 3
    assert mock_sleep.call_count == 2  # exponential backoff on retries 1 & 2

    # 2. Permanent 5xx MUST NOT retry and NEVER logs SENT in DB
    perm_attempts = {"n": 0}

    class Fake550SMTP(FakeFlakySMTP):
        def sendmail(self, frm, to, msg):
            perm_attempts["n"] += 1
            raise smtplib.SMTPDataError(550, b"5.1.1 User Unknown")

    monkeypatch.setattr(email_worker_mod, "_IPv4SMTP", Fake550SMTP)
    monkeypatch.setattr(settings, "DRY_RUN", False)
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "app-secret-123")
    monkeypatch.setattr(email_worker_mod.GmailWorker, "_is_deliverable_domain", staticmethod(lambda _e: True))

    lid = test_db.insert_lead({"business_name": "Cafe Berlin", "location": "Lyon, France", "country": "FR", "email": "bad@cafelyon.fr"})
    res_fail = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid,
            to_email="bad@cafelyon.fr",
            subject="test",
            body="body",
            now_dt=datetime(2026, 11, 2, 10, 0),
        )
    )
    assert perm_attempts["n"] == 1  # NO retry on 5xx!
    assert res_fail["ok"] is False
    assert res_fail["status"] == "FAILED"
    logs = test_db.get_outreach_logs(limit=5)
    assert logs[0]["delivery_status"] == "FAILED"
    assert test_db.get_lead_by_id(lid)["email_sent"] == 0


def test_multi_mailbox_round_robin_and_preflight_endpoint(test_db, monkeypatch):
    accounts = [
        {"email": "a1@studio.eu", "user": "a1@studio.eu", "password": "p1", "host": "smtp.zoho.eu", "port": 587, "daily_cap": 25},
        {"email": "a2@studio.eu", "user": "a2@studio.eu", "password": "p2", "host": "smtp.zoho.eu", "port": 587, "daily_cap": 25},
    ]
    monkeypatch.setattr(settings, "SMTP_ACCOUNTS_JSON", json.dumps(accounts))
    t0 = datetime(2026, 11, 2, 10, 0)
    test_db.set_warmup_start_date("2026-11-02")

    sent_accounts = []
    for i in range(4):
        lid = test_db.insert_lead({"business_name": f"Biz {i}", "location": "Lyon, France", "country": "FR", "email": f"c{i}@biz{i}.fr"})
        res = asyncio.run(
            email_worker_mod.email_worker.send_email(
                lead_id=lid, to_email=f"c{i}@biz{i}.fr", subject="hi", body="hello", now_dt=t0 + timedelta(minutes=i)
            )
        )
        assert res["status"] == "DRY_RUN"
        sent_accounts.append(res["sender_account"])
    assert sent_accounts == ["a1@studio.eu", "a2@studio.eu", "a1@studio.eu", "a2@studio.eu"]

    # Preflight endpoint reports DNS + login + warm-up + DRY_RUN cleanly
    test_db.set_warmup_start_date(datetime.now().strftime("%Y-%m-%d"))

    class OkSMTP:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def ehlo(self):
            pass

        def starttls(self, **k):
            pass

        def login(self, u, p):
            pass

    class OkIMAP:
        def __init__(self, *a, **k):
            pass

        def login(self, u, p):
            pass

        def logout(self):
            pass

    with (
        patch.object(
            deliv_mod,
            "_query_txt_records",
            side_effect=lambda name: (
                ["v=spf1 include:zoho.eu ~all"]
                if name == "studio.eu"
                else ["v=DMARC1; p=quarantine"]
                if name == "_dmarc.studio.eu"
                else ["v=DKIM1; p=MIIBIjANBgk"]
                if "._domainkey." in name
                else []
            ),
        ),
        patch.object(email_worker_mod, "_IPv4SMTP", OkSMTP),
        patch.object(email_worker_mod.imaplib, "IMAP4_SSL", OkIMAP),
    ):
        client = TestClient(main_mod.app)
        resp = client.get("/api/preflight")
        assert resp.status_code == 200
        data = resp.json()
        assert data["dry_run"] is True
        assert data["spf_ok"] is True
        assert data["dkim_ok"] is True
        assert data["dmarc_ok"] is True
        assert data["smtp_ok"] is True
        assert data["imap_ok"] is True
        assert data["accounts_count"] == 2
        assert data["warmup_day"] == 1
        assert data["per_mailbox_cap"] == 5

        # Also verify direct count on simulated day t0
        test_db.set_warmup_start_date("2026-11-02")
        pf_t0 = asyncio.run(email_worker_mod.email_worker.run_preflight_checks(now_dt=t0))
        assert pf_t0["emails_today"] == 4
        assert pf_t0["warmup_day"] == 1
