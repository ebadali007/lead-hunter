import asyncio

import pytest

from config import settings
from database import DatabaseManager
import workers.compliance as compliance_mod
import workers.email_worker as email_worker_mod
from workers.global_presets import build_europe_rotation_targets


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    mgr = DatabaseManager(db_path=str(tmp_path / "test_step3.db"))
    monkeypatch.setattr("database.db", mgr)
    monkeypatch.setattr(email_worker_mod, "db", mgr)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    email_worker_mod.email_worker.imap_auth_failed = False
    return mgr


def test_europe_rotation_targets_only_allowed_countries():
    targets = build_europe_rotation_targets(
        target_countries="FR,ES,PT,PL,CZ,IT,BE,IE,UK",
        target_categories="restaurants,dentists,hair salons",
    )
    countries = {t["country"] for t in targets}
    assert countries == {"FR", "ES", "PT", "PL", "CZ", "IT", "BE", "IE", "UK"}
    assert "US" not in countries
    assert "CA" not in countries
    assert "DE" not in countries

    queries = {t["query"] for t in targets}
    assert any("dentiste Lyon" in q for q in queries)
    assert any("restaurante Sevilla" in q for q in queries)
    assert any("fryzjer Kraków" in q for q in queries)


def test_country_and_language_detection():
    assert compliance_mod.detect_country_and_language(location="Lyon, France") == ("FR", "fr")
    assert compliance_mod.detect_country_and_language(location="Antwerp, Belgium") == ("BE", "nl")
    assert compliance_mod.detect_country_and_language(location="Liège, Belgium") == ("BE", "fr")
    assert compliance_mod.detect_country_and_language(website="https://bistro.cz") == ("CZ", "cs")
    assert compliance_mod.detect_country_and_language(phone="+351 22 123 4567") == ("PT", "pt")
    assert compliance_mod.detect_country_and_language(address="München, Deutschland") == ("DE", "de")


def test_compliance_gate_per_country(test_db):
    # 1. DE / AT / NL blocked -> MANUAL_ONLY
    for cc, loc, em in [
        ("DE", "Hamburg, Germany", "info@firma.de"),
        ("AT", "Graz, Austria", "office@firma.at"),
        ("NL", "Rotterdam, Netherlands", "info@bedrijf.nl"),
    ]:
        ok, reason = compliance_mod.can_cold_email(
            {"business_name": "Test GmbH", "location": loc, "country": cc, "email": em}
        )
        assert not ok
        assert reason.startswith("MANUAL_ONLY")

    # 2. UK: sole trader blocked, Ltd allowed
    ok_uk_sole, r_uk_sole = compliance_mod.can_cold_email(
        {"business_name": "Dave Smith Plumbing", "location": "Bristol, UK", "country": "UK", "email": "dave@smithplumbing.co.uk"}
    )
    assert not ok_uk_sole
    assert "BLOCKED_UK_SOLE_TRADER" in r_uk_sole

    ok_uk_ltd, _ = compliance_mod.can_cold_email(
        {"business_name": "Bristol Plumbing Ltd", "location": "Bristol, UK", "country": "UK", "email": "info@bristolplumbing.co.uk"}
    )
    assert ok_uk_ltd is True

    # 3. FR / IT B2B domain allowed; personal sole-trader freemail blocked
    ok_fr_b2b, _ = compliance_mod.can_cold_email(
        {"business_name": "Bistro Lumière", "location": "Lyon, France", "country": "FR", "email": "bonjour@bistrolumiere.fr"}
    )
    assert ok_fr_b2b is True

    ok_fr_pers, r_pers = compliance_mod.can_cold_email(
        {"business_name": "Dr. Jean Dupont", "location": "Lyon, France", "country": "FR", "email": "jean.dupont@gmail.com"}
    )
    assert not ok_fr_pers
    assert "BLOCKED_PERSONAL_FREEMAIL" in r_pers

    # 4. End-to-end enforcement in email_worker.send_email stores MANUAL_ONLY status
    lid = test_db.insert_lead(
        {"business_name": "Bäcker Hamburg", "location": "Hamburg, Germany", "email": "info@backer-hh.de"}
    )
    res = asyncio.run(
        email_worker_mod.email_worker.send_email(
            lead_id=lid, to_email="info@backer-hh.de", subject="hi", body="hello"
        )
    )
    assert res["status"] == "BLOCKED_COMPLIANCE"
    saved = test_db.get_lead_by_id(lid)
    assert saved["status"] == "MANUAL_ONLY"
    assert saved["compliance_status"] == "MANUAL_ONLY"
    assert "MANUAL_ONLY" in saved["compliance_reason"]
