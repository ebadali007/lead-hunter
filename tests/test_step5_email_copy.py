import asyncio
import re
from unittest.mock import AsyncMock

import pytest

from config import settings
import workers.ai_engine as ai_engine_mod
from workers.email_templates import (
    SUPPORTED_LANGS,
    build_localized_cold_email,
    build_localized_followup,
    load_email_template,
)


def test_all_yaml_templates_load_and_word_counts_50_to_90(monkeypatch):
    monkeypatch.setattr(settings, "SENDER_NAME", "Zai Ebad")
    monkeypatch.setattr(settings, "AGENCY_NAME", "Zai Studio")

    for lang in SUPPORTED_LANGS:
        tpl = load_email_template(lang)
        assert tpl.get("subject_initial")
        res = build_localized_cold_email(
            lead={
                "business_name": "Bistro Lumière",
                "location": "Lyon, France",
                "language": lang,
                "website": "",
                "rating": 4.3,
                "reviews_count": 48,
            },
            technical_audit={"has_website": False, "technical_score": 15},
        )
        assert res["skip_outreach"] is False
        body = res["body"]
        words = len(body.split())
        assert 50 <= words <= 90, f"{lang} email word count {words} outside 50-90: {body}"
        assert "http://" not in body and "https://" not in body and "www." not in body
        assert "free" not in res["subject"].lower()
        assert "!" not in res["subject"]
        assert res["subject"] == res["subject"].lower()
        assert "Zai Studio" in body
        assert "Apex Web" not in body
        assert "zaiebad56" not in body

        f1 = build_localized_followup({"business_name": "Bistro Lumière", "language": lang}, step=1)
        f2 = build_localized_followup({"business_name": "Bistro Lumière", "language": lang}, step=2)
        assert f1["body"] != res["body"]
        assert f2["body"] != f1["body"]
        assert len(f2["body"].splitlines()) <= 6


def test_skip_lead_when_no_verified_facts():
    res = asyncio.run(
        ai_engine_mod.ai_engine.analyze_and_craft_outreach(
            lead={
                "business_name": "Modern Bakery",
                "location": "Lyon, France",
                "language": "fr",
                "website": "https://modernbakery.fr",
            },
            technical_audit={
                "has_website": True,
                "reachable": True,
                "is_https": True,
                "is_mobile_friendly": True,
                "load_time_ms": 950,
                "technical_score": 92,
            },
        )
    )
    assert res["skip_outreach"] is True
    assert res["verified_facts"] == []
    assert res["email_body"] == ""


def test_ai_review_hook_strips_links_and_uses_verified_facts(monkeypatch):
    monkeypatch.setattr(settings, "SENDER_NAME", "Alex Dev")
    monkeypatch.setattr(settings, "AGENCY_NAME", "Nordic Digital")

    first_json = (
        '{"priority":"HIGH","audit_score":42,"summary":"HTTP only",'
        '"issues_found":["HTTP only"],'
        '"recommended_solutions":["Add HTTPS"],'
        '"email_subject":"Site Web Pour Café Sol!!! FREE",'
        '"email_body":"Bonjour équipe Café Sol, je suis Alex Dev de Nordic Digital. '
        'Votre site cafsol.fr fonctionne encore en HTTP non sécurisé. '
        'Voir notre exemple https://evil-link.example/demo ici. '
        'Je peux préparer une maquette simple sur une page pour Café Sol, sans engagement. '
        'Souhaitez-vous que je vous envoie cet aperçu ? Cordialement, Alex Dev, Nordic Digital.",'
        '"whatsapp_message":"Bonjour Café Sol",'
        '"dm_message":"Bonjour Café Sol"}'
    )
    reviewed_plain = (
        "Bonjour équipe Café Sol,\n\n"
        "Je suis Alex Dev de Nordic Digital. J'ai vu votre fiche Google Maps à Lyon (4.3 étoiles sur 40 avis) "
        "et constaté que votre site fonctionne encore en HTTP sans certificat SSL.\n\n"
        "Je réalise des sites rapides pour les commerces locaux afin de présenter clairement vos horaires et services. "
        "Souhaitez-vous recevoir une maquette simple d'une page pour Café Sol, sans engagement ?\n\n"
        "Cordialement,\nAlex Dev\nNordic Digital"
    )

    calls = AsyncMock(side_effect=[first_json, reviewed_plain])
    monkeypatch.setattr(ai_engine_mod.ai_engine, "generate", calls)

    res = asyncio.run(
        ai_engine_mod.ai_engine.analyze_and_craft_outreach(
            lead={
                "business_name": "Café Sol",
                "location": "Lyon, France",
                "language": "fr",
                "website": "http://cafesol.fr",
                "rating": 4.3,
                "reviews_count": 40,
            },
            technical_audit={
                "has_website": True,
                "reachable": True,
                "is_https": False,
                "is_mobile_friendly": True,
                "load_time_ms": 1100,
                "technical_score": 48,
            },
        )
    )
    assert calls.call_count == 2  # initial draft + grammar/naturalness review hook
    assert "https://" not in res["email_body"]
    assert "free" not in res["email_subject"].lower()
    assert "!" not in res["email_subject"]
    assert res["email_subject"] == res["email_subject"].lower()
    assert 50 <= len(res["email_body"].split()) <= 90


def test_sales_reply_shares_demo_url_only_after_yes(monkeypatch):
    monkeypatch.setattr(ai_engine_mod.ai_engine, "generate", AsyncMock(return_value=""))
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")
    demo = "https://ebadali007.github.io/lead-hunter/demos/bistro-lyon-1.html"
    reply = asyncio.run(
        ai_engine_mod.ai_engine.generate_sales_reply(
            lead={
                "business_name": "Bistro Lyon",
                "category": "Restaurant",
                "location": "Lyon, France",
                "language": "fr",
                "demo_url": demo,
            },
            incoming_message="Yes please send me the preview!",
            channel="EMAIL",
            history=[],
        )
    )
    assert reply["intent"] == "HOT_LEAD"
    assert reply["should_send_reply"] is True
    assert demo in reply["reply_message"]
