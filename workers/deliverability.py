"""
Deliverability, Warm-Up Ramp, Local Send Windows, SMTP Retry Classification,
Multi-Mailbox Rotation, and DNS (SPF / DKIM / DMARC) Preflight Checks.
"""

from datetime import datetime, time as dt_time, timedelta, timezone
import re
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import dns.resolver

from workers.compliance import COUNTRY_TIMEZONES

# Hard single-mailbox safety ceiling per day (Step 7a)
HARD_MAX_EMAILS_PER_MAILBOX = 40

# First 14 days warm-up caps: 5, 10, 10, 15, 15, 15, 20, 20, 20, 25... (Step 7b)
WARMUP_SCHEDULE: Tuple[int, ...] = (5, 10, 10, 15, 15, 15, 20, 20, 20, 25, 25, 25, 25, 25)

COMMON_DKIM_SELECTORS: Tuple[str, ...] = (
    "google",
    "selector1",
    "selector2",
    "zoho",
    "default",
    "mail",
    "dkim",
    "k1",
)


def get_warmup_daily_cap(
    start_date_str: str,
    configured_limit: int = 25,
    now_dt: Optional[datetime] = None,
    hard_max: int = HARD_MAX_EMAILS_PER_MAILBOX,
) -> Tuple[int, int]:
    """
    Compute (effective_daily_cap, warmup_day_1based).
    Days 1..14 follow WARMUP_SCHEDULE capped by min(configured_limit, hard_max).
    Day 15+ uses min(configured_limit, hard_max).
    """
    safe_configured = min(max(1, int(configured_limit or 25)), max(1, int(hard_max or HARD_MAX_EMAILS_PER_MAILBOX)))
    today = (now_dt or datetime.now()).date()

    if not (start_date_str or "").strip():
        return min(WARMUP_SCHEDULE[0], safe_configured), 1

    try:
        start_d = datetime.strptime(start_date_str.strip()[:10], "%Y-%m-%d").date()
    except ValueError:
        return min(WARMUP_SCHEDULE[0], safe_configured), 1

    day_idx = max(0, (today - start_d).days)
    day_num = day_idx + 1
    if day_idx < len(WARMUP_SCHEDULE):
        return min(WARMUP_SCHEDULE[day_idx], safe_configured), day_num
    return safe_configured, day_num


_FALLBACK_OFFSETS_WINTER = {
    "Europe/London": 0,
    "Europe/Dublin": 0,
    "Europe/Lisbon": 0,
    "Europe/Paris": 1,
    "Europe/Madrid": 1,
    "Europe/Warsaw": 1,
    "Europe/Prague": 1,
    "Europe/Rome": 1,
    "Europe/Brussels": 1,
    "Europe/Berlin": 1,
    "Europe/Vienna": 1,
    "Europe/Amsterdam": 1,
}


def _eu_fallback_tz(tz_name: str, ref_utc: datetime) -> timezone:
    """Pure-Python EU/UK DST fallback if OS tzdata package is absent on Windows."""
    base_std = _FALLBACK_OFFSETS_WINTER.get(tz_name, 1)
    # Approximate EU summer DST: last Sunday of March .. last Sunday of October
    yr = ref_utc.year
    mar31 = datetime(yr, 3, 31, 1, 0, tzinfo=timezone.utc)
    dst_start = mar31 - timedelta(days=(mar31.weekday() + 1) % 7)
    oct31 = datetime(yr, 10, 31, 1, 0, tzinfo=timezone.utc)
    dst_end = oct31 - timedelta(days=(oct31.weekday() + 1) % 7)
    utc_ref = ref_utc if ref_utc.tzinfo else ref_utc.replace(tzinfo=timezone.utc)
    is_dst = dst_start <= utc_ref.astimezone(timezone.utc) < dst_end
    return timezone(timedelta(hours=base_std + (1 if is_dst else 0)))


def is_within_local_send_window(
    country: str = "",
    now_dt: Optional[datetime] = None,
) -> Tuple[bool, str]:
    """
    Enforce Mon-Fri local business send windows in the recipient's timezone:
    09:30-12:00 and 14:00-16:30.
    """
    tz_name = COUNTRY_TIMEZONES.get((country or "").strip().upper(), "Europe/Paris")
    ref_utc = now_dt or datetime.now(timezone.utc)
    try:
        tz = ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        tz = _eu_fallback_tz(tz_name, ref_utc)

    if now_dt is None:
        local_dt = datetime.now(timezone.utc).astimezone(tz)
    elif now_dt.tzinfo is not None:
        local_dt = now_dt.astimezone(tz)
    else:
        # Assume naive now_dt is UTC (matching UTC-standardized server scheduling)
        local_dt = now_dt.replace(tzinfo=timezone.utc).astimezone(tz)

    if local_dt.weekday() >= 5:
        return False, f"OUTSIDE_SEND_WINDOW ({tz_name} {local_dt.strftime('%a %H:%M')}: weekend)"

    t = local_dt.time()
    morning_ok = dt_time(9, 30) <= t < dt_time(12, 0)
    afternoon_ok = dt_time(14, 0) <= t < dt_time(16, 30)
    if morning_ok or afternoon_ok:
        return True, f"OK ({tz_name} {local_dt.strftime('%a %H:%M')})"

    return False, f"OUTSIDE_SEND_WINDOW ({tz_name} {local_dt.strftime('%a %H:%M')})"


def is_permanent_smtp_error(error_text: str) -> bool:
    """Return True for permanent 5xx SMTP failures that must NEVER be retried."""
    low = (error_text or "").lower()
    if not low:
        return False
    if re.search(r"(?:^|[\s(:])5[0-5]\d(?:$|[\s).,:])", low):
        return True
    if any(
        cue in low
        for cue in (
            "5.1.1",
            "5.1.0",
            "5.7.1",
            "smtprecipientsrefused",
            "smtpdataerror: (5",
            "user unknown",
            "address not found",
            "does not exist",
            "no such user",
            "mailbox unavailable",
            "invalid recipient",
            "authentication failed",
            "username and password not accepted",
        )
    ):
        return True
    return False


def is_spam_block_smtp_error(error_text: str) -> bool:
    """Return True if an SMTP error indicates 550/554 spam rejection or blocklist."""
    low = (error_text or "").lower()
    if not low:
        return False
    has_550_554 = bool(re.search(r"\b55[04]\b", low))
    block_cues = (
        "spam",
        "blocked",
        "blocklist",
        "blacklist",
        "spamhaus",
        "reputation",
        "policy rejection",
        "rejected",
        "unsolicited",
        "denied",
    )
    if has_550_554 and any(cue in low for cue in block_cues):
        return True
    if any(k in low for k in ("550 5.7.", "554 5.7.", "listed on", "spamhaus", "blocked due to spam")):
        return True
    return False


def select_smtp_account(
    accounts: List[Dict[str, Any]],
    counts_by_sender: Dict[str, int],
    rotation_cursor: int,
    fallback_limit: int = 25,
    default_warmup_start: str = "",
    now_dt: Optional[datetime] = None,
) -> Tuple[Optional[Dict[str, Any]], int, str]:
    """
    Round-robin select an SMTP mailbox below its warm-up / daily cap.
    Returns (selected_account_dict_with_cap, next_rotation_cursor, reason).
    """
    if not accounts:
        return None, rotation_cursor, "NO_SMTP_ACCOUNTS_CONFIGURED"

    n = len(accounts)
    start_idx = rotation_cursor % n
    for offset in range(n):
        idx = (start_idx + offset) % n
        acct = dict(accounts[idx])
        sender_key = (acct.get("email") or acct.get("user") or "").strip().lower()
        acct_limit = min(
            int(acct.get("daily_cap") or fallback_limit or 25),
            HARD_MAX_EMAILS_PER_MAILBOX,
        )
        warmup_start = (acct.get("warmup_start_date") or default_warmup_start or "").strip()
        effective_cap, warmup_day = get_warmup_daily_cap(
            warmup_start,
            configured_limit=acct_limit,
            now_dt=now_dt,
            hard_max=HARD_MAX_EMAILS_PER_MAILBOX,
        )
        sent_today = int(counts_by_sender.get(sender_key, 0))
        if sent_today < effective_cap:
            acct["effective_daily_cap"] = effective_cap
            acct["warmup_day"] = warmup_day
            acct["sent_today"] = sent_today
            return acct, (idx + 1) % n, "OK"

    return None, rotation_cursor, "ALL_MAILBOXES_AT_DAILY_CAP"


def _query_txt_records(name: str, timeout: float = 3.0) -> List[str]:
    resolver = dns.resolver.Resolver()
    resolver.timeout = timeout
    resolver.lifetime = timeout
    try:
        answers = resolver.resolve(name, "TXT")
        out: List[str] = []
        for rdata in answers:
            txt = "".join(
                part.decode("utf-8", errors="ignore") if isinstance(part, bytes) else str(part)
                for part in getattr(rdata, "strings", [str(rdata)])
            )
            out.append(txt)
        return out
    except Exception:
        return []


def check_dns_auth_records(domain: str, dkim_selector: str = "") -> Dict[str, Any]:
    """
    Verify SPF, DKIM selector presence, and DMARC DNS TXT records for `domain`.
    """
    clean_domain = (domain or "").strip().lower()
    if "@" in clean_domain:
        clean_domain = clean_domain.split("@")[-1].strip()

    if not clean_domain or "." not in clean_domain:
        return {
            "domain": clean_domain,
            "spf_ok": False,
            "spf_record": "",
            "dkim_ok": False,
            "dkim_selector": "",
            "dmarc_ok": False,
            "dmarc_record": "",
        }

    # 1. SPF
    root_txts = _query_txt_records(clean_domain)
    spf_records = [r for r in root_txts if "v=spf1" in r.lower()]
    spf_ok = bool(spf_records)

    # 2. DMARC
    dmarc_txts = _query_txt_records(f"_dmarc.{clean_domain}")
    dmarc_records = [r for r in dmarc_txts if "v=dmarc1" in r.lower()]
    dmarc_ok = bool(dmarc_records)

    # 3. DKIM selectors
    selectors_to_try: List[str] = []
    if (dkim_selector or "").strip():
        selectors_to_try.append(dkim_selector.strip())
    for sel in COMMON_DKIM_SELECTORS:
        if sel not in selectors_to_try:
            selectors_to_try.append(sel)

    found_selector = ""
    dkim_record = ""
    for sel in selectors_to_try:
        dkim_txts = _query_txt_records(f"{sel}._domainkey.{clean_domain}")
        matching = [r for r in dkim_txts if "v=dkim1" in r.lower() or "p=" in r.lower()]
        if matching:
            found_selector = sel
            dkim_record = matching[0]
            break

    return {
        "domain": clean_domain,
        "spf_ok": spf_ok,
        "spf_record": spf_records[0] if spf_records else "",
        "dkim_ok": bool(found_selector),
        "dkim_selector": found_selector,
        "dkim_record": dkim_record[:120] if dkim_record else "",
        "dmarc_ok": dmarc_ok,
        "dmarc_record": dmarc_records[0] if dmarc_records else "",
    }
