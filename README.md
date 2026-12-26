# Lead Hunter — European B2B Website Outreach & Deliverability Engine

Autonomous **Lead Discovery, Website Technical Auditing, Compliance-Gated Cold Email Outreach, and Semi-Manual Phone/WhatsApp Queue** built with **FastAPI + Playwright + SQLite**.

> **Important Compliance & Safety Notice:** This software implements technical safeguards (per-country gating, opt-out suppression lists, rate limits, warm-up ramps, and IMAP fail-safes). It is **not legal advice** — consult an EU/UK GDPR & ePrivacy lawyer before scaling outbound campaigns.

---

## Architecture Overview

- `main.py` — FastAPI backend, REST API, `/metrics` funnel stats, `/api/preflight`, `/api/suppression/*`, `/api/manual-queue`, `/api/call-list`, and static dashboard UI.
- `config.py` — Environment configuration (`DRY_RUN`, Europe targeting, single/multi-mailbox SMTP/IMAP settings, limits).
- `database.py` — SQLite schema + idempotent migrations (`schema_migrations`), duplicate/domain dedupe, follow-up guard (`BLOCKED_DUPLICATE_GUARD`), `suppression_list`, warm-up state, 48h auto-pause tracker, and `/metrics` analytics.
- `workers/global_presets.py` — Europe-only rotation across cities of ~100k–1M population (`FR, ES, PT, PL, CZ, IT, BE, IE, UK`) with local-language Google Maps queries.
- `workers/compliance.py` — Country/language detection & `can_cold_email(lead)` safeguard (`DE/AT/NL -> MANUAL_ONLY`, `UK -> Ltd/LLP/PLC only`, blocks personal freemail sole traders).
- `workers/lead_scoring.py` — Need-based lead scoring (`+40` no/social website, `+25` HTTP/slow/no viewport, `+15` rating 3.0–4.5 & 10–300 reviews, `-100` chains/hospitals/gov) + `dnspython` MX & role/disposable email filtering.
- `workers/email_templates.py` & `templates/email/{lang}.yaml` — Editable localized plain-text templates (`en, fr, es, pt, pl, cs, it, nl, de`), strict verified-fact enforcement, AI grammar review hook, 2-line localized compliance footer, and 3-line phone call openers.
- `workers/deliverability.py` & `workers/email_worker.py` — Plain-text cold email MIME (`List-Unsubscribe`, `Message-ID`, `Date`), Day 1–14 warm-up ramp (`5,10,10,15,15,15,20,20,20,25...`), Mon–Fri local send windows (`09:30–12:00`, `14:00–16:30`), 3–9 min delays, exponential backoff SMTP retries (no retry on `5xx`), multi-mailbox rotation, IMAP fail-safe pause, and DNS SPF/DKIM/DMARC preflight.
- `workers/autopilot.py` — Autonomous rotation cycle, Day-4 & Day-10 follow-ups (`SEQUENCE_COMPLETE` after max 2 follow-ups), and semi-manual queue handoff (never auto-sends WhatsApp).

---

## Setup & Installation (Windows / Linux)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\playwright.exe install chromium
copy .env.example .env
```

Start the dashboard locally (stays in safe `DRY_RUN=true` mode by default):

```powershell
.\.venv\Scripts\python.exe main.py
```

Open `http://127.0.0.1:8000` in your browser.

---

## Switching `DRY_RUN` Off (Pre-Launch Checklist)

By default, `.env.example` and `config.py` enforce **`DRY_RUN=true`**. While `DRY_RUN=true`, every send logs `WOULD SEND to <recipient>: <subject>` and writes `DRY_RUN` in SQLite without touching SMTP or WhatsApp.

Before setting `DRY_RUN=false` in `.env`:

1. **Configure a dedicated sending mailbox** (Google Workspace, Zoho Mail EU, or a fresh Gmail App Password via `.env`). Avoid sending cold B2B campaigns from your primary personal inbox.
2. **Run `/api/preflight`** (or click **Run Preflight** under **Knowledge & .env** in the UI) and confirm:
   - `SPF`: **OK**
   - `DKIM`: **OK** (set `DKIM_SELECTOR` in `.env` if using a custom selector)
   - `DMARC`: **OK**
   - `SMTP` & `IMAP` login: **OK**
   - `DRY_RUN`: flip to **`false`** only after all checks pass.
3. **Review localized YAML templates** in `/templates/email/` (`fr.yaml`, `es.yaml`, `pt.yaml`, etc.) with native speakers before enabling live sends.
4. **Respect warm-up limits:** Leave `DAILY_EMAIL_LIMIT=25` (hard ceiling `40` per mailbox) and let the 14-day warm-up ramp (`WARMUP_START_DATE`) build sender reputation gradually.

---

## Running Automated Tests

```powershell
.\.venv\Scripts\python.exe -m compileall -q .
.\.venv\Scripts\python.exe -m pytest -v tests
```

All tests run cleanly with `DRY_RUN=true` and zero network/SMTP mutations.
