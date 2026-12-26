"""
Lead Quality Scoring, Recipient Email Validation (Syntax + Disposable + MX),
and Business Domain Deduplication Helpers.
"""

import re
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

try:
    import dns.resolver
    import dns.exception
    DNSPYTHON_AVAILABLE = True
except ImportError:
    dns = None
    DNSPYTHON_AVAILABLE = False


_EMAIL_SYNTAX_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]{1,64}@[a-zA-Z0-9.\-]{1,189}\.[a-zA-Z]{2,24}$"
)

REJECTED_EMAIL_PREFIXES = (
    "example@", "test@", "testing@", "demo@", "sample@",
    "noreply", "no-reply", "donotreply", "do-not-reply",
    "mailer-daemon", "postmaster", "hostmaster",
    "webmaster@", "privacy@", "gdpr@", "rgpd@", "dpo@", "datenschutz@",
    "legal@", "accessibility@", "donations@", "careers@", "jobs@",
    "recruiting@", "press@", "abuse@", "compliance@", "billing@",
    "invoice@", "unsubscribe@", "bounce@", "user@", "name@", "your@",
)

REJECTED_EMAIL_DOMAINS = frozenset({
    "example.com", "example.org", "example.net", "test.com", "domain.com",
    "email.com", "yoursite.com", "yourdomain.com", "sentry.io", "sentry-next.wixpress.com",
    "wixpress.com", "wix.com", "squarespace.com", "wordpress.org", "w3.org",
    "schema.org", "googleapis.com", "googleusercontent.com", "google.com",
    "yelp.com", "tripadvisor.com", "facebook.com", "instagram.com",
})

DISPOSABLE_EMAIL_DOMAINS = frozenset({
    "mailinator.com", "guerrillamail.com", "guerrillamailblock.com", "tempmail.com",
    "temp-mail.org", "10minutemail.com", "yopmail.com", "trashmail.com",
    "sharklasers.com", "throwawaymail.com", "dispostable.com", "getnada.com",
    "maildrop.cc", "fakeinbox.com", "mohmal.com", "mintemail.com",
})

SOCIAL_OR_BOOKING_HOSTS = (
    "facebook.com", "fb.com", "m.facebook.com", "instagram.com", "linktr.ee",
    "linktree.com", "booking.com", "airbnb.", "opentable.", "thefork.",
    "lafourchette.", "treatwell.", "planity.", "doctolib.", "fresha.com",
    "booksy.com", "square.site", "wa.me", "whatsapp.com", "yelp.",
    "tripadvisor.", "business.site", "google.com/maps", "goo.gl",
)

FREEMAIL_OR_SHARED_DOMAINS = frozenset({
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.fr", "yahoo.es", "yahoo.it",
    "yahoo.co.uk", "yahoo.de", "hotmail.com", "hotmail.fr", "hotmail.es", "hotmail.co.uk",
    "outlook.com", "live.com", "msn.com", "icloud.com", "me.com", "aol.com",
    "protonmail.com", "proton.me", "gmx.com", "gmx.de", "web.de", "orange.fr",
    "free.fr", "sfr.fr", "libero.it", "wp.pl", "o2.pl", "seznam.cz", "sapo.pt",
})

CHAIN_OR_INSTITUTION_KEYWORDS = (
    # Global / European fast food, retail, hotels, salons, gyms
    "mcdonald", "starbucks", "subway", "domino's", "dominos", "pizza hut", "kfc",
    "burger king", "tim hortons", "dunkin", "wendy's", "chipotle", "taco bell",
    "carrefour", "lidl", "aldi", "ikea", "zara", "h&m", "decathlon", "sephora",
    "accor", "novotel", "ibis ", "mercure", "b&b hotel", "premier inn", "travelodge",
    "hilton", "marriott", "hyatt", "sheraton", "four seasons", "radisson",
    "jd wetherspoon", "wetherspoons", "nando's", "nandos", "pret a manger",
    "costa coffee", "greggs", "boots ", "specsavers", "franprix", "monoprix",
    "paul boulangerie", "jean louis david", "franck provost", "toni&guy", "sassoon",
    "basic-fit", "puregym", "planet fitness", "equinox", "la fitness", "orangetheory",
    "rossmann", "biedronka", "żabka", "zabka", "albert heijn", "tesco", "sainsbury",
    "walmart", "target", "costco", "amazon", "apple store",
    # Hospitals, government, public institutions
    "hospital", "hôpital", "hopital", "szpital", "nemocnice", "ospedale",
    "krankenhaus", "universitätsklinikum", "chu ", "nhs ",
    "municipality", "mairie", "ayuntamiento", "gemeente", "urząd", "urzad",
    "prefecture", "préfecture", "ministry", "government", "stadtverwaltung",
)

_MX_CACHE: Dict[str, Tuple[bool, str]] = {}


def extract_domain(url_or_email: str) -> str:
    """Extract clean normalized domain (without www.) from a URL or email address."""
    val = (url_or_email or "").strip().lower()
    if not val:
        return ""
    if "@" in val and "://" not in val:
        dom = val.split("@")[-1].split("/")[0].strip()
    else:
        if "://" not in val:
            val = "https://" + val
        try:
            dom = (urlparse(val).netloc or "").split(":")[0].strip().lower()
        except Exception:
            dom = ""
    if dom.startswith("www."):
        dom = dom[4:]
    return dom


def is_social_or_directory_url(website: str) -> bool:
    """True when the listed URL is just a social/directory/booking platform rather than their own site."""
    w = (website or "").strip().lower()
    if not w:
        return False
    return any(host in w for host in SOCIAL_OR_BOOKING_HOSTS)


def is_chain_hospital_gov_brand(business_name: str, website: str = "") -> bool:
    """True for corporate chains, franchises, hospitals, government bodies, and big brands."""
    low = f" {(business_name or '').strip().lower()} {(website or '').strip().lower()} "
    if any(kw in low for kw in CHAIN_OR_INSTITUTION_KEYWORDS):
        return True
    dom = extract_domain(website)
    if dom.endswith((".gov", ".gov.uk", ".gouv.fr", ".gob.es", ".gov.pl", ".gov.it")):
        return True
    return False


def has_valid_mx_record(domain: str) -> Tuple[bool, str]:
    """Verify domain has MX records using dnspython (with cache)."""
    dom = (domain or "").strip().lower()
    if not dom or "." not in dom:
        return False, "Invalid domain"
    if dom in _MX_CACHE:
        return _MX_CACHE[dom]
    if not DNSPYTHON_AVAILABLE:
        return True, "MX_SKIPPED_NO_DNSPYTHON"
    try:
        answers = dns.resolver.resolve(dom, "MX", lifetime=4.0)
        ok = len(list(answers)) > 0
        res = (ok, "MX_OK" if ok else "NO_MX_RECORD")
        _MX_CACHE[dom] = res
        return res
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        res = (False, "NO_MX_OR_NXDOMAIN")
        _MX_CACHE[dom] = res
        return res
    except Exception as exc:
        # Transient timeout: don't cache permanently, treat as unverified
        return False, f"MX_LOOKUP_ERROR: {exc}"


def validate_recipient_email(email_addr: str, check_mx: bool = True) -> Tuple[bool, str]:
    """Validate syntax, reject placeholder/system/disposable emails, and verify MX records."""
    em = (email_addr or "").strip().lower()
    if not em or len(em) > 100 or not _EMAIL_SYNTAX_RE.match(em):
        return False, "INVALID_SYNTAX"

    if any(em.startswith(pref) for pref in REJECTED_EMAIL_PREFIXES):
        return False, "REJECTED_SYSTEM_PREFIX"

    if em.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js")):
        return False, "INVALID_ASSET_EXTENSION"

    domain = em.split("@")[1]
    if any(bad == domain or domain.endswith("." + bad) for bad in REJECTED_EMAIL_DOMAINS):
        return False, "REJECTED_PLACEHOLDER_DOMAIN"

    if any(disp == domain or domain.endswith("." + disp) for disp in DISPOSABLE_EMAIL_DOMAINS):
        return False, "REJECTED_DISPOSABLE_DOMAIN"

    if "sentry" in domain or "wixpress" in domain:
        return False, "REJECTED_PLATFORM_DOMAIN"

    if check_mx:
        mx_ok, mx_reason = has_valid_mx_record(domain)
        if not mx_ok:
            return False, mx_reason

    return True, "VALID"


def score_email_candidate(email_addr: str, business_domain: str = "") -> int:
    """
    Rank valid recipient email candidates:
    - Owner/named addresses on business domain highest (40),
    - info@/contact@/hello@ on business domain next (32),
    - Other role addresses (booking/reservations) (24),
    - Generic support/sales/admin gatekeepers deprioritised (12).
    """
    em = (email_addr or "").strip().lower()
    if "@" not in em:
        return 0
    prefix, domain = em.split("@", 1)
    score = 15

    if business_domain and (domain == business_domain or domain.endswith("." + business_domain)):
        score += 15
    elif domain in FREEMAIL_OR_SHARED_DOMAINS:
        score -= 5

    if any(h in prefix for h in ("owner", "founder", "director", "gerant", "chef", "dr.")):
        score += 25
    elif prefix in ("info", "contact", "hello", "bonjour", "hola", "ola", "kontakt", "biuro", "ufficio", "ciao"):
        score += 18
    elif re.match(r"^[a-z]{3,15}(?:\.[a-z]{2,15})?$", prefix) and prefix not in (
        "admin", "support", "sales", "marketing", "office", "help", "desk", "reception", "noreply"
    ):
        score += 22  # Named owner/person@business.tld
    elif prefix in ("booking", "bookings", "reservations", "reservas", "appointments", "orders"):
        score += 12
    elif prefix in ("support", "sales", "marketing", "admin", "help", "service"):
        score -= 4

    return score


def compute_lead_score(
    lead: Dict[str, Any],
    tech_scan: Optional[Dict[str, Any]] = None,
    check_mx: bool = False,
) -> Tuple[int, List[str]]:
    """
    Compute quality score for small local EU businesses needing a website:
      +40  no website or website is only Facebook/Instagram/Linktree/Booking page
      +25  site is http-only, not mobile-friendly / no viewport, loads >4s, or unreachable
      +15  rating 3.0-4.5 and reviews_count 10-300
      +10  has phone number
      +10  real valid email found
      -100 chains/franchises, hospitals, government, large brands
      -50  site already modern (high auditor score >= 80)
    """
    score = 0
    reasons: List[str] = []

    bname = (lead.get("business_name") or "").strip()
    website = (lead.get("website") or "").strip()
    phone = (lead.get("phone") or "").strip()
    email = (lead.get("email") or "").strip()
    rating = float(lead.get("rating") or 0.0)
    reviews = int(lead.get("reviews_count") or 0)

    if tech_scan is None:
        report = lead.get("audit_report") or {}
        if isinstance(report, dict):
            tech_scan = report.get("technical_scan")

    if is_chain_hospital_gov_brand(bname, website):
        score -= 100
        reasons.append("-100 chain/hospital/gov/large brand")

    if not website or is_social_or_directory_url(website):
        score += 40
        reasons.append("+40 no standalone website")
    else:
        is_http_only = website.lower().startswith("http://")
        load_ms = int((tech_scan or {}).get("load_time_ms") or 0)
        not_mobile = tech_scan is not None and tech_scan.get("is_mobile_friendly") is False
        unreachable = tech_scan is not None and tech_scan.get("reachable") is False
        if is_http_only or not_mobile or load_ms > 4000 or unreachable:
            score += 25
            reasons.append("+25 outdated/http/slow/non-mobile website")
        elif tech_scan and int(tech_scan.get("technical_score") or 0) >= 80:
            score -= 50
            reasons.append("-50 modern website")

    if 3.0 <= rating <= 4.5 and 10 <= reviews <= 300:
        score += 15
        reasons.append("+15 established under-served rating/reviews")

    if phone:
        score += 10
        reasons.append("+10 has phone")

    if email:
        em_ok, _ = validate_recipient_email(email, check_mx=check_mx)
        if em_ok:
            score += 10
            reasons.append("+10 valid email")

    return score, reasons
