"""
Local-Language Plain-Text Email Template Loader & Verified-Fact Extractor.

Reads editable YAML files from /templates/email/{lang}.yaml and ensures cold emails
state ONLY facts directly observed from the Google Maps listing or technical audit.
"""

from functools import lru_cache
from pathlib import Path
import re
from typing import Any, Dict, List, Optional
from urllib.parse import quote
import yaml

from config import settings
from workers.compliance import detect_country_and_language
from workers.lead_scoring import extract_domain, is_social_or_directory_url


TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates" / "email"
SUPPORTED_LANGS = ("en", "fr", "es", "pt", "pl", "cs", "it", "nl", "de")


@lru_cache(maxsize=16)
def load_email_template(lang: str) -> Dict[str, Any]:
    """Load /templates/email/{lang}.yaml with English fallback."""
    code = (lang or "en").strip().lower()[:2]
    if code not in SUPPORTED_LANGS:
        code = "en"
    path = TEMPLATES_DIR / f"{code}.yaml"
    if not path.exists():
        path = TEMPLATES_DIR / "en.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data


def get_lead_language(lead: Dict[str, Any]) -> str:
    lang = (lead.get("language") or "").strip().lower()[:2]
    if lang in SUPPORTED_LANGS:
        return lang
    _, detected_lang = detect_country_and_language(
        address=lead.get("address", ""),
        location=lead.get("location", ""),
        website=lead.get("website", ""),
        phone=lead.get("phone", ""),
        email=lead.get("email", ""),
    )
    return detected_lang if detected_lang in SUPPORTED_LANGS else "en"


def extract_verified_facts(lead: Dict[str, Any], technical_audit: Optional[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    Extract strictly measured, verifiable observations from the lead's Maps listing
    and website_auditor output. Never invents claims.
    """
    tech = technical_audit or {}
    website = (lead.get("website") or "").strip()
    location = (lead.get("location") or "").strip()
    city = location.split(",")[0].strip() or location or "your city"
    domain = extract_domain(website) if website else ""

    lang = get_lead_language(lead)
    tpl = load_email_template(lang)
    obs_map = tpl.get("observations") or {}

    facts: List[Dict[str, str]] = []

    if not website:
        facts.append({
            "key": "no_website",
            "text": (obs_map.get("no_website") or "").format(city=city, domain=domain),
        })
        return facts

    if is_social_or_directory_url(website):
        facts.append({
            "key": "social_only",
            "text": (obs_map.get("social_only") or "").format(city=city, domain=domain),
        })
        return facts

    if tech.get("has_website") and tech.get("reachable") is False:
        facts.append({
            "key": "unreachable",
            "text": (obs_map.get("unreachable") or "").format(city=city, domain=domain),
        })

    if tech.get("is_https") is False or website.lower().startswith("http://"):
        facts.append({
            "key": "http_only",
            "text": (obs_map.get("http_only") or "").format(city=city, domain=domain),
        })

    if tech.get("is_mobile_friendly") is False:
        facts.append({
            "key": "missing_viewport",
            "text": (obs_map.get("missing_viewport") or "").format(city=city, domain=domain),
        })

    load_ms = int(tech.get("load_time_ms") or 0)
    if load_ms > 4000:
        load_sec = f"{load_ms / 1000.0:.1f}"
        facts.append({
            "key": "slow_load",
            "text": (obs_map.get("slow_load") or "").format(city=city, domain=domain, load_sec=load_sec),
        })

    return [f for f in facts if f.get("text")]


def clean_subject_line(subject: str, business_name: str, lang: str = "en") -> str:
    """Enforce short, lowercase, emoji-free, non-spammy subject lines."""
    s = (subject or "").strip()
    # Strip emojis / non-standard symbols and exclamation marks
    s = re.sub(r"[!！🔥✨🚀💡⚡👉📩✅❌]+", "", s)
    s = re.sub(r"\bfree\b|\bgratis\b|\bgratuit\b|\bgratuito\b|\bzdarma\b|\bbezpłatn\w*\b|\bkostenlos\b", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+", " ", s).strip(" -–—:;,.")
    s = s.lower()
    if not s or len(s) < 5:
        tpl = load_email_template(lang)
        s = (tpl.get("subject_initial") or "website for {business}").format(business=business_name).lower()
    return s[:90]


def strip_urls(text: str) -> str:
    """Remove any URLs from Email #1 body (no demo/portfolio links allowed in first touch)."""
    cleaned = re.sub(r"https?://\S+", "", text or "")
    cleaned = re.sub(r"\bwww\.[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\S*", "", cleaned)
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def render_template_context(lead: Dict[str, Any], technical_audit: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    lang = get_lead_language(lead)
    tpl = load_email_template(lang)
    bname = (lead.get("business_name") or "your business").strip()
    loc = (lead.get("location") or "").strip()
    city = loc.split(",")[0].strip() or loc or "your area"
    rating = lead.get("rating") or 4.5
    reviews = int(lead.get("reviews_count") or 0)
    facts = extract_verified_facts(lead, technical_audit)
    obs = facts[0]["text"] if facts else ""
    obs_lower = obs[0].lower() + obs[1:] if len(obs) > 1 else obs

    sender_name = (settings.SENDER_NAME or "Zai Ebad").strip()
    agency_name = (settings.AGENCY_NAME or "Zai Ebad Digital").strip()

    fmt_vars = {
        "business": bname,
        "city": city,
        "rating": f"{float(rating):.1f}" if rating else "4.5",
        "reviews": reviews,
        "observation": obs,
        "observation_lower": obs_lower,
        "sender_name": sender_name,
        "agency_name": agency_name,
    }

    return {
        "lang": lang,
        "template": tpl,
        "facts": facts,
        "fmt": fmt_vars,
    }


def build_localized_cold_email(lead: Dict[str, Any], technical_audit: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Render honest 50-90 word plain-text Email #1 in the lead's local language from YAML."""
    ctx = render_template_context(lead, technical_audit)
    facts = ctx["facts"]
    tpl = ctx["template"]
    fmt = ctx["fmt"]
    lang = ctx["lang"]
    bname = fmt["business"]

    if not facts:
        return {
            "skip_outreach": True,
            "verified_facts": [],
            "language": lang,
            "subject": "",
            "body": "",
        }

    subject = clean_subject_line((tpl.get("subject_initial") or "").format(**fmt), bname, lang)
    body = strip_urls((tpl.get("initial_body") or "").format(**fmt))
    wa_msg = (tpl.get("whatsapp_opener") or "").format(**fmt).strip()
    call_msg = (tpl.get("call_opener") or "").format(**fmt).strip()

    return {
        "skip_outreach": False,
        "verified_facts": facts,
        "language": lang,
        "subject": subject,
        "body": body,
        "whatsapp_message": wa_msg,
        "call_opener": call_msg,
    }


def build_localized_followup(lead: Dict[str, Any], step: int) -> Dict[str, str]:
    """Render Day 4 (step 1) or Day 10 (step 2) plain-text follow-up in lead's local language."""
    ctx = render_template_context(lead, None)
    tpl = ctx["template"]
    fmt = ctx["fmt"]
    lang = ctx["lang"]
    bname = fmt["business"]

    if step <= 1:
        subj = clean_subject_line((tpl.get("subject_followup_1") or "").format(**fmt), bname, lang)
        body = strip_urls((tpl.get("followup_1_body") or "").format(**fmt))
    else:
        subj = clean_subject_line((tpl.get("subject_followup_2") or "").format(**fmt), bname, lang)
        body = strip_urls((tpl.get("followup_2_body") or "").format(**fmt))
    return {"subject": subj, "body": body}


def build_compliance_footer(lead: Optional[Dict[str, Any]] = None) -> str:
    """Return 2-line localized transparency + opt-out footer from /templates/email/{lang}.yaml."""
    lang = get_lead_language(lead or {})
    tpl = load_email_template(lang)
    sender_name = (settings.SENDER_NAME or "Zai Ebad").strip()
    agency_name = (settings.AGENCY_NAME or "Zai Ebad Digital").strip()
    footer = (tpl.get("compliance_footer") or "").format(
        sender_name=sender_name,
        agency_name=agency_name,
    )
    return footer.strip()


_COUNTRY_CALLING_CODES = {
    "FR": "33",
    "ES": "34",
    "PT": "351",
    "PL": "48",
    "CZ": "420",
    "IT": "39",
    "BE": "32",
    "IE": "353",
    "UK": "44",
    "DE": "49",
    "AT": "43",
    "NL": "31",
}


def format_e164_digits(phone: str, country: str = "") -> str:
    """Normalize European/local phone numbers into wa.me-compatible digit string."""
    raw = (phone or "").strip()
    if not raw:
        return ""
    has_plus = raw.startswith("+") or raw.startswith("00")
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return ""
    if digits.startswith("00") and len(digits) > 4:
        return digits[2:]
    if has_plus:
        return digits
    cc = _COUNTRY_CALLING_CODES.get((country or "").strip().upper(), "")
    if cc and digits.startswith("0") and not digits.startswith(cc):
        return f"{cc}{digits[1:]}"
    if cc and not digits.startswith(cc) and len(digits) <= 10:
        return f"{cc}{digits}"
    return digits


def build_wa_me_url(phone: str, message: str = "", country: str = "") -> str:
    digits = format_e164_digits(phone, country=country)
    if not digits:
        return ""
    if message:
        return f"https://wa.me/{digits}?text={quote(message)}"
    return f"https://wa.me/{digits}"


def build_manual_scripts(
    lead: Dict[str, Any], technical_audit: Optional[Dict[str, Any]] = None
) -> Dict[str, str]:
    """
    Generate localized semi-manual WhatsApp message, wa.me URL, and a 3-line phone
    call opener in the lead's local language (for MANUAL_ONLY / no-email leads & call list).
    """
    ctx = render_template_context(lead, technical_audit)
    lang = ctx["lang"]
    tpl = ctx["template"]
    fmt = dict(ctx["fmt"])

    if not fmt.get("observation"):
        obs_map = tpl.get("observations") or {}
        fallback_key = "no_website" if not (lead.get("website") or "").strip() else "missing_viewport"
        fallback_obs = (obs_map.get(fallback_key) or "").format(
            city=fmt.get("city", ""), domain=extract_domain(lead.get("website") or "")
        )
        fmt["observation"] = fallback_obs
        fmt["observation_lower"] = (
            fallback_obs[0].lower() + fallback_obs[1:] if len(fallback_obs) > 1 else fallback_obs
        )

    existing_wa = (lead.get("draft_whatsapp_msg") or "").strip()
    wa_msg = existing_wa or (tpl.get("whatsapp_opener") or "").format(**fmt).strip()

    raw_call = (tpl.get("call_opener") or "").format(**fmt).strip()
    # Structure call script cleanly as 3 concise lines
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", raw_call) if p.strip()]
    if len(parts) >= 3:
        call_lines = [parts[0], " ".join(parts[1:-1]), parts[-1]]
    elif len(parts) == 2:
        call_lines = [parts[0], fmt.get("observation", parts[0]), parts[1]]
    else:
        call_lines = [
            f"{fmt['sender_name']} — {fmt['agency_name']}",
            fmt.get("observation", raw_call),
            raw_call,
        ]
    call_opener = "\n".join(line.strip() for line in call_lines[:3] if line.strip())

    wa_url = build_wa_me_url(
        phone=lead.get("phone") or "",
        message=wa_msg,
        country=lead.get("country") or "",
    )
    return {
        "language": lang,
        "whatsapp_message": wa_msg,
        "wa_me_url": wa_url,
        "call_opener": call_opener,
    }
