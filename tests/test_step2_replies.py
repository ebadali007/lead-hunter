import asyncio
import imaplib
from unittest.mock import AsyncMock, patch

import pytest

from config import settings
from database import DatabaseManager
import workers.ai_engine as ai_engine_mod
import workers.autopilot as autopilot_mod
import workers.email_worker as email_worker_mod
import workers.orchestrator as orchestrator_mod


@pytest.fixture
def test_env(tmp_path, monkeypatch):
    db_file = tmp_path / "test_step2.db"
    mgr = DatabaseManager(db_path=str(db_file))
    for mod in (ai_engine_mod, email_worker_mod, orchestrator_mod, autopilot_mod):
        monkeypatch.setattr(mod, "db", mgr, raising=False)
    monkeypatch.setattr(settings, "DRY_RUN", True)
    monkeypatch.setattr(settings, "append_self_learning_insight", lambda _s: None)
    email_worker_mod.email_worker.imap_auth_failed = False
    email_worker_mod.email_worker.imap_last_error = ""
    return mgr


def test_auto_reply_headers_and_false_positives(test_env):
    """Ensure auto-replies via headers or GEORGE/London Ultrasound text never become HOT_LEAD/QUESTION."""
    l1 = test_env.insert_lead(
        {"business_name": "GEORGE Restaurant", "category": "Restaurant", "email": "info@georgeonqueen.com", "status": "CONTACTED"}
    )
    l2 = test_env.insert_lead(
        {"business_name": "London Private Ultrasound", "category": "Clinic", "email": "info@londonsono.com", "status": "CONTACTED"}
    )
    l3 = test_env.insert_lead(
        {"business_name": "Header Bot", "category": "Salon", "email": "bot@salon.fr", "status": "CONTACTED"}
    )

    george_msg = (
        "Thank you for inquiring about GEORGE Restaurant.\n"
        "Our dinner hours are Tuesday - Saturday from 5:00 p.m. to 11:00 pm. "
        "To make a reservation, please visit us on OpenTable. "
        "A member of our team will respond to you within 24 hours."
    )
    london_msg = (
        "Thank you for your email.\n"
        "A member of our team will contact you within 48 hours."
    )

    async def _run():
        with patch.object(email_worker_mod.email_worker, "send_email", new=AsyncMock()) as send_mock:
            r1 = await orchestrator_mod.orchestrator.process_incoming_reply(
                lead=test_env.get_lead_by_id(l1),
                channel="EMAIL",
                sender_address="info@georgeonqueen.com",
                message_text=george_msg,
            )
            r2 = await orchestrator_mod.orchestrator.process_incoming_reply(
                lead=test_env.get_lead_by_id(l2),
                channel="EMAIL",
                sender_address="info@londonsono.com",
                message_text=london_msg,
            )
            r3 = await orchestrator_mod.orchestrator.process_incoming_reply(
                lead=test_env.get_lead_by_id(l3),
                channel="EMAIL",
                sender_address="bot@salon.fr",
                message_text="I would be happy to help you book!",
                headers={"Auto-Submitted": "auto-replied", "Precedence": "bulk"},
            )
            assert r1["intent"] == "AUTO_REPLY"
            assert r2["intent"] == "AUTO_REPLY"
            assert r3["intent"] == "AUTO_REPLY"
            send_mock.assert_not_called()

    asyncio.run(_run())

    for lid in (l1, l2, l3):
        lead = test_env.get_lead_by_id(lid)
        assert lead["is_hot_lead"] == 0
        assert lead["status"] == "CONTACTED"


def test_hard_bounce_invalidates_and_suppresses(test_env):
    lid = test_env.insert_lead(
        {"business_name": "Dead Domain", "email": "owner@dead-domain.es", "status": "CONTACTED"}
    )
    bounce_msg = "550 5.1.1 The email account that you tried to reach does not exist. Address not found."

    async def _run():
        res = await orchestrator_mod.orchestrator.process_incoming_reply(
            lead=test_env.get_lead_by_id(lid),
            channel="EMAIL",
            sender_address="owner@dead-domain.es",
            message_text=bounce_msg,
            headers={"From": "MAILER-DAEMON@googlemail.com", "X-Failed-Recipients": "owner@dead-domain.es"},
        )
        assert res["intent"] == "BOUNCE"

    asyncio.run(_run())
    lead = test_env.get_lead_by_id(lid)
    assert lead["status"] == "BOUNCED"
    assert lead["do_not_contact"] == 1
    assert lead["email"] == ""


@pytest.mark.parametrize(
    "lang_msg",
    [
        "Please unsubscribe me from your list",
        "Merci de me désabonner, pas intéressé",
        "Por favor cancelar suscripción, no me interesa",
        "Não tenho interesse, obrigado",
        "Nie jestem zainteresowany, proszę nie pisać",
        "Nemám zájem, odhlásit prosím",
        "Non sono interessato, disiscriviti",
        "Geen interesse, uitschrijven graag",
        "Kein Interesse, bitte abmelden",
        "STOP",
    ],
)
def test_multilingual_opt_out_stops_sequences(test_env, lang_msg):
    lid = test_env.insert_lead(
        {"business_name": "OptOut Biz", "email": "hello@optoutbiz.eu", "status": "CONTACTED"}
    )

    async def _run():
        res = await orchestrator_mod.orchestrator.process_incoming_reply(
            lead=test_env.get_lead_by_id(lid),
            channel="EMAIL",
            sender_address="hello@optoutbiz.eu",
            message_text=lang_msg,
        )
        assert res["intent"] == "NOT_INTERESTED"

    asyncio.run(_run())
    lead = test_env.get_lead_by_id(lid)
    assert lead["status"] == "NOT_INTERESTED"
    assert lead["do_not_contact"] == 1


def test_imap_auth_failure_pauses_sending(test_env, monkeypatch):
    monkeypatch.setattr(settings, "GMAIL_ADDRESS", "sender@gmail.com")
    monkeypatch.setattr(settings, "GMAIL_APP_PASSWORD", "badpassword123456")

    class FailingIMAP:
        def __init__(self, *a, **k):
            pass

        def login(self, u, p):
            raise imaplib.IMAP4.error(b"[AUTHENTICATIONFAILED] Invalid credentials (Failure)")

    monkeypatch.setattr(imaplib, "IMAP4_SSL", FailingIMAP)

    lid = test_env.insert_lead({"business_name": "Target Biz", "email": "owner@targetbiz.fr"})

    async def _run():
        replies = await email_worker_mod.email_worker.check_incoming_replies()
        assert replies == []
        assert email_worker_mod.email_worker.imap_auth_failed is True
        imap_state = test_env.get_imap_status()
        assert imap_state["imap_auth_failed"] is True
        assert "regenerate the Gmail App Password" in imap_state["imap_error_message"]

        send_res = await email_worker_mod.email_worker.send_email(
            lead_id=lid, to_email="owner@targetbiz.fr", subject="hi", body="hello"
        )
        assert send_res["status"] == "PAUSED_IMAP_FAILURE"

        ap_res = await autopilot_mod.autopilot.run_cycle(batch_limit=2, is_cloud=True)
        assert ap_res["status"] == "PAUSED_IMAP_FAILURE"

    asyncio.run(_run())
