"""
Europe Country/Language Detection & Pre-Outreach Compliance Gate.

NOTE: Technical safeguard only — NOT legal advice. Consult a qualified EU/UK
privacy/ePrivacy lawyer before scaling automated outreach.
"""

import re
from typing import Any, Dict, Tuple

from config import settings


COUNTRY_LANGUAGE_DEFAULTS: Dict[str, str] = {
    "FR": "fr",
    "ES": "es",
    "PT": "pt",
    "PL": "pl",
    "CZ": "cs",
    "IT": "it",
    "BE": "fr",
    "IE": "en",
    "UK": "en",
    "DE": "de",
    "AT": "de",
    "NL": "nl",
    "US": "en",
    "CA": "en",
    "AU": "en",
}

COUNTRY_TIMEZONES: Dict[str, str] = {
    "FR": "Europe/Paris",
    "ES": "Europe/Madrid",
    "PT": "Europe/Lisbon",
    "PL": "Europe/Warsaw",
    "CZ": "Europe/Prague",
    "IT": "Europe/Rome",
    "BE": "Europe/Brussels",
    "IE": "Europe/Dublin",
    "UK": "Europe/London",
    "DE": "Europe/Berlin",
    "AT": "Europe/Vienna",
    "NL": "Europe/Amsterdam",
    "US": "America/New_York",
    "CA": "America/Toronto",
    "AU": "Australia/Sydney",
}

_FLEMISH_CITIES = ("antwerp", "antwerpen", "ghent", "gent", "bruges", "brugge", "leuven", "mechelen", "hasselt", "vlaanderen")

_TLD_TO_COUNTRY = (
    (".co.uk", "UK"), (".org.uk", "UK"), (".uk", "UK"),
    (".fr", "FR"), (".es", "ES"), (".pt", "PT"),
    (".pl", "PL"), (".cz", "CZ"), (".it", "IT"),
    (".be", "BE"), (".ie", "IE"), (".de", "DE"),
    (".at", "AT"), (".nl", "NL"), (".ca", "CA"),
    (".com.au", "AU"), (".au", "AU"),
)

_PHONE_PREFIX_TO_COUNTRY = (
    ("+351", "PT"), ("+420", "CZ"), ("+353", "IE"),
    ("+33", "FR"), ("+34", "ES"), ("+48", "PL"),
    ("+39", "IT"), ("+32", "BE"), ("+44", "UK"),
    ("+49", "DE"), ("+43", "AT"), ("+31", "NL"),
)

_LOCATION_COUNTRY_CUES = (
    ("france", "FR"), ("lyon", "FR"), ("toulouse", "FR"), ("nantes", "FR"),
    ("strasbourg", "FR"), ("montpellier", "FR"), ("bordeaux", "FR"), ("lille", "FR"), ("nice", "FR"),
    ("spain", "ES"), ("españa", "ES"), ("sevilla", "ES"), ("seville", "ES"), ("valencia", "ES"),
    ("málaga", "ES"), ("malaga", "ES"), ("zaragoza", "ES"), ("bilbao", "ES"), ("murcia", "ES"),
    ("portugal", "PT"), ("porto", "PT"), ("braga", "PT"), ("coimbra", "PT"), ("funchal", "PT"), ("lisboa", "PT"), ("lisbon", "PT"),
    ("poland", "PL"), ("polska", "PL"), ("kraków", "PL"), ("krakow", "PL"), ("wrocław", "PL"), ("wroclaw", "PL"),
    ("poznań", "PL"), ("poznan", "PL"), ("gdańsk", "PL"), ("gdansk", "PL"), ("łódź", "PL"), ("lodz", "PL"),
    ("czech", "CZ"), ("czechia", "CZ"), ("brno", "CZ"), ("ostrava", "CZ"), ("plzeň", "CZ"), ("plzen", "CZ"), ("olomouc", "CZ"),
    ("italy", "IT"), ("italia", "IT"), ("bologna", "IT"), ("firenze", "IT"), ("florence", "IT"),
    ("torino", "IT"), ("turin", "IT"), ("verona", "IT"), ("padova", "IT"), ("bari", "IT"), ("genova", "IT"),
    ("belgium", "BE"), ("belgique", "BE"), ("belgië", "BE"), ("antwerp", "BE"), ("antwerpen", "BE"),
    ("ghent", "BE"), ("gent", "BE"), ("liège", "BE"), ("liege", "BE"), ("charleroi", "BE"), ("bruges", "BE"), ("namur", "BE"),
    ("ireland", "IE"), ("cork", "IE"), ("galway", "IE"), ("limerick", "IE"), ("waterford", "IE"), ("dublin", "IE"),
    ("united kingdom", "UK"), (", uk", "UK"), ("england", "UK"), ("scotland", "UK"), ("wales", "UK"),
    ("bristol", "UK"), ("leeds", "UK"), ("sheffield", "UK"), ("liverpool", "UK"), ("manchester", "UK"),
    ("birmingham", "UK"), ("glasgow", "UK"), ("edinburgh", "UK"), ("cardiff", "UK"), ("newcastle", "UK"),
    ("germany", "DE"), ("deutschland", "DE"), ("berlin", "DE"), ("münchen", "DE"), ("munich", "DE"), ("hamburg", "DE"), ("köln", "DE"),
    ("austria", "AT"), ("österreich", "AT"), ("vienna", "AT"), ("wien", "AT"), ("graz", "AT"), ("salzburg", "AT"),
    ("netherlands", "NL"), ("nederland", "NL"), ("amsterdam", "NL"), ("rotterdam", "NL"), ("utrecht", "NL"), ("eindhoven", "NL"),
    ("canada", "CA"), (", on,", "CA"), (", bc,", "CA"), (", qc,", "CA"), (", ab,", "CA"),
    ("australia", "AU"), (", nsw,", "AU"), (", vic,", "AU"), (", qld,", "AU"),
    ("usa", "US"), ("united states", "US"),
)

_FREEMAIL_PROVIDERS = frozenset({
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.fr", "yahoo.es", "yahoo.it", "yahoo.co.uk",
    "yahoo.de", "hotmail.com", "hotmail.fr", "hotmail.es", "hotmail.co.uk", "hotmail.it",
    "outlook.com", "outlook.fr", "outlook.es", "live.com", "msn.com", "icloud.com", "me.com",
    "aol.com", "protonmail.com", "proton.me", "gmx.com", "gmx.de", "web.de",
    "orange.fr", "wanadoo.fr", "free.fr", "sfr.fr", "laposte.net",
    "libero.it", "virgilio.it", "tiscali.it", "wp.pl", "o2.pl", "interia.pl", "onet.pl",
    "seznam.cz", "centrum.cz", "sapo.pt",
})

_GENERIC_ROLE_PREFIXES = frozenset({
    "info", "contact", "hello", "bonjour", "salut", "hola", "ola", "olá",
    "ciao", "kontakt", "biuro", "ufficio", "studio", "clinic", "clinique",
    "booking", "bookings", "reservas", "reservations", "reservation",
    "reception", "recepcion", "recepcja", "office", "admin", "team",
    "salon", "restaurant", "ristorante", "restaurante", "hotel", "gym",
    "ventas", "vendas", "comm", "enquiries", "inquiries", "mail", "support",
})

_UK_CORP_RE = re.compile(r"\b(?:ltd\.?|limited|llp|plc)\b", re.IGNORECASE)
_EU_CORP_RE = re.compile(
    r"\b(?:sarl|sas|sasu|eurl|sa|sl|s\.l\.|srl|s\.r\.l\.|spa|s\.p\.a\.|"
    r"lda|sp\.?\s*z\s*o\.?o\.?|s\.r\.o\.|a\.s\.|bv|nv|sprl|gmbh|ug|ltd|limited|llc|inc)\b",
    re.IGNORECASE,
)
_INDIVIDUAL_TITLE_RE = re.compile(r"^(?:dr\.?|mr\.?|mrs\.?|ms\.?|herr|frau|m\.|mme|sr\.?|sra\.?|pan|pani)\s+", re.IGNORECASE)


def detect_country_and_language(
    address: str = "",
    location: str = "",
    website: str = "",
    phone: str = "",
    email: str = "",
) -> Tuple[str, str]:
    """Detect ISO country code and language code from address/location, website TLD, email TLD, or phone prefix."""
    loc_text = f" {address or ''} {location or ''} ".lower()
    country = ""

    # 1. Explicit location / address cue
    for cue, code in _LOCATION_COUNTRY_CUES:
        if cue in loc_text:
            country = code
            break

    # 2. Website or email TLD
    if not country:
        for host_src in (website, email):
            raw = re.sub(r"^https?://", "", (host_src or "").strip().lower())
            host = raw.split("@")[-1].split("/")[0].split("?")[0].split(":")[0]
            if not host:
                continue
            for tld, code in _TLD_TO_COUNTRY:
                if host.endswith(tld):
                    country = code
                    break
            if country:
                break

    # 3. Phone E.164 prefix
    if not country:
        p_clean = re.sub(r"[\s\-().]", "", phone or "")
        if p_clean.startswith("00"):
            p_clean = "+" + p_clean[2:]
        for pref, code in _PHONE_PREFIX_TO_COUNTRY:
            if p_clean.startswith(pref):
                country = code
                break

    if not country:
        country = "UNKNOWN"

    # Language refinement (Belgium Flemish vs French)
    lang = COUNTRY_LANGUAGE_DEFAULTS.get(country, "en")
    if country == "BE" and any(fc in loc_text for fc in _FLEMISH_CITIES):
        lang = "nl"

    return country, lang


def _looks_like_sole_trader(business_name: str, email_local: str) -> bool:
    name = (business_name or "").strip()
    if _EU_CORP_RE.search(name):
        return False
    if _INDIVIDUAL_TITLE_RE.match(name):
        return True
    # Personal firstname.lastname local-part at freemail
    if re.match(r"^[a-z]{2,16}[._-][a-z]{2,16}\d*$", email_local or ""):
        return True
    return False


def can_cold_email(lead: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Technical compliance safeguard before ANY automated cold email (NOT legal advice).

    Rules:
    - DE, AT, NL (EXCLUDED_EMAIL_COUNTRIES): BLOCK automated email -> MANUAL_ONLY.
    - UK: allow ONLY if business looks like a limited company (Ltd/Limited/LLP/PLC or Companies House signal).
    - FR, ES, PT, PL, CZ, IT, BE, IE: allow B2B outreach to professional domain addresses or clear generic business role addresses;
      block personal-looking free-mail addresses for sole traders/individuals.
    """
    if int(lead.get("do_not_contact") or 0) == 1 or lead.get("status") == "NOT_INTERESTED":
        return False, "BLOCKED_DNC: Lead is marked do_not_contact"

    country = (lead.get("country") or "").strip().upper()
    if not country or country == "UNKNOWN":
        country, _ = detect_country_and_language(
            address=lead.get("address", ""),
            location=lead.get("location", ""),
            website=lead.get("website", ""),
            phone=lead.get("phone", ""),
            email=lead.get("email", ""),
        )

    excluded = {
        c.strip().upper()
        for c in (settings.EXCLUDED_EMAIL_COUNTRIES or "DE,AT,NL").split(",")
        if c.strip()
    }
    if country in excluded:
        return False, f"MANUAL_ONLY: Prior consent required in {country}; routed to manual WhatsApp/call queue"

    allowed_targets = {
        c.strip().upper()
        for c in (settings.TARGET_COUNTRIES or "FR,ES,PT,PL,CZ,IT,BE,IE,UK").split(",")
        if c.strip()
    }
    if country != "UNKNOWN" and country not in allowed_targets:
        return False, f"BLOCKED_NON_TARGET_COUNTRY: {country} is outside TARGET_COUNTRIES ({','.join(sorted(allowed_targets))})"

    email_addr = (lead.get("email") or "").strip().lower()
    if not email_addr or "@" not in email_addr:
        return False, "MANUAL_ONLY: No valid email address"

    local_part, domain = email_addr.split("@", 1)
    bname = (lead.get("business_name") or "").strip()
    audit_report = lead.get("audit_report") or {}
    if isinstance(audit_report, str):
        audit_report = {}

    if country == "UK":
        has_ch_signal = bool(audit_report.get("companies_house_number") or audit_report.get("is_limited_company"))
        if not (_UK_CORP_RE.search(bname) or has_ch_signal):
            return False, "BLOCKED_UK_SOLE_TRADER: UK outreach restricted to Ltd/Limited/LLP/PLC companies"

    is_freemail = domain in _FREEMAIL_PROVIDERS
    if is_freemail:
        base_local = re.split(r"[.+_-]", local_part)[0]
        is_generic_role = local_part in _GENERIC_ROLE_PREFIXES or base_local in _GENERIC_ROLE_PREFIXES
        if not is_generic_role or _looks_like_sole_trader(bname, local_part):
            return False, f"BLOCKED_PERSONAL_FREEMAIL: Personal/sole-trader freemail ({domain}) blocked for B2B compliance"

    return True, f"ALLOWED_B2B ({country})"
