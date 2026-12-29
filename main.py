import asyncio
import csv
import io
import imaplib
import smtplib
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, Optional

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import settings
from database import db
from workers.ai_engine import ai_engine
from workers.email_templates import build_manual_scripts
from workers.email_worker import email_worker
from workers.global_presets import GLOBAL_CATEGORIES, GLOBAL_LOCATIONS, HOT_GLOBAL_PRESETS
from workers.orchestrator import orchestrator
from workers.website_auditor import website_auditor
from workers.whatsapp_worker import whatsapp_worker
from workers.autopilot import autopilot
from workers.demo_generator import demo_generator

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.log_activity(
        "INFO",
        "SYSTEM",
        f"Lead Hunter AI Automation System started on http://localhost:{settings.PORT} (DRY_RUN={settings.DRY_RUN})",
    )
    await orchestrator.start_background_daemon()
    if settings.AUTOPILOT_ENABLED:
        await autopilot.start_background_daemon(interval_minutes=90)
    try:
        yield
    finally:
        await autopilot.stop_background_daemon()


app = FastAPI(
    title="Lead Hunter AI Automation System",
    description="100% Free ($0/mo) Autonomous Lead Scraper, AI Website Auditor, Outreach & 24/7 AI Sales Agent",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

SCREENSHOTS_DIR = BASE_DIR / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/screenshots", StaticFiles(directory=str(SCREENSHOTS_DIR)), name="screenshots")

THEME_ASSETS_DIR = BASE_DIR / "docs" / "assets"
THEME_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/assets", StaticFiles(directory=str(THEME_ASSETS_DIR)), name="assets")


# -----------------------------------------------------------------------------
# REQUEST MODELS
# -----------------------------------------------------------------------------
class StartCampaignRequest(BaseModel):
    location: str = "Toronto, Canada"
    category: str = "Restaurants"
    daily_limit: int = 8
    fast_demo_delay: bool = True
    auto_send: bool = True


class SimulateReplyRequest(BaseModel):
    lead_id: int
    channel: str = "EMAIL"
    message_text: str


class ManualOutreachRequest(BaseModel):
    lead_id: int
    channel: str = "EMAIL"
    subject: Optional[str] = None
    message_body: Optional[str] = None


class KnowledgeUpdateRequest(BaseModel):
    content: str


class SettingsUpdateRequest(BaseModel):
    updates: Dict[str, Any]


class CustomLeadRequest(BaseModel):
    business_name: str
    category: str = "Restaurants"
    location: str = "Toronto, Canada"
    phone: str = ""
    email: str = ""
    website: str = ""
    rating: float = 4.8
    reviews_count: int = 64


class LeadContactUpdateRequest(BaseModel):
    email: str = ""
    phone: str = ""
    website: str = ""


class SuppressionImportRequest(BaseModel):
    entries: str
    reason: str = "MANUAL_IMPORT"


class ManualQueueActionRequest(BaseModel):
    action: str  # contacted | replied
    note: str = ""


class CallResultRequest(BaseModel):
    result: str  # no_answer | call_back | interested | not_interested
    notes: str = ""


class CustomerBookingRequest(BaseModel):
    lead_id: Optional[int] = 0
    business_name: str
    customer_name: str = ""
    customer_email: str = ""
    customer_phone: str = ""
    selected_package: str = "Starter Growth Website + Local SEO ($399 - $699)"
    budget_range: str = "$399 - $699"
    preferred_call_time: str = "Tomorrow 2:00 PM"
    project_notes: str = ""


class CustomerInstantAuditRequest(BaseModel):
    business_name: str
    category: str = "Local Business"
    location: str = "Toronto, Canada"
    website: str = ""
    email: str = ""
    phone: str = ""


# -----------------------------------------------------------------------------
# ROUTES
# -----------------------------------------------------------------------------
@app.get("/")
async def serve_dashboard():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/customer")
async def serve_customer_portal():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/dashboard")
async def get_dashboard_overview(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    min_score: Optional[int] = None,
    sort_by: Optional[str] = None,
):
    """Single aggregated endpoint for fast real-time Dashboard polling with dynamic search."""
    return {
        "stats": db.get_dashboard_stats(),
        "state": orchestrator.get_state(),
        "leads": db.get_leads(
            status_filter=status,
            priority_filter=priority,
            search=search,
            limit=250,
            min_score=min_score,
            sort_by=sort_by,
        ),
        "logs": db.get_recent_logs(limit=70),
        "customer_requests": db.get_customer_requests(limit=30),
    }


@app.post("/api/campaign/start")
async def api_start_campaign(req: StartCampaignRequest):
    return orchestrator.start_campaign(
        location=req.location,
        category=req.category,
        daily_limit=req.daily_limit,
        fast_demo_delay=req.fast_demo_delay,
        auto_send=req.auto_send,
    )


@app.post("/api/campaign/stop")
async def api_stop_campaign():
    return orchestrator.stop_campaign()


@app.get("/api/presets/locations-categories")
async def api_get_global_presets():
    """Worldwide locations & high-converting business categories for client hunting."""
    return {
        "locations": GLOBAL_LOCATIONS,
        "categories": GLOBAL_CATEGORIES,
        "hot_presets": HOT_GLOBAL_PRESETS,
    }


@app.get("/api/leads/{lead_id}")
async def api_get_lead(lead_id: int):
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead["conversation"] = db.get_lead_conversation(lead_id)
    return lead


@app.post("/api/leads/{lead_id}/reaudit")
async def api_reaudit_lead(lead_id: int):
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    updated = await website_auditor.audit_lead_and_prepare_outreach(lead)
    return {"ok": True, "lead": updated}


@app.post("/api/leads/{lead_id}/send-owner-report")
async def api_send_lead_owner_report(lead_id: int):
    """Manually dispatch the full Lead Audit Dossier + Screenshot attachments to owner's personal email."""
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # If lead has not been audited yet, run the audit & dual screenshot capture first
    report = lead.get("audit_report") or {}
    if not report.get("screenshot_url") and not lead.get("screenshot_desktop") and not lead.get("maps_screenshot"):
        lead = await website_auditor.audit_lead_and_prepare_outreach(lead)

    res = await email_worker.send_lead_audit_report_to_owner(lead)
    return res


@app.get("/api/leads/{lead_id}/email-preview", response_class=HTMLResponse)
async def api_preview_html_email(lead_id: int):
    """Render the exact Professional HTML Audit Email Template (with live Website Screenshot) in browser."""
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    report = lead.get("audit_report") or {}
    if not report.get("screenshot_url"):
        lead = await website_auditor.audit_lead_and_prepare_outreach(lead)

    body_text = lead.get("draft_email_body") or f"Hi {lead.get('business_name')} Team,"
    html_email = email_worker.build_professional_audit_email_html(
        lead=lead,
        body_text=body_text,
        use_cid_image=False,
    )
    return HTMLResponse(content=html_email)


@app.post("/api/leads/custom")
async def api_add_custom_lead(req: CustomLeadRequest):
    """Add a custom lead manually and immediately run AI Website Audit & Outreach generation."""
    lead_id = db.insert_lead(
        {
            "business_name": req.business_name,
            "category": req.category,
            "location": req.location,
            "phone": req.phone,
            "email": req.email,
            "website": req.website,
            "rating": req.rating,
            "reviews_count": req.reviews_count,
            "reviews_snippet": f"Local {req.category} business in {req.location}",
        }
    )
    lead = db.get_lead_by_id(lead_id)
    if lead:
        lead = await website_auditor.audit_lead_and_prepare_outreach(lead)
    return {"ok": True, "lead": lead}


@app.put("/api/leads/{lead_id}")
async def api_update_lead_contact(lead_id: int, req: LeadContactUpdateRequest):
    db.update_lead_contact(lead_id, email=req.email, phone=req.phone, website=req.website)
    db.log_activity("INFO", "SYSTEM", f"Updated contact details for Lead #{lead_id}.")
    return {"ok": True, "lead": db.get_lead_by_id(lead_id)}


@app.delete("/api/leads/{lead_id}")
async def api_delete_lead(lead_id: int):
    db.delete_lead(lead_id)
    db.log_activity("INFO", "SYSTEM", f"Deleted Lead #{lead_id}.")
    return {"ok": True}


@app.get("/preview/{lead_id}", response_class=HTMLResponse)
async def serve_dynamic_ai_mockup_preview(lead_id: int):
    """
    2026 Agency-Grade Niche Website Live Prototype Generator:
    Renders a bespoke, responsive, interactive website preview tailored to the lead's niche & real Google data!
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    html = demo_generator.render_demo_html(lead, asset_prefix="/assets/scrollytelling")
    return HTMLResponse(content=html)


@app.post("/api/outreach/send")
async def api_manual_outreach(req: ManualOutreachRequest):
    lead = db.get_lead_by_id(req.lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    if req.channel.upper() == "EMAIL":
        to_email = lead.get("email") or "demo-client@business.local"
        subj = req.subject or lead.get("draft_email_subject") or f"Quick idea for {lead['business_name']}"
        body = req.message_body or lead.get("draft_email_body") or ""
        return await email_worker.send_email(
            lead_id=lead["id"], to_email=to_email, subject=subj, body=body, is_reply=False
        )
    else:
        phone = lead.get("phone") or "+14165550199"
        msg = req.message_body or lead.get("draft_whatsapp_msg") or ""
        return await whatsapp_worker.send_whatsapp_message(
            lead_id=lead["id"], phone=phone, message=msg, is_reply=False
        )


@app.get("/api/conversations")
async def api_get_conversations():
    return {"conversations": db.get_all_conversations_grouped()}


@app.post("/api/sales-agent/poll")
async def api_poll_replies_now():
    count = await orchestrator.poll_all_replies_once()
    db.log_activity(
        "INFO",
        "SALES_AGENT",
        f"Manual Gmail IMAP & WhatsApp reply check completed ({count} new replies processed).",
    )
    return {"ok": True, "processed": count}


@app.post("/api/sales-agent/simulate-reply")
async def api_simulate_client_reply(req: SimulateReplyRequest):
    """
    Allows testing the 24/7 Autonomous AI Sales Agent, Self-Learning, Calendar Link injection,
    and Desktop/Dashboard HOT LEAD ALERT with any custom client reply!
    """
    lead = db.get_lead_by_id(req.lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    sender_addr = lead.get("email") if req.channel.upper() == "EMAIL" else lead.get("phone")
    result = await orchestrator.process_incoming_reply(
        lead=lead,
        channel=req.channel.upper(),
        sender_address=sender_addr or "client@business.com",
        message_text=req.message_text,
    )
    return {"ok": True, "result": result}


@app.post("/api/whatsapp/connect")
async def api_connect_whatsapp():
    status = await whatsapp_worker.initialize_session(headless=False)
    return {"ok": True, "whatsapp": status}


@app.get("/api/whatsapp/status")
async def api_whatsapp_status():
    status = await whatsapp_worker.refresh_status()
    return {"ok": True, "whatsapp": status}


@app.get("/api/eod-reports")
async def api_get_eod_reports():
    return {
        "reports": db.get_daily_reports(limit=30),
        "outreach_logs": db.get_outreach_logs(limit=60),
    }


@app.post("/api/eod-reports/generate")
async def api_generate_eod_report():
    report = await orchestrator.generate_and_send_eod_report()
    return {"ok": True, "report": report}


@app.get("/api/settings")
async def api_get_settings():
    return {
        "env": {
            "GEMINI_API_KEY": settings.GEMINI_API_KEY,
            "GEMINI_COMPLEX_MODEL": settings.GEMINI_COMPLEX_MODEL,
            "GEMINI_FAST_MODEL": settings.GEMINI_FAST_MODEL,
            "GROQ_API_KEY": settings.GROQ_API_KEY,
            "GROQ_MODEL": settings.GROQ_MODEL,
            "GMAIL_ADDRESS": settings.GMAIL_ADDRESS,
            "GMAIL_APP_PASSWORD": settings.GMAIL_APP_PASSWORD,
            "SMTP_HOST": settings.SMTP_HOST,
            "SMTP_PORT": settings.SMTP_PORT,
            "SMTP_USER": settings.SMTP_USER,
            "SMTP_PASSWORD": settings.SMTP_PASSWORD,
            "SENDER_EMAIL": settings.SENDER_EMAIL,
            "IMAP_HOST": settings.IMAP_HOST,
            "IMAP_PORT": settings.IMAP_PORT,
            "DKIM_SELECTOR": settings.DKIM_SELECTOR,
            "WARMUP_START_DATE": db.get_warmup_start_date(),
            "DRY_RUN": str(settings.DRY_RUN).lower(),
            "SENDER_NAME": settings.SENDER_NAME,
            "AGENCY_NAME": settings.AGENCY_NAME,
            "AGENCY_OWNER_EMAIL": settings.AGENCY_OWNER_EMAIL,
            "MY_PERSONAL_EMAIL": settings.MY_PERSONAL_EMAIL,
            "SEND_LEAD_REPORTS_TO_OWNER": settings.SEND_LEAD_REPORTS_TO_OWNER,
            "AGENCY_OWNER_WHATSAPP": settings.AGENCY_OWNER_WHATSAPP,
            "CALENDAR_BOOKING_LINK": settings.CALENDAR_BOOKING_LINK,
            "AGENCY_PORTFOLIO_URL": settings.AGENCY_PORTFOLIO_URL,
            "DAILY_EMAIL_LIMIT": settings.DAILY_EMAIL_LIMIT,
            "DAILY_WHATSAPP_LIMIT": settings.DAILY_WHATSAPP_LIMIT,
            "MIN_OUTREACH_DELAY_SECONDS": settings.MIN_OUTREACH_DELAY_SECONDS,
            "MAX_OUTREACH_DELAY_SECONDS": settings.MAX_OUTREACH_DELAY_SECONDS,
            "REPLY_CHECK_INTERVAL_MINUTES": settings.REPLY_CHECK_INTERVAL_MINUTES,
            "EOD_REPORT_TIME": settings.EOD_REPORT_TIME,
            "HEADLESS_SCRAPER": settings.HEADLESS_SCRAPER,
        },
        "knowledge_base": settings.get_knowledge_base(),
    }


@app.post("/api/settings")
async def api_save_settings(req: SettingsUpdateRequest):
    settings.update_env(req.updates)
    db.log_activity("SUCCESS", "SYSTEM", "Updated .env configuration settings from Dashboard.")
    return {"ok": True}


@app.post("/api/knowledge")
async def api_save_knowledge(req: KnowledgeUpdateRequest):
    settings.save_knowledge_base(req.content)
    db.log_activity("SUCCESS", "SYSTEM", "Updated agency_knowledge.txt for 24/7 AI Sales Agent.")
    return {"ok": True}


# -----------------------------------------------------------------------------
# 24/7 AUTONOMOUS CLOUD & LOCAL AUTOPILOT CONTROLS
# -----------------------------------------------------------------------------
@app.get("/api/autopilot/state")
async def api_get_autopilot_state():
    state = db.get_autopilot_state()
    next_tgt = autopilot.get_next_target()
    stats = db.get_dashboard_stats()
    return {
        "ok": True,
        "state": state,
        "next_target": next_tgt,
        "stats": {
            "emails_today": stats.get("emails_today", 0),
            "daily_limit": settings.DAILY_EMAIL_LIMIT,
            "hot_leads": stats.get("hot_leads", 0),
            "total_leads": stats.get("total_leads", 0),
        },
    }


@app.post("/api/autopilot/toggle")
async def api_toggle_autopilot():
    state = db.get_autopilot_state()
    new_val = not bool(state.get("is_enabled", 1))
    db.update_autopilot_state(is_enabled=1 if new_val else 0)
    db.log_activity(
        "INFO",
        "AUTOPILOT",
        f"AutoPilot 24/7 autonomous mode turned {'ON' if new_val else 'OFF'} by user.",
    )
    return {"ok": True, "is_enabled": new_val}


@app.post("/api/autopilot/run-now")
async def api_run_autopilot_now():
    if autopilot.cycle_in_progress:
        return {"ok": False, "message": "AutoPilot cycle is already in progress!"}
    
    asyncio.create_task(autopilot.run_cycle(batch_limit=10, is_cloud=False))
    return {
        "ok": True,
        "message": "AutoPilot cycle launched in background! Check Live Activity Feed for real-time progress.",
    }



@app.post("/api/customer/instant-audit")
async def api_customer_instant_audit(req: CustomerInstantAuditRequest):
    """Customer Panel self-service AI Website & Digital Growth Audit."""
    lead_id = db.insert_lead(
        {
            "business_name": req.business_name,
            "category": req.category,
            "location": req.location,
            "website": req.website,
            "email": req.email,
            "phone": req.phone,
            "rating": 4.8,
            "reviews_count": 45,
        }
    )
    lead = db.get_lead_by_id(lead_id)
    if lead:
        lead = await website_auditor.audit_lead_and_prepare_outreach(lead)
    return {"ok": True, "lead": lead}


@app.post("/api/customer/order")
async def api_customer_submit_order(req: CustomerBookingRequest):
    """Customer Panel package selection & discovery call booking submission."""
    lead_id = req.lead_id or 0
    if lead_id <= 0:
        lead_id = db.insert_lead(
            {
                "business_name": req.business_name,
                "category": "Customer Portal Booking",
                "location": "Customer Portal",
                "email": req.customer_email,
                "phone": req.customer_phone,
                "status": "HOT_LEAD",
                "priority": "HIGH_PRIORITY",
            }
        )
    saved = db.create_customer_request(
        {
            "lead_id": lead_id,
            "business_name": req.business_name,
            "customer_name": req.customer_name,
            "customer_email": req.customer_email,
            "customer_phone": req.customer_phone,
            "selected_package": req.selected_package,
            "budget_range": req.budget_range,
            "preferred_call_time": req.preferred_call_time,
            "project_notes": req.project_notes,
        }
    )
    lead = db.get_lead_by_id(lead_id) or {"id": lead_id, "business_name": req.business_name}
    msg = (
        f"[CUSTOMER PORTAL BOOKING] Package: {req.selected_package} | "
        f"Preferred Call Time: {req.preferred_call_time} | Notes: {req.project_notes}"
    )
    await orchestrator.process_incoming_reply(
        lead=lead,
        channel="EMAIL" if req.customer_email else "WHATSAPP",
        sender_address=req.customer_email or req.customer_phone or "Customer Portal",
        message_text=msg,
    )
    return {"ok": True, "booking": saved, "lead_id": lead_id}


@app.get("/api/suppression")
async def api_list_suppression():
    return {"entries": db.get_suppression_list(limit=500)}


@app.get("/api/suppression/export")
async def api_export_suppression_csv():
    csv_data = db.export_suppression_csv()
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=suppression_list.csv"},
    )


@app.post("/api/suppression/import")
async def api_import_suppression(req: SuppressionImportRequest):
    count = db.import_suppression_entries(req.entries, reason=req.reason)
    db.log_activity("INFO", "COMPLIANCE", f"Imported {count} opt-out entry/entries into suppression_list.")
    return {"ok": True, "imported": count}


@app.get("/api/leads/export/csv")
async def api_export_leads_csv():
    """Export all scraped leads, AI audit scores, and outreach statuses as a CSV file."""
    leads = db.get_leads(limit=2000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "ID",
            "Business Name",
            "Category",
            "Location",
            "Phone",
            "Email",
            "Website",
            "Rating",
            "Reviews Count",
            "Priority",
            "Audit Score",
            "Stage",
            "Hot Lead",
            "Email Sent",
            "WhatsApp Sent",
            "Created At",
        ]
    )
    for l in leads:
        writer.writerow(
            [
                l.get("id"),
                l.get("business_name"),
                l.get("category"),
                l.get("location"),
                l.get("phone"),
                l.get("email"),
                l.get("website") or "NO WEBSITE",
                l.get("rating"),
                l.get("reviews_count"),
                l.get("priority"),
                l.get("audit_score"),
                l.get("status"),
                "YES" if l.get("is_hot_lead") else "NO",
                "YES" if l.get("email_sent") else "NO",
                "YES" if l.get("whatsapp_sent") else "NO",
                l.get("created_at"),
            ]
        )
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=lead_hunter_leads.csv"},
    )


@app.post("/api/outreach/followup")
async def api_run_followup_sequence():
    """Send polite Day-4 / Day-10 follow-up messages strictly obeying sequence caps and guards."""
    due_leads = db.get_leads_needing_followup(max_followups=2, limit=15)
    sent_count = 0
    for lead in due_leads:
        step = int(lead.get("followup_count") or 0) + 1
        f_pitch = await ai_engine.generate_followup_pitch(lead, step=step)
        if lead.get("email"):
            res = await email_worker.send_email(
                lead_id=lead["id"],
                to_email=lead["email"],
                subject=f_pitch["subject"],
                body=f_pitch["body"],
                is_reply=False,
                is_followup=True,
            )
            if res.get("ok"):
                sent_count += 1
    db.log_activity("SUCCESS", "EMAIL", f"Auto Follow-up Sequence processed {sent_count} due leads.")
    return {"ok": True, "sent_count": sent_count}


@app.get("/api/preflight")
async def api_run_preflight():
    """Verify SPF/DKIM/DMARC DNS records, SMTP/IMAP login, DRY_RUN flag, and warm-up cap."""
    result = await email_worker.run_preflight_checks()
    return result


@app.post("/api/preflight/resume")
async def api_resume_outreach_pause():
    """Clear an active 48h deliverability pause once SMTP/DNS issues are resolved."""
    db.clear_outreach_pause()
    db.log_activity("INFO", "DELIVERABILITY", "Deliverability pause manually cleared via Dashboard.")
    return {"ok": True}


@app.get("/api/manual-queue")
async def api_get_manual_queue(limit: int = 100):
    """Semi-manual WhatsApp & phone outreach queue (MANUAL_ONLY or no-email leads)."""
    rows = db.get_manual_outreach_queue(limit=limit)
    items = []
    for lead in rows:
        scripts = build_manual_scripts(lead)
        lead["whatsapp_message"] = scripts["whatsapp_message"]
        lead["wa_me_url"] = scripts["wa_me_url"]
        lead["call_opener"] = scripts["call_opener"]
        lead["detected_language"] = scripts["language"]
        items.append(lead)
    return {"ok": True, "items": items}


@app.post("/api/manual-queue/{lead_id}/mark")
async def api_mark_manual_queue(lead_id: int, req: ManualQueueActionRequest):
    act = (req.action or "").strip().lower()
    if act not in ("contacted", "replied"):
        raise HTTPException(status_code=400, detail="action must be 'contacted' or 'replied'")
    ok = db.mark_manual_outreach(lead_id=lead_id, action=act, note=req.note)
    if not ok:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.log_activity("INFO", "MANUAL_QUEUE", f"Lead #{lead_id} marked '{act}' in manual outreach queue.")
    return {"ok": True}


@app.get("/api/call-list")
async def api_get_call_list(limit: int = 20):
    """Daily top-20 high-score call list with 3-line local-language opener."""
    rows = db.get_daily_call_list(limit=min(max(1, limit), 50))
    items = []
    for lead in rows:
        scripts = build_manual_scripts(lead)
        lead["call_opener"] = scripts["call_opener"]
        lead["whatsapp_message"] = scripts["whatsapp_message"]
        lead["wa_me_url"] = scripts["wa_me_url"]
        lead["detected_language"] = scripts["language"]
        items.append(lead)
    return {"ok": True, "items": items}


@app.post("/api/call-list/{lead_id}/result")
async def api_record_call_result(lead_id: int, req: CallResultRequest):
    ok = db.record_call_result(lead_id=lead_id, result=req.result, notes=req.notes)
    if not ok:
        raise HTTPException(status_code=400, detail="Invalid call result or lead not found")
    db.log_activity("INFO", "CALL_LIST", f"Lead #{lead_id} call result saved: {req.result or 'cleared'}")
    return {"ok": True}


@app.get("/metrics")
@app.get("/api/metrics")
async def api_get_funnel_metrics():
    """Funnel metrics (sent, delivered, bounced, auto-replies, human replies, interested, meetings, clients) per country & category."""
    return db.get_funnel_metrics()


@app.post("/api/diagnostics")
async def api_run_diagnostics():
    """Verify live AI Brain (Gemini/Groq) and Gmail SMTP/IMAP connectivity."""
    ai_reply = await ai_engine.generate("Reply with ONLY: AI_ONLINE", use_complex_model=False)
    ai_ok = bool(ai_reply and "AI_ONLINE" in ai_reply.upper())

    smtp_ok = False
    imap_ok = False
    gmail_error = ""

    if settings.is_gmail_configured():
        smtp_user = (settings.SMTP_USER or settings.GMAIL_ADDRESS).strip()
        smtp_pwd = (settings.SMTP_PASSWORD or settings.GMAIL_APP_PASSWORD).replace(" ", "")
        imap_user = (settings.IMAP_USER or smtp_user).strip()
        imap_pwd = (settings.IMAP_PASSWORD or smtp_pwd).replace(" ", "")
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12) as server:
                server.ehlo()
                server.starttls()
                server.login(smtp_user, smtp_pwd)
                smtp_ok = True
        except Exception as exc:
            gmail_error = f"SMTP: {exc}"

        try:
            mail = imaplib.IMAP4_SSL(settings.IMAP_HOST, settings.IMAP_PORT)
            mail.login(imap_user, imap_pwd)
            mail.logout()
            imap_ok = True
        except Exception as exc:
            gmail_error += f" | IMAP: {exc}"

    db.log_activity(
        "SUCCESS" if (ai_ok and smtp_ok and imap_ok) else "WARN",
        "SYSTEM",
        f"Diagnostics -> AI Brain: {'OK' if ai_ok else 'FAIL'} | Gmail SMTP: {'OK' if smtp_ok else 'FAIL'} | Gmail IMAP: {'OK' if imap_ok else 'FAIL'}",
    )
    return {
        "ok": True,
        "ai_ok": ai_ok,
        "smtp_ok": smtp_ok,
        "imap_ok": imap_ok,
        "gmail_error": gmail_error,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=settings.PORT, reload=False)

