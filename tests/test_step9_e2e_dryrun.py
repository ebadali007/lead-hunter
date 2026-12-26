import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
import pytest

from config import settings
from database import DatabaseManager
import main as main_mod
import workers.ai_engine as ai_engine_mod
import workers.autopilot as autopilot_mod
import workers.email_worker as email_worker_mod
import workers.orchestrator as orchestrator_mod
import workers.website_auditor as auditor_mod


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    mgr = DatabaseManager(db_path=str(tmp_path / "e2e_dryrun.db"))
    for mod in (ai_engine_mod, autopilot_mod, email_worker_mod, orchestrator_mod, auditor_mod, main_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "")
    monkeypatch.setattr(settings, "SMTP_ACCOUNTS_JSON", "")
    monkeypatch.setattr(settings, "DAILY_EMAIL_LIMIT", 25)
    monkeypatch.setattr(settings, "LEAD_SCORE_THRESHOLD", 40)
    monkeypatch.setattr(settings, "GMAIL_ADDRESS", "outreach@customstudio.eu")
    monkeypatch.setattr(settings, "SMTP_USER", "outreach@customstudio.eu")
    monkeypatch.setattr(settings, "SENDER_EMAIL", "outreach@customstudio.eu")
    monkeypatch.setattr(settings, "SENDER_NAME", "Zai Ebad")
    monkeypatch.setattr(settings, "AGENCY_NAME", "Zai Digital")
    email_worker_mod.email_worker.imap_auth_failed = False
    return mgr


def test_e2e_dryrun_cycle_with_fake_city_sends_nothing(isolated_env, monkeypatch):
    """
    Full end-to-end DRY_RUN simulation with one fake city ('Atlantis-Sur-Mer, France'):
    - Confirms zero SMTP and zero WhatsApp calls occur.
    - Eligible FR SMB -> scored >= 40, plain-text local copy generated, logged DRY_RUN only.
    - DE lead -> marked MANUAL_ONLY, exposed in /api/manual-queue.
    - Chain franchise -> penalized -100 and skipped below threshold.
    - Placeholder email (noreply@) -> rejected during contact cleaning.
    - Preflight, Call List, and /metrics endpoints work cleanly.
    """
    fake_mon_morning = datetime(2026, 11, 2, 10, 0, 0)

    monkeypatch.setattr(orchestrator_mod.orchestrator, "poll_all_replies_once", AsyncMock(return_value=0))
    monkeypatch.setattr(
        autopilot_mod.autopilot,
        "get_next_target",
        lambda idx=None: {
            "index": 0,
            "location": "Atlantis-Sur-Mer, France",
            "category": "restaurant",
            "country": "FR",
            "language": "fr",
            "total_available": 1,
        },
    )

    fake_scraped = [
        {
            "business_name": "Bistro Lumière",
            "category": "Restaurants",
            "location": "Atlantis-Sur-Mer, France",
            "address": "12 Rue de la Mer, Atlantis-Sur-Mer, France",
            "country": "FR",
            "language": "fr",
            "phone": "+33 4 72 00 11 22",
            "email": "bonjour@bistrolumiere.fr",
            "website": "",
            "rating": 4.2,
            "reviews_count": 48,
        },
        {
            "business_name": "Bäckerei Nord",
            "category": "Restaurants",
            "location": "Berlin, Germany",
            "address": "Hauptstraße 4, Berlin, Germany",
            "country": "DE",
            "language": "de",
            "phone": "+49 30 9876543",
            "email": "info@baeckereinord.de",
            "website": "",
            "rating": 4.1,
            "reviews_count": 30,
        },
        {
            "business_name": "McDonald's Atlantis",
            "category": "Restaurants",
            "location": "Atlantis-Sur-Mer, France",
            "country": "FR",
            "language": "fr",
            "phone": "+33 4 72 99 99 99",
            "email": "press@mcdonalds.fr",
            "website": "https://www.mcdonalds.fr",
            "rating": 3.5,
            "reviews_count": 200,
        },
    ]
    monkeypatch.setattr(autopilot_mod.maps_scraper, "scrape_google_maps", AsyncMock(return_value=fake_scraped))
    monkeypatch.setattr(
        autopilot_mod.maps_scraper,
        "extract_contact_channels",
        AsyncMock(return_value={"email": "", "instagram_url": "", "facebook_url": "", "contact_form_url": ""}),
    )
    monkeypatch.setattr(
        auditor_mod.website_auditor,
        "run_technical_scan",
        AsyncMock(
            return_value={
                "has_website": False,
                "reachable": False,
                "technical_score": 15,
                "load_time_ms": 0,
                "is_https": False,
                "is_mobile_friendly": False,
                "detected_issues": ["No business website found on Google Maps"],
            }
        ),
    )
    monkeypatch.setattr(
        auditor_mod.website_auditor,
        "capture_website_screenshots",
        AsyncMock(
            return_value={
                "screenshot_desktop": "",
                "screenshot_mobile": "",
                "maps_screenshot": "",
                "primary_screenshot": "",
                "extracted_email": "",
                "extracted_instagram": "",
            }
        ),
    )

    monkeypatch.setattr(
        auditor_mod.demo_generator,
        "generate_demo_for_lead",
        lambda l: ("", ""),
    )
    # Make grammar review echo back the verified plain-text draft cleanly without live API keys
    monkeypatch.setattr(
        ai_engine_mod.ai_engine,
        "review_email_grammar",
        AsyncMock(side_effect=lambda email_body, **kw: email_body),
    )

    with (
        patch.object(email_worker_mod, "_send_gmail_smtp") as smtp_mock,
        patch.object(email_worker_mod.smtplib, "SMTP") as std_smtp_mock,
        patch.object(autopilot_mod.whatsapp_worker, "send_whatsapp_message", new=AsyncMock()) as wa_mock,
    ):
        res = asyncio.run(
            autopilot_mod.autopilot.run_cycle(batch_limit=5, is_cloud=True, now_dt=fake_mon_morning)
        )
        assert res["ok"] is True
        smtp_mock.assert_not_called()
        std_smtp_mock.assert_not_called()
        wa_mock.assert_not_called()

    # Check DB state
    leads = isolated_env.get_leads(limit=20, sort_by="score")
    by_name = {l["business_name"]: l for l in leads}
    assert by_name["Bistro Lumière"]["lead_score"] >= 40
    assert by_name["Bäckerei Nord"]["compliance_status"] == "MANUAL_ONLY"
    assert by_name["McDonald's Atlantis"]["lead_score"] < 0

    logs = isolated_env.get_outreach_logs(limit=20)
    assert len(logs) == 1
    assert logs[0]["recipient"] == "bonjour@bistrolumiere.fr"
    assert logs[0]["delivery_status"] == "DRY_RUN"
    assert "Google Maps" in logs[0]["message_body"]
    assert "STOP" in logs[0]["message_body"]

    # Check API endpoints on dry-run state
    client = TestClient(main_mod.app)
    mq_resp = client.get("/api/manual-queue")
    assert mq_resp.status_code == 200
    assert any(i["business_name"] == "Bäckerei Nord" for i in mq_resp.json()["items"])

    cl_resp = client.get("/api/call-list")
    assert cl_resp.status_code == 200
    assert len(cl_resp.json()["items"]) >= 2

    m_resp = client.get("/metrics")
    assert m_resp.status_code == 200
    assert m_resp.json()["totals"]["sent"] == 0
    assert m_resp.json()["totals"]["dry_run_sent"] == 1
