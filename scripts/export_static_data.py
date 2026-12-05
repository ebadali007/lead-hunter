import json
import sys
from pathlib import Path
import shutil

# Ensure root directory is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database import db
from workers.demo_generator import demo_generator
from workers.global_presets import GLOBAL_CATEGORIES, GLOBAL_LOCATIONS, HOT_GLOBAL_PRESETS
from workers.maps_scraper import normalize_instagram_url
from workers.website_auditor import compute_buying_signal


def export_pages_data():
    docs_dir = BASE_DIR / "docs"
    data_dir = docs_dir / "data"
    docs_screenshots_dir = docs_dir / "screenshots"
    demos_dir = docs_dir / "demos"

    docs_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    docs_screenshots_dir.mkdir(parents=True, exist_ok=True)
    demos_dir.mkdir(parents=True, exist_ok=True)

    # 1. Backfill Buying Signal, Live Custom Demo HTML & Short DM Script for ALL leads (single transaction, 0 LLM cost!)
    leads = db.get_leads(limit=1000)
    demos_generated = 0
    enrichment_batch = []
    for lead in leads:
        lid = lead["id"]
        report = lead.get("audit_report") or {}
        tech_scan = report.get("technical_scan") or {}

        buying_signal = lead.get("buying_signal") or ""
        buying_signal_score = int(lead.get("buying_signal_score") or 0)
        if not buying_signal or buying_signal_score <= 0:
            buying_signal, buying_signal_score = compute_buying_signal(lead, tech_scan)
            lead["buying_signal"] = buying_signal
            lead["buying_signal_score"] = buying_signal_score

        # Generate bespoke niche HTML website demo in docs/demos/<slug>.html
        demo_url, _path = demo_generator.generate_demo_for_lead(lead)
        demos_generated += 1

        # Build punchy 2026 DM script with the real live demo link if missing
        dm_msg = lead.get("draft_dm_msg") or ""
        if not dm_msg or demo_url not in dm_msg:
            bname = lead.get("business_name") or "there"
            loc = (lead.get("location") or "your area").split(",")[0].strip()
            rating = lead.get("rating") or 4.8
            if not lead.get("website"):
                dm_msg = (
                    f"Hey {bname}! Love your {rating}★ reviews in {loc}. Noticed you don't have a website linked on Google yet, "
                    f"so I built a free custom mobile website preview for you: {demo_url} — zero pressure, let me know what you think!"
                )
            else:
                dm_msg = (
                    f"Hey {bname}! Saw your {rating}★ reviews in {loc} and whipped up a free modernized mobile website preview for you: "
                    f"{demo_url} — pay only if you love it, zero strings attached!"
                )

        # Clean fake platform handles like @wix / @shopify automatically
        raw_ig = (lead.get("instagram_url") or "").strip()
        clean_ig = normalize_instagram_url(raw_ig) if raw_ig else ""
        enrichment_batch.append((buying_signal, int(buying_signal_score or 0), demo_url, dm_msg, clean_ig, lid))

    # Single atomic SQLite batch write (100x faster, zero Windows WAL lock collisions)
    with db.get_conn() as conn:
        conn.executemany(
            """
            UPDATE leads
            SET buying_signal = ?, buying_signal_score = ?, demo_url = ?, draft_dm_msg = ?, instagram_url = ?
            WHERE id = ?
            """,
            enrichment_batch,
        )

    # Re-read freshly enriched leads sorted with REAL Instagram IDs + Hot Leads + Buying Signal right at the top!
    leads = db.get_leads(limit=1000)
    leads.sort(
        key=lambda x: (
            int(bool((x.get("instagram_url") or "").strip())),
            int(x.get("is_hot_lead") or 0),
            int(x.get("buying_signal_score") or 0),
            int(x.get("id") or 0),
        ),
        reverse=True,
    )

    stats = db.get_dashboard_stats()
    logs = db.get_recent_logs(limit=100)
    customer_requests = db.get_customer_requests(limit=50)
    autopilot_state = db.get_autopilot_state()

    dashboard_payload = {
        "stats": stats,
        "state": {
            "is_running": True,
            "active_campaign": {
                "location": autopilot_state.get("current_city") or "Global AutoPilot Rotation",
                "category": autopilot_state.get("current_category") or "High-Ticket Businesses",
                "status": "24/7 Cloud Engine Active",
            },
            "whatsapp_status": {
                "connected": False,
                "status": "2026 Omnichannel Live Demo + 1-Click DM Kit Active",
            },
        },
        "leads": leads,
        "logs": logs,
        "customer_requests": customer_requests,
        "autopilot": autopilot_state,
    }

    dashboard_json_path = data_dir / "dashboard.json"
    dashboard_json_path.write_text(json.dumps(dashboard_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Exported {len(leads)} leads & generated {demos_generated} live custom demo websites in docs/demos/")

    # 2. Export presets JSON
    presets_payload = {
        "locations": GLOBAL_LOCATIONS,
        "categories": GLOBAL_CATEGORIES,
        "hot_presets": HOT_GLOBAL_PRESETS,
    }
    presets_json_path = data_dir / "presets.json"
    presets_json_path.write_text(json.dumps(presets_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. Copy static assets to docs/ for self-contained GitHub Pages hosting
    static_dir = BASE_DIR / "static"
    if static_dir.exists():
        index_html_src = static_dir / "index.html"
        if index_html_src.exists():
            html_text = index_html_src.read_text(encoding="utf-8")
            html_text = html_text.replace('href="/static/styles.css"', 'href="./styles.css"')
            html_text = html_text.replace('src="/static/app.js"', 'src="./app.js"')
            html_text = html_text.replace('href="/static/', 'href="./')
            html_text = html_text.replace('src="/static/', 'src="./')
            (docs_dir / "index.html").write_text(html_text, encoding="utf-8")

        styles_css_src = static_dir / "styles.css"
        if styles_css_src.exists():
            shutil.copy2(styles_css_src, docs_dir / "styles.css")

        app_js_src = static_dir / "app.js"
        if app_js_src.exists():
            shutil.copy2(app_js_src, docs_dir / "app.js")

    # 4. Copy screenshots if any exist
    src_screenshots = BASE_DIR / "screenshots"
    if src_screenshots.exists():
        for img_file in src_screenshots.glob("*.png"):
            dest = docs_screenshots_dir / img_file.name
            if not dest.exists():
                try:
                    shutil.copy2(img_file, dest)
                except Exception:
                    pass

    # 5. Add .nojekyll so GitHub Pages does not skip special files
    (docs_dir / ".nojekyll").write_text("", encoding="utf-8")
    print("GitHub Pages docs & live demos export complete!")


if __name__ == "__main__":
    export_pages_data()
