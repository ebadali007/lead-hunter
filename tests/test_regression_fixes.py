import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from config import settings
from database import DatabaseManager
import workers.ai_engine as ai_engine_mod
import workers.autopilot as autopilot_mod
import workers.email_worker as email_worker_mod
from workers.lead_scoring import compute_lead_score
from workers.maps_scraper import maps_scraper
import workers.orchestrator as orchestrator_mod
import workers.website_auditor as auditor_mod


def test_social_only_website_not_skipped_and_scores_high():
    """Facebook/Instagram/Linktree listings are kept for +40 social-only outreach (not dropped)."""
    res = asyncio.run(maps_scraper.extract_contact_channels("https://m.facebook.com/jam.antwerp"))
    assert res["facebook_url"] == "https://m.facebook.com/jam.antwerp"
    assert res["email"] == ""

    score, reasons = compute_lead_score(
        {
            "business_name": "Jam.",
            "website": "https://m.facebook.com/jam.antwerp",
            "phone": "+32 3 123 45 67",
            "rating": 4.4,
            "reviews_count": 85,
        },
        check_mx=False,
    )
    assert score >= 65
    assert any("no standalone website" in r for r in reasons)


def test_autopilot_ranks_needy_http_and_no_website_ahead_of_https(tmp_path, monkeypatch):
    """When Maps returns 10+ businesses, autopilot picks needy HTTP/no-website SMBs before HTTPS giants."""
    mgr = DatabaseManager(db_path=str(tmp_path / "rank_test.db"))
    for mod in (ai_engine_mod, autopilot_mod, email_worker_mod, orchestrator_mod, auditor_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")
    monkeypatch.setattr(settings, "LEAD_SCORE_THRESHOLD", 40)
    email_worker_mod.email_worker.imap_auth_failed = False

    monkeypatch.setattr(orchestrator_mod.orchestrator, "poll_all_replies_once", AsyncMock(return_value=0))
    monkeypatch.setattr(
        autopilot_mod.autopilot,
        "get_next_target",
        lambda: {
            "index": 0,
            "location": "Toulouse, France",
            "category": "restaurant",
            "country": "FR",
            "language": "fr",
            "total_available": 1,
        },
    )

    scraped_list = [
        {
            "business_name": "Big Modern Bistro",
            "category": "Restaurant",
            "location": "Toulouse, France",
            "website": "https://modern-bistro.fr",
            "phone": "+33 5 61 00 00 01",
            "rating": 4.8,
            "reviews_count": 5000,
        },
        {
            "business_name": "Another Modern Spot",
            "category": "Restaurant",
            "location": "Toulouse, France",
            "website": "https://another-modern.fr",
            "phone": "+33 5 61 00 00 02",
            "rating": 4.7,
            "reviews_count": 2100,
        },
        {
            "business_name": "Petit Http Bistro",
            "category": "Restaurant",
            "location": "Toulouse, France",
            "website": "http://petithttp.fr",
            "phone": "+33 5 61 00 00 03",
            "email": "bonjour@petithttp.fr",
            "rating": 4.3,
            "reviews_count": 65,
        },
        {
            "business_name": "Oh La Vache NoWeb",
            "category": "Restaurant",
            "location": "Toulouse, France",
            "website": "",
            "phone": "+33 5 61 00 00 04",
            "rating": 4.4,
            "reviews_count": 90,
        },
    ]

    monkeypatch.setattr(autopilot_mod.maps_scraper, "scrape_google_maps", AsyncMock(return_value=scraped_list))
    monkeypatch.setattr(
        autopilot_mod.maps_scraper,
        "extract_contact_channels",
        AsyncMock(return_value={"email": "", "instagram_url": "", "facebook_url": "", "contact_form_url": ""}),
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

    async def _fake_scan(url, cat=""):
        if not url:
            return {"has_website": False, "reachable": False, "technical_score": 15, "load_time_ms": 0, "is_https": False, "is_mobile_friendly": False, "detected_issues": ["No website"]}
        return {"has_website": True, "reachable": True, "technical_score": 45, "load_time_ms": 1200, "is_https": url.startswith("https://"), "is_mobile_friendly": True, "detected_issues": []}

    monkeypatch.setattr(auditor_mod.website_auditor, "run_technical_scan", _fake_scan)
    monkeypatch.setattr(auditor_mod.demo_generator, "generate_demo_for_lead", lambda l: ("", ""))
    monkeypatch.setattr(
        ai_engine_mod.ai_engine,
        "review_email_grammar",
        AsyncMock(side_effect=lambda email_body, **kw: email_body),
    )

    res = asyncio.run(
        autopilot_mod.autopilot.run_cycle(
            batch_limit=2,
            is_cloud=True,
            now_dt=datetime(2026, 11, 2, 10, 0, 0),
        )
    )
    assert res["ok"] is True
    saved_names = {l["business_name"] for l in mgr.get_leads(limit=10)}
    assert saved_names == {"Oh La Vache NoWeb", "Petit Http Bistro"}


def test_imap_sent_mail_sync_prevents_double_emailing(tmp_path, monkeypatch):
    """Sent Mail IMAP sync imports Cloud sends so a second runner skips duplicate outreach."""
    mgr = DatabaseManager(db_path=str(tmp_path / "sync_test.db"))
    monkeypatch.setattr(email_worker_mod, "db", mgr)

    lead_id = mgr.insert_lead(
        {
            "business_name": "Pizzeria Roma",
            "location": "Bologna, Italy",
            "email": "ciao@pizzeriaroma.it",
            "country": "IT",
            "language": "it",
        }
    )

    raw_hdr = (
        b"To: Pizzeria Roma <ciao@pizzeriaroma.it>\r\n"
        b"Date: Mon, 28 Dec 2026 10:15:00 +0100\r\n"
        b"Subject: sito web per pizzeria roma\r\n\r\n"
    )
    fake_mail = MagicMock()
    fake_mail.select.return_value = ("OK", [b"1"])
    fake_mail.search.return_value = ("OK", [b"1"])
    fake_mail.fetch.return_value = ("OK", [(b"1 (BODY[HEADER.FIELDS (TO DATE SUBJECT)] {95})", raw_hdr)])

    email_worker_mod.email_worker._sync_sent_mail_from_imap(fake_mail)
    lead = mgr.get_lead_by_id(lead_id)
    assert lead["email_sent"] == 1

    # Running sync a second time does not double-log the same Sent message
    email_worker_mod.email_worker._sync_sent_mail_from_imap(fake_mail)
    with mgr.get_conn() as conn:
        cnt = conn.execute("SELECT COUNT(*) FROM outreach_logs WHERE lead_id = ?", (lead_id,)).fetchone()[0]
    assert cnt == 1
