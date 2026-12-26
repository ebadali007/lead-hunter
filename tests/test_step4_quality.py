from unittest.mock import patch

import dns.resolver
import pytest

from database import DatabaseManager
from workers.lead_scoring import (
    compute_lead_score,
    score_email_candidate,
    validate_recipient_email,
)
from workers.maps_scraper import clean_emails


def test_lead_scoring_formula_prioritizes_needy_smbs():
    # 1. SMB with no website + rating 4.2 + 45 reviews + phone + valid email => 40 + 15 + 10 + 10 = 75
    s1, _ = compute_lead_score(
        {
            "business_name": "Boulangerie Martin",
            "website": "",
            "rating": 4.2,
            "reviews_count": 45,
            "phone": "+33 4 72 10 20 30",
            "email": "bonjour@boulangeriemartin.fr",
        },
        check_mx=False,
    )
    assert s1 == 75

    # 2. Only a Facebook link + http/slow/no-mobile not applicable since social link gives +40
    s2, _ = compute_lead_score(
        {
            "business_name": "Peluquería Sol",
            "website": "https://www.facebook.com/peluqueriasol",
            "rating": 4.5,
            "reviews_count": 120,
            "phone": "+34 954 00 11 22",
            "email": "hola@peluqueriasol.es",
        },
        check_mx=False,
    )
    assert s2 == 75

    # 3. HTTP-only + not mobile-friendly + rating 3.8 + 80 reviews + phone + email => 25 + 15 + 10 + 10 = 60
    s3, _ = compute_lead_score(
        {
            "business_name": "Clinica Dental Porto",
            "website": "http://clinicaporto.pt",
            "rating": 3.8,
            "reviews_count": 80,
            "phone": "+351 22 000 111",
            "email": "contacto@clinicaporto.pt",
        },
        tech_scan={"technical_score": 45, "is_mobile_friendly": False, "load_time_ms": 4800, "reachable": True},
        check_mx=False,
    )
    assert s3 == 60

    # 4. Chain/hospital/gov gets -100 penalty
    s_chain, _ = compute_lead_score(
        {"business_name": "McDonald's Lyon", "website": "", "phone": "+33 4 00 00 00 00"},
        check_mx=False,
    )
    assert s_chain < 0

    # 5. Already modern site gets -50
    s_mod, _ = compute_lead_score(
        {"business_name": "Modern Studio", "website": "https://modernstudio.fr", "rating": 4.9, "reviews_count": 500},
        tech_scan={"technical_score": 90, "is_mobile_friendly": True, "load_time_ms": 700, "reachable": True},
        check_mx=False,
    )
    assert s_mod < 0


def test_email_quality_filters_and_mx_check():
    rejected = [
        "example@example.com",
        "test@myshop.fr",
        "abc@sentry.io",
        "widget@wixpress.com",
        "noreply@bistro.fr",
        "no-reply@salon.es",
        "donotreply@clinic.it",
        "webmaster@hotel.pl",
        "privacy@company.cz",
        "legal@studio.be",
        "accessibility@site.co.uk",
        "donations@charity.ie",
        "careers@agency.fr",
        "jobs@firm.es",
        "press@brand.it",
        "abuse@host.pl",
        "owner@mailinator.com",
        "hello@yopmail.com",
    ]
    for bad in rejected:
        ok, _ = validate_recipient_email(bad, check_mx=False)
        assert not ok, f"Expected rejection for {bad}"

    # Ranking: owner/named > info/contact > generic support/sales gatekeeper
    candidates = clean_emails(
        {
            "support@bistrolyon.fr",
            "info@bistrolyon.fr",
            "pierre@bistrolyon.fr",
            "noreply@bistrolyon.fr",
            "test@wixpress.com",
        },
        business_domain="bistrolyon.fr",
        check_mx=False,
    )
    assert "noreply@bistrolyon.fr" not in candidates
    assert "test@wixpress.com" not in candidates
    assert candidates[0] == "pierre@bistrolyon.fr"
    assert score_email_candidate("info@bistrolyon.fr", "bistrolyon.fr") > score_email_candidate("support@bistrolyon.fr", "bistrolyon.fr")

    # MX validation via dnspython (mocked DNS answer vs NXDOMAIN)
    with patch.object(dns.resolver, "resolve", return_value=[object()]):
        ok_mx, _ = validate_recipient_email("bonjour@validmx-demo.fr", check_mx=True)
        assert ok_mx is True

    with patch.object(dns.resolver, "resolve", side_effect=dns.resolver.NXDOMAIN()):
        bad_mx, reason = validate_recipient_email("bonjour@nonexistent-domain-xyz.fr", check_mx=True)
        assert bad_mx is False
        assert "NO_MX" in reason


def test_duplicate_dedupe_by_email_and_domain(tmp_path):
    mgr = DatabaseManager(db_path=str(tmp_path / "test_step4.db"))
    mgr.insert_lead(
        {
            "business_name": "Atelier Uno",
            "location": "Milan, Italy",
            "email": "ciao@atelieruno.it",
            "website": "https://atelieruno.it",
        }
    )
    # Same email under a different business name -> duplicate
    assert mgr.is_duplicate_lead(business_name="Atelier Uno Branch", email="ciao@atelieruno.it") is True
    # Different email sharing the SAME business domain -> duplicate (1 email per domain rule)
    assert mgr.is_duplicate_lead(business_name="Atelier Due", email="info@atelieruno.it") is True
    # Different business sharing same website domain -> duplicate
    assert mgr.is_duplicate_lead(business_name="Atelier Tre", website="http://www.atelieruno.it/contact") is True
    # Different business on separate domain -> allowed
    assert mgr.is_duplicate_lead(business_name="Trattoria Verde", email="ciao@trattoriaverde.it") is False
