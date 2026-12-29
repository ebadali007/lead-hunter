from datetime import datetime, timezone
import json
import shutil
import sys
from pathlib import Path

# Ensure root directory is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from config import settings
from database import db
from workers.autopilot import autopilot
from workers.deliverability import HARD_MAX_EMAILS_PER_MAILBOX, get_warmup_daily_cap
from workers.demo_generator import demo_generator
from workers.email_templates import build_manual_scripts
from workers.global_presets import GLOBAL_CATEGORIES, GLOBAL_LOCATIONS, HOT_GLOBAL_PRESETS


def export_pages_data():
    docs_dir = BASE_DIR / "docs"
    data_dir = docs_dir / "data"
    docs_screenshots_dir = docs_dir / "screenshots"
    demos_dir = docs_dir / "demos"

    docs_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    docs_screenshots_dir.mkdir(parents=True, exist_ok=True)
    demos_dir.mkdir(parents=True, exist_ok=True)

    leads = db.get_leads(limit=1000)

    # Keep docs/demos/ clean: only keep demos belonging to current leads
    active_demo_filenames = set()
    for lead in leads:
        demo_url = (lead.get("demo_url") or "").strip()
        if not demo_url:
            demo_url, demo_path = demo_generator.generate_demo_for_lead(lead)
            if demo_url:
                db.update_lead_enrichment(lead_id=lead["id"], demo_url=demo_url)
                lead["demo_url"] = demo_url
            if demo_path:
                active_demo_filenames.add(Path(demo_path).name)
        else:
            active_demo_filenames.add(Path(demo_url.split("?")[0]).name)

    for html_file in demos_dir.glob("*.html"):
        if html_file.name not in active_demo_filenames:
            try:
                html_file.unlink()
            except Exception:
                pass

    leads = db.get_leads(limit=1000)
    stats = db.get_dashboard_stats()
    today_counts = db.get_today_outreach_counts()
    warmup_start = db.get_warmup_start_date()
    per_box_cap, warmup_day = get_warmup_daily_cap(
        warmup_start,
        configured_limit=min(settings.DAILY_EMAIL_LIMIT, HARD_MAX_EMAILS_PER_MAILBOX),
        hard_max=HARD_MAX_EMAILS_PER_MAILBOX,
    )
    acct_count = max(1, len(settings.get_smtp_accounts()))
    effective_cap = per_box_cap * acct_count

    stats["emails_today"] = today_counts.get("emails_today", stats.get("emails_today", 0))
    stats["whatsapps_today"] = today_counts.get("whatsapps_today", stats.get("whatsapps_today", 0))
    stats["daily_email_limit"] = effective_cap
    stats["warmup_day"] = warmup_day

    logs = db.get_recent_logs(limit=100)
    customer_requests = db.get_customer_requests(limit=50)
    autopilot_state = db.get_autopilot_state()
    next_target = autopilot.get_next_target()
    conversations = db.get_all_conversations_grouped()
    metrics = db.get_funnel_metrics()
    daily_reports = db.get_daily_reports(limit=30)
    outreach_logs = db.get_outreach_logs(limit=100)

    manual_queue = []
    for mlead in db.get_manual_outreach_queue(limit=100):
        scripts = build_manual_scripts(mlead)
        mlead["whatsapp_message"] = scripts["whatsapp_message"]
        mlead["wa_me_url"] = scripts["wa_me_url"]
        mlead["call_opener"] = scripts["call_opener"]
        mlead["detected_language"] = scripts["language"]
        manual_queue.append(mlead)

    call_list = []
    for clead in db.get_daily_call_list(limit=20):
        scripts = build_manual_scripts(clead)
        clead["call_opener"] = scripts["call_opener"]
        clead["whatsapp_message"] = scripts["whatsapp_message"]
        clead["wa_me_url"] = scripts["wa_me_url"]
        clead["detected_language"] = scripts["language"]
        call_list.append(clead)

    # Synthesize real-time reply alerts from latest genuine CLIENT replies for GitHub Pages
    dynamic_alerts = []
    for conv_lead in conversations:
        for msg in conv_lead.get("messages") or []:
            if (msg.get("sender") or "").upper() != "CLIENT":
                continue
            intent = (msg.get("detected_intent") or "").upper()
            if intent in ("AUTO_REPLY", "BOUNCE", "NOT_INTERESTED"):
                continue
            dynamic_alerts.append(
                {
                    "id": msg["id"],
                    "lead_id": conv_lead["id"],
                    "business_name": conv_lead.get("business_name") or "Client",
                    "channel": msg.get("channel") or "EMAIL",
                    "intent": intent,
                    "phone": conv_lead.get("phone") or "",
                    "email": conv_lead.get("email") or "",
                    "client_message": (msg.get("message_text") or "")[:240],
                    "timestamp": msg.get("created_at") or "",
                    "is_deal_won": intent == "DEAL_WON" or conv_lead.get("status") == "CLOSED_WON",
                }
            )
    dynamic_alerts.sort(key=lambda a: a["id"])

    dashboard_payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "stats": stats,
        "state": {
            "campaign_running": False,
            "current_stage": "24/7 Cloud AutoPilot Active",
            "current_location": autopilot_state.get("current_city") or next_target.get("location", "Lyon, France"),
            "current_category": autopilot_state.get("current_category") or next_target.get("category", "restaurant"),
            "next_outreach_countdown": 0,
            "hot_lead_alerts": dynamic_alerts[-10:],
            "whatsapp_status": {
                "connected": False,
                "status_text": "Semi-Manual wa.me Queue Active",
            },
            "imap_status": db.get_imap_status(),
            "outreach_pause_status": db.get_outreach_pause_status(),
            "dry_run": settings.DRY_RUN,
        },
        "leads": leads,
        "logs": logs,
        "customer_requests": customer_requests,
        "autopilot": autopilot_state,
        "next_target": next_target,
        "conversations": conversations,
        "metrics": metrics,
        "manual_queue": manual_queue,
        "call_list": call_list,
        "daily_reports": daily_reports,
        "outreach_logs": outreach_logs,
    }

    dashboard_json_path = data_dir / "dashboard.json"
    dashboard_json_path.write_text(json.dumps(dashboard_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Exported {len(leads)} leads, {len(conversations)} conversations & full dashboard data to docs/data/dashboard.json")

    presets_payload = {
        "locations": GLOBAL_LOCATIONS,
        "categories": GLOBAL_CATEGORIES,
        "hot_presets": HOT_GLOBAL_PRESETS,
    }
    (data_dir / "presets.json").write_text(json.dumps(presets_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    static_dir = BASE_DIR / "static"
    if static_dir.exists():
        index_html_src = static_dir / "index.html"
        if index_html_src.exists():
            html_text = index_html_src.read_text(encoding="utf-8")
            html_text = html_text.replace('href="/static/styles.css"', 'href="./styles.css"')
            html_text = html_text.replace('src="/static/app.js"', 'src="./app.js"')
            html_text = html_text.replace('href="/static/', 'href="./')
            html_text = html_text.replace('src="/static/', 'src="./')
            if (docs_dir / "motion-director.js").exists() and "motion-director.js" not in html_text:
                motion_scripts = (
                    '  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>\n'
                    '  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>\n'
                    '  <script src="./app.js"></script>\n'
                    '  <script src="./motion-director.js"></script>'
                )
                html_text = html_text.replace('  <script src="./app.js"></script>', motion_scripts)
            (docs_dir / "index.html").write_text(html_text, encoding="utf-8")

        styles_css_src = static_dir / "styles.css"
        if styles_css_src.exists():
            shutil.copy2(styles_css_src, docs_dir / "styles.css")

        app_js_src = static_dir / "app.js"
        if app_js_src.exists():
            shutil.copy2(app_js_src, docs_dir / "app.js")

    src_screenshots = BASE_DIR / "screenshots"
    active_screenshots = set()
    for l in leads:
        for field in ("screenshot_desktop", "screenshot_mobile", "maps_screenshot"):
            val = (l.get(field) or "").strip()
            if val:
                active_screenshots.add(Path(val).name)

    for img in docs_screenshots_dir.glob("*.png"):
        if img.name not in active_screenshots:
            try:
                img.unlink()
            except Exception:
                pass

    if src_screenshots.exists():
        for img_file in src_screenshots.glob("*.png"):
            if img_file.name in active_screenshots:
                dest = docs_screenshots_dir / img_file.name
                try:
                    shutil.copy2(img_file, dest)
                except Exception:
                    pass

    (docs_dir / ".nojekyll").write_text("", encoding="utf-8")
    print("GitHub Pages docs & dynamic dashboard export complete!")


if __name__ == "__main__":
    export_pages_data()
