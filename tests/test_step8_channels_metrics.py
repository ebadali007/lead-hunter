import asyncio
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
def test_db(tmp_path, monkeypatch):
    mgr = DatabaseManager(db_path=str(tmp_path / "test_step8.db"))
    for mod in (ai_engine_mod, autopilot_mod, email_worker_mod, orchestrator_mod, auditor_mod, main_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "LEAD_SCORE_THRESHOLD", 40)
    return mgr


def test_manual_outreach_queue_and_no_whatsapp_autosend(test_db, monkeypatch):
    # Ensure autopilot NEVER auto-calls whatsapp_worker.send_whatsapp_message
    monkeypatch.setattr(autopilot_mod.orchestrator, "poll_all_replies_once", AsyncMock(return_value=0))
    monkeypatch.setattr(
        autopilot_mod.maps_scraper,
        "scrape_google_maps",
        AsyncMock(
            return_value=[
                {
                    "business_name": "Bäckerei Schmidt",
                    "category": "Restaurants",
                    "location": "Berlin, Germany",
                    "country": "DE",
                    "language": "de",
                    "phone": "+49 30 1234567",
                    "email": "",
                    "website": "",
                    "rating": 4.2,
                    "reviews_count": 45,
                }
            ]
        ),
    )

    async def fake_audit(lead):
        rep = {"verified_facts": [{"key": "no_website", "text": "Kein Website-Link"}], "skip_outreach": False}
        test_db.update_lead_audit_and_drafts(lead["id"], "HIGH", 90, rep, "website für Bäckerei Schmidt", "Hallo...", "")
        test_db.update_lead_score(lead["id"], 65)
        res = test_db.get_lead_by_id(lead["id"])
        res["audit_report"] = rep
        return res

    monkeypatch.setattr(auditor_mod.website_auditor, "audit_lead_and_prepare_outreach", fake_audit)

    with patch.object(autopilot_mod.whatsapp_worker, "send_whatsapp_message", new=AsyncMock()) as wa_mock:
        asyncio.run(autopilot_mod.autopilot.run_cycle(batch_limit=1, is_cloud=True))
        wa_mock.assert_not_called()

    client = TestClient(main_mod.app)
    resp = client.get("/api/manual-queue")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) == 1
    item = items[0]
    assert item["business_name"] == "Bäckerei Schmidt"
    assert item["wa_me_url"].startswith("https://wa.me/49301234567?text=")
    assert "google" in item["whatsapp_message"].lower()
    assert len(item["call_opener"].splitlines()) >= 2

    # Mark contacted & replied via API
    r_c = client.post(f"/api/manual-queue/{item['id']}/mark", json={"action": "contacted"})
    assert r_c.status_code == 200
    assert test_db.get_lead_by_id(item["id"])["manual_contacted"] == 1

    r_r = client.post(f"/api/manual-queue/{item['id']}/mark", json={"action": "replied", "note": "Ja, gerne!"})
    assert r_r.status_code == 200
    assert test_db.get_lead_by_id(item["id"])["status"] == "REPLIED"


def test_daily_call_list_limit_20_and_result_updates(test_db):
    # Insert 25 callable leads with varying lead_score values
    top_id = None
    low_id = None
    for i in range(25):
        score = 50 + i * 2
        lid = test_db.insert_lead(
            {
                "business_name": f"Bistro {i}",
                "category": "Restaurants",
                "location": "Lyon, France",
                "country": "FR",
                "language": "fr",
                "phone": f"+33 4 72 00 00 {i:02d}",
                "lead_score": score,
                "website": "",
            }
        )
        if i == 24:
            top_id = lid
        if i == 0:
            low_id = lid

    client = TestClient(main_mod.app)
    resp = client.get("/api/call-list")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) == 20
    assert items[0]["id"] == top_id
    assert len(items[0]["call_opener"].splitlines()) == 3
    assert "Bonjour" in items[0]["call_opener"]

    # Record interested -> HOT_LEAD
    r1 = client.post(f"/api/call-list/{top_id}/result", json={"result": "interested", "notes": "Call back Thu"})
    assert r1.status_code == 200
    assert test_db.get_lead_by_id(top_id)["is_hot_lead"] == 1
    assert test_db.get_lead_by_id(top_id)["status"] == "HOT_LEAD"

    # Record not_interested -> NOT_INTERESTED + do_not_contact
    r2 = client.post(f"/api/call-list/{low_id}/result", json={"result": "not_interested"})
    assert r2.status_code == 200
    assert test_db.get_lead_by_id(low_id)["do_not_contact"] == 1
    assert test_db.get_lead_by_id(low_id)["status"] == "NOT_INTERESTED"


def test_metrics_endpoint_breakdown_by_country_and_category(test_db):
    fr_id = test_db.insert_lead(
        {"business_name": "Cafe Lyon", "category": "Restaurants", "location": "Lyon, France", "country": "FR", "language": "fr", "email": "hi@cafelyon.fr"}
    )
    es_id = test_db.insert_lead(
        {"business_name": "Clinica Sevilla", "category": "Dentists", "location": "Sevilla, Spain", "country": "ES", "language": "es", "email": "hola@clinicasevilla.es"}
    )

    test_db.record_outreach(fr_id, "EMAIL", "hi@cafelyon.fr", "s1", "b1", delivery_status="SENT")
    test_db.record_outreach(es_id, "EMAIL", "hola@clinicasevilla.es", "s2", "b2", delivery_status="SENT")

    # Auto-reply + human hot reply + meeting + deal won on FR
    test_db.add_conversation_message(fr_id, "EMAIL", "CLIENT", "hi@cafelyon.fr", "Out of office", "AUTO_REPLY")
    test_db.add_conversation_message(fr_id, "EMAIL", "CLIENT", "hi@cafelyon.fr", "Yes please send mockup!", "HOT_LEAD")
    test_db.create_customer_request(
        {
            "lead_id": fr_id,
            "business_name": "Cafe Lyon",
            "customer_name": "Owner",
            "customer_email": "hi@cafelyon.fr",
            "selected_package": "Growth",
            "budget_range": "$500",
            "preferred_call_time": "Tue 10am",
        }
    )
    test_db.mark_deal_won(fr_id, "Signed contract")

    # Hard bounce on ES -> marks email log BOUNCED
    test_db.add_conversation_message(es_id, "EMAIL", "CLIENT", "hola@clinicasevilla.es", "550 5.1.1 user unknown", "BOUNCE")

    client = TestClient(main_mod.app)
    resp = client.get("/metrics")
    assert resp.status_code == 200
    data = resp.json()
    t = data["totals"]
    assert t["sent"] == 2
    assert t["delivered"] == 1
    assert t["bounced"] == 1
    assert t["auto_replies"] == 1
    assert t["human_replies"] == 1
    assert t["interested"] == 1
    assert t["meetings"] == 1
    assert t["clients"] == 1

    countries = {row["country"]: row for row in data["by_country"]}
    assert countries["FR"]["clients"] == 1
    assert countries["FR"]["delivered"] == 1
    assert countries["ES"]["bounced"] == 1

    cats = {row["category"]: row for row in data["by_category"]}
    assert cats["Restaurants"]["interested"] == 1
    assert cats["Dentists"]["bounced"] == 1
