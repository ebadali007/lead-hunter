"""
100% Authentic Google Maps Scraper (Playwright) — NO mock / dummy / random data.

Flow:
  1. Open real Google Maps (https://www.google.com/maps), type "<category> in <city>" in the search box.
  2. Scroll the left results sidebar and COLLECT every listing link first (no clicking => no stale panel data).
  3. Open EACH listing's own URL directly and wait for its detail panel, then extract:
     Business Name, Category, Exact Address, Phone, Website, Google Maps URL, Rating, Reviews Count.
  4. If the business has NO website, save a screenshot of its Google Maps listing.
  5. Stream each real lead to the orchestrator (website visit, email scraping, screenshots and
     AI audit happen next in workers/website_auditor.py).

If Google shows a "verify you are human" / CAPTCHA page, scraping STOPS and is reported in the
logs. The system never tries to bypass it.
"""

import asyncio
import hashlib
import random
import re
from typing import Any, Awaitable, Callable, Dict, List, Optional, Set
from urllib.parse import parse_qs, quote_plus, unquote_plus, urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    async_playwright = None
    PLAYWRIGHT_AVAILABLE = False

from config import settings
from database import db
from workers.lead_scoring import (
    DISPOSABLE_EMAIL_DOMAINS,
    REJECTED_EMAIL_DOMAINS,
    REJECTED_EMAIL_PREFIXES,
    extract_domain,
    is_chain_hospital_gov_brand,
    is_social_or_directory_url,
    score_email_candidate,
    validate_recipient_email,
)


DESKTOP_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
MOBILE_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
)

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
IGNORED_EMAIL_DOMAINS = {
    "example.com", "domain.com", "email.com", "yoursite.com", "yourdomain.com", "sentry.io",
    "sentry.wixpress.com", "wixpress.com", "wix.com", "squarespace.com", "wordpress.org",
    "w3.org", "schema.org", "googleapis.com", "googleusercontent.com", "google.com",
    "yelp.com", "tripadvisor.com", "facebook.com", "instagram.com", "sentry-next.wixpress.com",
    "scrap.io", "bytescraper.com", "spherescout.io", "bizinzip.com", "yellowpages.com",
    "groupon.com", "bbb.org", "foursquare.com", "mapquest.com", "superpages.com",
    "dnb.com", "zoominfo.com", "crunchbase.com",
}
IGNORED_EMAIL_PREFIXES = (
    "noreply", "no-reply", "donotreply", "user@", "name@", "email@", "your@",
    "accessibility@", "donations@", "legal@", "privacy@", "billing@", "press@",
    "jobs@", "careers@", "recruiting@", "abuse@", "postmaster@", "webmaster@",
    "compliance@", "investors@",
)
IGNORED_EMAIL_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js", ".woff", ".woff2", ".ttf")

# Big corporate franchises & national chains (skip so 100% effort targets independent decision-makers)
CORPORATE_CHAIN_BLOCKLIST = (
    "24 hour fitness", "orangetheory", "planet fitness", "equinox", "la fitness", "gold's gym",
    "mcdonald", "starbucks", "subway", "domino's", "pizza hut", "kfc", "burger king",
    "tim hortons", "dunkin'", "wendy's", "chipotle", "panera bread", "taco bell",
    "gordon ramsay", "the ivy ", "turtle bay", "thai express", "joey ", "cactus club",
    "earls kitchen", "moxies", "the keg", "oliver & bonacini", "hilton", "marriott",
    "hyatt", "sheraton", "four seasons", "walmart", "target", "costco", "cvs", "walgreens",
    "sephora", "ulta beauty", "supercuts", "great clips", "roto-rooter", "servpro",
    "mister sparky", "one hour heating", "sassoon", "trevor sorbie", "toni&guy",
)

CAPTCHA_MARKERS = ("unusual traffic", "/sorry/", "recaptcha", "not a robot")


def is_corporate_chain(business_name: str, website: str = "") -> bool:
    return is_chain_hospital_gov_brand(business_name, website)


INSTAGRAM_HANDLE_REGEX = re.compile(
    r"https?://(?:www\.)?instagram\.com/([A-Za-z0-9._]{2,30})(?:/|\?|\"|'|\s|<|$)",
    re.IGNORECASE,
)
INSTAGRAM_RESERVED_PATHS = {
    "p", "reel", "reels", "explore", "stories", "accounts", "about", "legal",
    "developer", "directory", "tv", "direct", "sharer", "share", "intent",
    "privacy", "terms", "help", "press", "api", "oauth", "web", "static",
    "graphql", "embed", "badges", "download", "lite", "instagram",
    # Website builders, templates & third-party platforms (NEVER real client IDs)
    "wix", "squarespace", "shopify", "wordpress", "wordpressdotcom", "godaddy",
    "weebly", "webflow", "framer", "elementor", "canva", "toasttab", "opentable",
    "resy", "ubereats", "doordash", "grubhub", "deliveroo", "justeat", "yelp",
    "tripadvisor", "google", "meta", "facebook", "tiktok", "youtube", "linkedin",
    "twitter", "pinterest", "linktree", "fresha", "booksy", "mindbody", "vagaro",
    "zocdoc", "houzz", "angi", "homeadvisor", "trustpilot", "checkatrade", "yell",
    "square", "squareup", "stripe", "mailchimp", "hubspot", "calendly", "acuityscheduling",
    "envato", "themeforest", "colorlib", "bootstrap", "tailwind",
}


def normalize_instagram_url(raw_url_or_handle: str) -> str:
    """Validate and normalize an Instagram profile URL to https://www.instagram.com/<handle>/."""
    if not raw_url_or_handle:
        return ""
    s = raw_url_or_handle.strip()
    m = INSTAGRAM_HANDLE_REGEX.search(s)
    handle = m.group(1) if m else s.lstrip("@").strip("/")
    handle = handle.split("?")[0].split("#")[0].strip("./")
    if not handle or len(handle) < 2 or len(handle) > 30:
        return ""
    if handle.lower() in INSTAGRAM_RESERVED_PATHS:
        return ""
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._]{0,28}[A-Za-z0-9]$", handle):
        return ""
    return f"https://www.instagram.com/{handle}/"


def extract_instagram_handle(ig_url: str) -> str:
    """Return clean @username from a normalized Instagram URL."""
    norm = normalize_instagram_url(ig_url)
    if not norm:
        return ""
    return "@" + norm.rstrip("/").split("/")[-1]


def extract_social_from_soup(soup: BeautifulSoup, base_url: str, raw_html: str = "") -> Dict[str, str]:
    """Extract clean Instagram profile (anchors + JSON-LD sameAs + raw HTML regex), Facebook page & Contact Form URL."""
    instagram_url = ""
    facebook_url = ""
    contact_form_url = ""
    base_domain = urlparse(base_url).netloc.lower()

    for a_tag in soup.find_all("a", href=True):
        href = (a_tag.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:", "tel:", "mailto:")):
            continue
        low = href.lower()

        if not instagram_url and "instagram.com/" in low:
            norm = normalize_instagram_url(href)
            if norm:
                instagram_url = norm

        if not facebook_url and ("facebook.com/" in low or "fb.com/" in low):
            if not any(skip in low for skip in ("sharer", "share.php", "/tr?", "plugins/", "events/", "groups/")):
                facebook_url = href.split("?")[0].rstrip("/")

        if not contact_form_url and (href.startswith("/") or base_domain in low):
            if any(k in low for k in ("contact", "get-in-touch", "book", "appointment", "quote", "inquir", "reach-us")):
                if not low.endswith(IGNORED_EMAIL_EXTENSIONS):
                    contact_form_url = urljoin(base_url, href)

    # Fallback: scan raw HTML / JSON-LD sameAs scripts for Instagram URLs hidden in JS/schema
    if not instagram_url and raw_html:
        for match in INSTAGRAM_HANDLE_REGEX.finditer(raw_html):
            norm = normalize_instagram_url(match.group(0))
            if norm:
                instagram_url = norm
                break

    return {
        "instagram_url": instagram_url,
        "facebook_url": facebook_url,
        "contact_form_url": contact_form_url,
    }


def make_slug(name: str, suffix: str = "") -> str:
    """File-system safe slug used for screenshots/<business_name>.png."""
    base = re.sub(r"[^a-z0-9]+", "_", (name or "business").lower()).strip("_")[:60] or "business"
    return f"{base}_{suffix}" if suffix else base


def _email_quality_score(email_address: str) -> int:
    """
    Score emails to prioritize direct decision-makers over generic gatekeepers:
    - Score 30: Direct Owner / Founder / Executive / Personal named emails
    - Score 20: Booking / Reservations / Direct customer inquiries
    - Score 10: Generic gatekeepers (info@, contact@, admin@)
    """
    prefix = email_address.split("@")[0].lower()
    if any(h in prefix for h in ("owner", "founder", "manager", "director", "gm", "ceo", "president", "doctor", "dr.")):
        return 30
    if prefix in ("hello", "hi", "hey"):
        return 28
    # Single human names like john@, sarah@, alex@
    if re.match(r"^[a-z]{3,15}$", prefix) and prefix not in ("info", "admin", "office", "mail", "sales", "press", "help", "desk"):
        return 25
    if any(b in prefix for b in ("booking", "reservation", "appointments", "orders", "events")):
        return 20
    if prefix in ("info", "contact", "office", "admin", "support", "inquiries", "mail"):
        return 10
    return 15


def clean_emails(raw_emails: Set[str], business_domain: str = "", check_mx: bool = False) -> List[str]:
    """Validate syntax, reject placeholder/disposable emails, optionally check MX, and rank owner/info first."""
    valid: List[str] = []
    for em in raw_emails:
        raw = unquote_plus(em or "")
        raw = raw.replace("\\u003a", ":").replace("\\u003e", "").replace("&#58;", ":")
        e = raw.strip().lower().strip(".,;:()<>[]\"'")
        if e.startswith("mailto:"):
            e = e[7:]
        elif e.startswith("mailto") and "@" in e:
            after_mailto = e[6:]
            if any(
                after_mailto.startswith(p)
                for p in (
                    "contact@", "info@", "bonjour@", "hello@", "hola@", "ciao@",
                    "salut@", "sales@", "office@", "admin@", "booking@", "reservation@",
                    "reservations@", "support@", "mail@", "direction@", "team@", "owner@",
                )
            ):
                e = after_mailto
        e = e.split("?")[0]
        if len(e) < 6 or len(e) > 100 or e.count("@") != 1:
            continue
        if re.search(r"\d{3,}x\d{3,}", e):
            continue
        ok, _ = validate_recipient_email(e, check_mx=check_mx)
        if not ok:
            continue
        if e not in valid:
            valid.append(e)

    valid.sort(key=lambda addr: score_email_candidate(addr, business_domain=business_domain), reverse=True)
    return valid


def decode_cloudflare_email(encoded_hex: str) -> str:
    """Decode emails hidden by Cloudflare email protection (data-cfemail)."""
    try:
        key = int(encoded_hex[:2], 16)
        return "".join(chr(int(encoded_hex[i:i + 2], 16) ^ key) for i in range(2, len(encoded_hex), 2))
    except Exception:
        return ""


def canonical_place_url(href: str) -> str:
    """Strip tracking query params so the same listing always has the same URL (duplicate check)."""
    if not href:
        return ""
    href = href.split("?")[0]
    if href.startswith("/"):
        href = "https://www.google.com" + href
    return href


async def launch_browser(playwright, headless: bool = True):
    """Launch Playwright bundled Chromium first, then Edge, then Chrome, verifying new_context() works."""
    launch_args = ["--disable-blink-features=AutomationControlled", "--no-sandbox", "--disable-dev-shm-usage"]
    last_error: Optional[Exception] = None
    for channel in (None, "msedge", "chrome"):
        browser = None
        try:
            if channel:
                browser = await playwright.chromium.launch(channel=channel, headless=headless, args=launch_args)
            else:
                browser = await playwright.chromium.launch(headless=headless, args=launch_args)
            probe = await browser.new_context()
            await probe.close()
            return browser
        except Exception as exc:
            last_error = exc
            if browser is not None:
                try:
                    await browser.close()
                except Exception:
                    pass
            continue
    raise RuntimeError(f"Could not launch Chromium/Edge/Chrome: {last_error}")


class GoogleMapsScraper:
    def __init__(self):
        self.last_error: str = ""

    # ------------------------------------------------------------------
    # Lightweight HTTP email crawler (backup for the Playwright crawler)
    # ------------------------------------------------------------------
    async def extract_contact_channels(self, website_url: str) -> Dict[str, str]:
        """
        Deep omnichannel discovery crawler (single-pass HTTP, 0 extra LLM cost):
        - Extracts best decision-maker email
        - Extracts Instagram profile URL, Facebook page URL, and Website Contact Form URL
        """
        result = {"email": "", "instagram_url": "", "facebook_url": "", "contact_form_url": ""}
        if not website_url:
            return result
        url = website_url.strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        if is_social_or_directory_url(url):
            low_u = url.lower()
            if "instagram.com/" in low_u:
                result["instagram_url"] = normalize_instagram_url(url)
            elif "facebook.com/" in low_u or "fb.com/" in low_u:
                result["facebook_url"] = url.split("?")[0].rstrip("/")
            return result

        domain = urlparse(url).netloc.lower()
        if any(bad in domain for bad in IGNORED_EMAIL_DOMAINS):
            return result

        found: Set[str] = set()
        pages: List[str] = [url]
        discovered_paths: Set[str] = set()

        headers = {
            "User-Agent": DESKTOP_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

        standard_candidate_paths = (
            "/contact", "/contact-us", "/contactus", "/get-in-touch",
            "/about", "/about-us", "/team", "/our-team", "/our-story",
            "/pages/contact", "/pages/contact-us",
        )

        async with httpx.AsyncClient(timeout=14.0, follow_redirects=True, verify=False, headers=headers) as client:
            # 1. Fetch homepage first
            try:
                resp = await client.get(url)
                if resp.status_code == 200 and resp.text:
                    found.update(EMAIL_REGEX.findall(resp.text))
                    soup = BeautifulSoup(resp.text, "html.parser")
                    socials = extract_social_from_soup(soup, url, resp.text)
                    for k, v in socials.items():
                        if v and not result[k]:
                            result[k] = v
                    for a_tag in soup.find_all("a", href=True):
                        href = a_tag["href"].strip()
                        if href.lower().startswith("mailto:"):
                            found.add(href[7:])
                        elif href.startswith("/") or domain in href:
                            lower_href = href.lower()
                            if any(k in lower_href for k in ("contact", "about", "team", "story", "reach")):
                                full_link = urljoin(url, href)
                                if full_link not in pages:
                                    discovered_paths.add(full_link)

                    for tag in soup.select("[data-cfemail]"):
                        found.add(decode_cloudflare_email(tag.get("data-cfemail", "")))
            except Exception:
                pass

            # 2. Add standard paths & discovered internal links
            for std_path in standard_candidate_paths:
                pages.append(urljoin(url, std_path))
            for disc in list(discovered_paths)[:4]:
                if disc not in pages:
                    pages.append(disc)

            seen_urls = set()
            crawl_queue = []
            for p in pages:
                if p not in seen_urls:
                    seen_urls.add(p)
                    crawl_queue.append(p)

            for page_url in crawl_queue[1:7]:
                try:
                    resp = await client.get(page_url)
                    if resp.status_code != 200 or not resp.text:
                        continue
                    if not result["contact_form_url"] and any(k in page_url.lower() for k in ("contact", "touch")):
                        result["contact_form_url"] = str(resp.url)
                    found.update(EMAIL_REGEX.findall(resp.text))
                    soup = BeautifulSoup(resp.text, "html.parser")
                    socials = extract_social_from_soup(soup, page_url, resp.text)
                    for k, v in socials.items():
                        if v and not result[k]:
                            result[k] = v
                    for a_tag in soup.find_all("a", href=True):
                        if a_tag["href"].lower().startswith("mailto:"):
                            found.add(a_tag["href"][7:])
                    for tag in soup.select("[data-cfemail]"):
                        found.add(decode_cloudflare_email(tag.get("data-cfemail", "")))

                    cleaned = clean_emails(found, business_domain=extract_domain(url), check_mx=True)
                    if cleaned and score_email_candidate(cleaned[0], business_domain=extract_domain(url)) >= 25 and result["instagram_url"]:
                        result["email"] = cleaned[0]
                        return result
                except Exception:
                    continue

        cleaned = clean_emails(found, business_domain=extract_domain(url), check_mx=True)
        result["email"] = cleaned[0] if cleaned else ""
        return result

    async def extract_email_from_website(self, website_url: str) -> str:
        """Backward-compatible wrapper returning best decision-maker email."""
        channels = await self.extract_contact_channels(website_url)
        return channels.get("email", "")

    async def discover_instagram_by_search(self, business_name: str, location: str = "") -> str:
        """
        Multi-engine search-based REAL Instagram handle discovery (Bing + DuckDuckGo)
        with strict business-name token verification to reject generic or unrelated accounts.
        """
        bname = (business_name or "").strip()
        if not bname:
            return ""
        city = (location or "").split(",")[0].strip()
        stop_words = {
            "the", "and", "ltd", "llc", "inc", "pty", "co", "of", "in", "at", "by", "for",
            "restaurant", "cafe", "salon", "clinic", "dental", "plumbing", "auto", "repair",
            "services", "group", "center", "centre", "studio", "shop", "bar", "pub",
        }
        all_tokens = [w for w in re.findall(r"[a-z0-9]{3,}", bname.lower()) if w not in stop_words]
        if not all_tokens:
            all_tokens = re.findall(r"[a-z0-9]{3,}", bname.lower())
        name_tokens = all_tokens[:4]
        if not name_tokens:
            return ""

        query = f'site:instagram.com "{bname}" {city}'.strip()
        headers = {
            "User-Agent": DESKTOP_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

        def _pick_verified_ig(soup: BeautifulSoup, selectors: str) -> str:
            for a_tag in soup.select(selectors):
                href = unquote_plus(a_tag.get("href", "") or "")
                text_ctx = (a_tag.get_text(" ", strip=True) or "").lower()
                if "instagram.com/" not in href.lower():
                    continue
                norm = normalize_instagram_url(href)
                if not norm:
                    continue
                handle_low = norm.rstrip("/").split("/")[-1].lower()
                if any(tok in handle_low for tok in name_tokens[:2]):
                    return norm
                if sum(1 for tok in name_tokens[:3] if tok in text_ctx) >= min(2, len(name_tokens)):
                    return norm
            return ""

        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True, headers=headers) as client:
            # 1. Try Bing HTML search first (higher rate tolerance than DDG)
            try:
                r_bing = await client.get("https://www.bing.com/search", params={"q": query})
                if r_bing.status_code == 200 and r_bing.text:
                    found = _pick_verified_ig(BeautifulSoup(r_bing.text, "html.parser"), "li.b_algo h2 a, li.b_algo a")
                    if found:
                        return found
            except Exception:
                pass

            # 2. Fallback to DuckDuckGo HTML search
            try:
                r_ddg = await client.post("https://html.duckduckgo.com/html/", data={"q": query})
                if r_ddg.status_code == 200 and r_ddg.text:
                    found = _pick_verified_ig(BeautifulSoup(r_ddg.text, "html.parser"), "a.result__a, a.result__url")
                    if found:
                        return found
            except Exception:
                pass

        return ""

    async def find_real_instagram_id(self, business_name: str, website: str = "", location: str = "") -> Dict[str, str]:
        """
        Unified 3-layer REAL Instagram ID finder:
        1. Website HTML + JSON-LD + /contact + /about crawl (also returns email/fb/form)
        2. Multi-engine search fallback (Bing + DuckDuckGo) with strict brand-name check
        """
        channels = {"email": "", "instagram_url": "", "facebook_url": "", "contact_form_url": ""}
        if website:
            try:
                channels = await self.extract_contact_channels(website)
            except Exception:
                pass
        if not channels.get("instagram_url"):
            try:
                channels["instagram_url"] = await self.discover_instagram_by_search(business_name, location)
            except Exception:
                pass
        return channels

    # ------------------------------------------------------------------
    # Google Maps helpers
    # ------------------------------------------------------------------
    @staticmethod
    async def _is_captcha_page(page) -> bool:
        try:
            if "/sorry/" in (page.url or ""):
                return True
            body_text = (await page.inner_text("body", timeout=3000)).lower()
            return any(marker in body_text for marker in CAPTCHA_MARKERS)
        except Exception:
            return False

    @staticmethod
    async def _handle_cookie_consent(page):
        """Accept Google's cookie-consent screen (shown in some regions). This is not a CAPTCHA."""
        try:
            if "consent.google" in (page.url or ""):
                btn = page.locator('button:has-text("Accept all"), button:has-text("Reject all")').first
                if await btn.count() > 0:
                    await btn.click(timeout=5000)
                    await page.wait_for_load_state("domcontentloaded", timeout=15000)
                    await asyncio.sleep(2)
        except Exception:
            pass

    async def _open_search(self, page, search_query: str) -> bool:
        """Open real Google Maps and search for the query. Returns False if blocked."""
        await page.goto("https://www.google.com/maps?hl=en", wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(random.uniform(2.5, 4.0))
        await self._handle_cookie_consent(page)

        if await self._is_captcha_page(page):
            return False

        typed = False
        try:
            search_box = page.locator("input#searchboxinput, input[name='q']").first
            await search_box.wait_for(state="visible", timeout=15000)
            await search_box.click()
            await search_box.fill("")
            await search_box.type(search_query, delay=random.randint(45, 95))
            await asyncio.sleep(random.uniform(0.6, 1.2))
            await search_box.press("Enter")
            typed = True
        except Exception as exc:
            db.log_activity("WARN", "SCRAPER", f"Search box not ready ({exc}). Opening the Maps search URL directly...")

        if not typed:
            maps_url = f"https://www.google.com/maps/search/{quote_plus(search_query)}?hl=en"
            await page.goto(maps_url, wait_until="domcontentloaded", timeout=60000)

        await asyncio.sleep(random.uniform(3.0, 4.5))
        await self._handle_cookie_consent(page)
        return not await self._is_captcha_page(page)

    async def _collect_listing_links(self, page, wanted: int) -> List[Dict[str, str]]:
        """Scroll the left results sidebar and collect unique listing URLs + card labels."""
        listings: List[Dict[str, str]] = []
        seen: Set[str] = set()

        # A query can open a single place directly instead of a results list
        try:
            await page.wait_for_selector('div[role="feed"], h1.DUwDvf', timeout=25000)
        except Exception:
            db.log_activity("WARN", "SCRAPER", "Google Maps results did not load within 25s.")
            return listings

        if await page.locator('div[role="feed"]').count() == 0 and "/maps/place/" in page.url:
            url = canonical_place_url(page.url)
            return [{"url": url, "label": ""}]

        feed = page.locator('div[role="feed"]').first
        stale_rounds = 0
        for _ in range(40):
            cards = page.locator('div[role="feed"] a[href*="/maps/place/"]')
            count = await cards.count()
            new_found = 0
            for i in range(count):
                try:
                    href = await cards.nth(i).get_attribute("href") or ""
                    label = (await cards.nth(i).get_attribute("aria-label") or "").strip()
                except Exception:
                    continue
                url = canonical_place_url(href)
                if url and url not in seen:
                    seen.add(url)
                    listings.append({"url": url, "label": label})
                    new_found += 1

            if len(listings) >= wanted:
                break

            end_marker = page.locator("text=You've reached the end of the list")
            if await end_marker.count() > 0:
                break

            stale_rounds = stale_rounds + 1 if new_found == 0 else 0
            if stale_rounds >= 4:
                break

            try:
                await feed.evaluate("el => el.scrollBy(0, el.clientHeight * 0.9)")
            except Exception:
                await page.mouse.wheel(0, 1200)
            await asyncio.sleep(random.uniform(1.6, 2.8))

        db.log_activity("INFO", "SCRAPER", f"Collected {len(listings)} real Google Maps listing links from the sidebar.")
        return listings

    @staticmethod
    async def _attr(page, selector: str, attr: str) -> str:
        try:
            loc = page.locator(selector).first
            if await loc.count() > 0:
                return (await loc.get_attribute(attr, timeout=3000) or "").strip()
        except Exception:
            pass
        return ""

    @staticmethod
    async def _text(page, selector: str) -> str:
        try:
            loc = page.locator(selector).first
            if await loc.count() > 0:
                return (await loc.inner_text(timeout=3000) or "").strip()
        except Exception:
            pass
        return ""

    async def _extract_place_details(self, page, listing: Dict[str, str], location: str, category: str) -> Optional[Dict[str, Any]]:
        """Open a listing's own URL and extract 100% real details from its detail panel."""
        place_url = listing["url"]
        await page.goto(place_url + "?hl=en", wait_until="domcontentloaded", timeout=45000)
        try:
            await page.wait_for_selector("h1.DUwDvf", timeout=20000)
        except Exception:
            db.log_activity("WARN", "SCRAPER", f"Detail panel did not load for {listing.get('label') or place_url}. Skipping.")
            return None
        await asyncio.sleep(random.uniform(1.4, 2.2))  # let address/phone/website buttons render

        name = await self._text(page, "h1.DUwDvf")
        if not name or name.lower() in ("results", "sponsored"):
            name = listing.get("label", "")
        if not name:
            return None

        lower_name = name.lower()
        if any(bad in lower_name for bad in ("email list", "database", "contacts", "directory", "scraper", "leads list", "scrap.io", "bytescraper")):
            db.log_activity("INFO", "SCRAPER", f"Skipped '{name}' (identified as a database/directory aggregator).")
            return None

        if is_corporate_chain(name):
            db.log_activity("INFO", "SCRAPER", f"Skipped '{name}' (large corporate franchise/chain — focusing on independent owners).")
            return None

        panel_text = (await self._text(page, 'div[role="main"]')).lower()
        if "permanently closed" in panel_text:
            db.log_activity("INFO", "SCRAPER", f"Skipped '{name}' (permanently closed on Google Maps).")
            return None

        real_category = await self._text(page, "button.DkEaL") or await self._text(page, 'button[jsaction*="category"]') or category

        address = (await self._attr(page, 'button[data-item-id="address"]', "aria-label")).replace("Address:", "").strip()

        phone = (await self._attr(page, 'button[data-item-id^="phone:tel:"]', "aria-label")).replace("Phone:", "").strip()
        if not phone:
            item_id = await self._attr(page, 'button[data-item-id^="phone:tel:"]', "data-item-id")
            phone = item_id.replace("phone:tel:", "").strip()

        website = await self._attr(page, 'a[data-item-id="authority"]', "href")
        if "google.com/url" in website:
            website = parse_qs(urlparse(website).query).get("q", [website])[0]

        is_social_only = False
        if website:
            web_domain = urlparse(website).netloc.lower()
            is_social_only = is_social_or_directory_url(website)
            if not is_social_only and any(bad in web_domain for bad in IGNORED_EMAIL_DOMAINS):
                db.log_activity("INFO", "SCRAPER", f"Skipped '{name}' (blacklisted aggregator domain: {web_domain}).")
                return None

        rating = 0.0
        reviews_count = 0
        rating_txt = await self._text(page, 'div.F7nice span[aria-hidden="true"]')
        try:
            rating = float(rating_txt.replace(",", "."))
        except ValueError:
            rating = 0.0
        reviews_aria = await self._attr(page, 'div.F7nice span[aria-label*="review"]', "aria-label")
        digits = re.findall(r"[\d,.]+", reviews_aria)
        if digits:
            reviews_count = int(re.sub(r"[^\d]", "", digits[0]) or 0)
        if not reviews_count:
            f7 = await self._text(page, "div.F7nice")
            m = re.search(r"\(([\d,.]+)\)", f7)
            if m:
                reviews_count = int(re.sub(r"[^\d]", "", m.group(1)) or 0)

        reviews_snippet = (await self._text(page, "span.wiI7pd"))[:240]

        extracted_email = ""
        extracted_ig = ""
        extracted_fb = ""
        extracted_form = ""

        # Check if Google Maps profile itself links Instagram directly
        try:
            maps_ig_links = await page.eval_on_selector_all(
                'a[href*="instagram.com"]',
                "els => els.map(e => e.getAttribute('href'))",
            )
            for href in maps_ig_links:
                norm = normalize_instagram_url(href or "")
                if norm:
                    extracted_ig = norm
                    break
        except Exception:
            pass

        if website:
            try:
                ch = await self.extract_contact_channels(website)
                extracted_email = ch.get("email", "")
                extracted_ig = extracted_ig or ch.get("instagram_url", "")
                extracted_fb = ch.get("facebook_url", "")
                extracted_form = ch.get("contact_form_url", "")
            except Exception:
                pass

        if not extracted_ig:
            try:
                extracted_ig = await self.discover_instagram_by_search(name, location)
            except Exception:
                pass

        lead = {
            "business_name": name,
            "category": real_category,
            "location": location,
            "address": address,
            "phone": phone,
            "email": extracted_email,
            "instagram_url": extracted_ig,
            "facebook_url": extracted_fb,
            "contact_form_url": extracted_form,
            "website": website,
            "place_url": place_url,
            "rating": rating,
            "reviews_count": reviews_count,
            "reviews_snippet": reviews_snippet,
            "maps_screenshot": "",
        }

        # Also capture social-only URLs or screenshot Maps listing when business has no standalone site
        if is_social_only:
            low_w = website.lower()
            if "instagram.com/" in low_w and not extracted_ig:
                extracted_ig = normalize_instagram_url(website)
            if ("facebook.com/" in low_w or "fb.com/" in low_w) and not extracted_fb:
                extracted_fb = website.split("?")[0].rstrip("/")
            lead["instagram_url"] = extracted_ig
            lead["facebook_url"] = extracted_fb

        # No standalone website => save a screenshot of the real Google Maps listing as audit evidence
        if not website or is_social_only:
            suffix = hashlib.md5(place_url.encode("utf-8")).hexdigest()[:6]
            file_name = f"{make_slug(name, suffix)}_maps.png"
            out_path = settings.SCREENSHOTS_DIR / file_name
            try:
                await page.screenshot(path=str(out_path), full_page=False)
                lead["maps_screenshot"] = f"/screenshots/{file_name}"
                db.log_activity("INFO", "SCRAPER", f"No website for '{name}' -> Google Maps listing screenshot saved: screenshots/{file_name}")
            except Exception as exc:
                db.log_activity("WARN", "SCRAPER", f"Could not screenshot Maps listing for '{name}': {exc}")

        return lead

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------
    async def scrape_google_maps(
        self,
        location: str,
        category: str,
        max_leads: int = 10,
        on_lead_callback: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ) -> List[Dict[str, Any]]:
        self.last_error = ""
        if not PLAYWRIGHT_AVAILABLE:
            self.last_error = "Playwright is not installed. Run: pip install playwright && python -m playwright install chromium"
            db.log_activity("ERROR", "SCRAPER", self.last_error)
            return []

        search_query = f"{category} in {location}"
        db.log_activity("INFO", "SCRAPER", f"Opening real Google Maps and searching: '{search_query}' (target {max_leads} new leads)")

        scraped: List[Dict[str, Any]] = []
        try:
            async with async_playwright() as p:
                browser = await launch_browser(p, headless=settings.HEADLESS_SCRAPER)
                context = await browser.new_context(
                    viewport={"width": 1366, "height": 900},
                    locale="en-US",
                    user_agent=DESKTOP_USER_AGENT,
                    extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
                )
                page = await context.new_page()
                page.set_default_timeout(30000)

                if not await self._open_search(page, search_query):
                    self.last_error = (
                        "Google asked for human verification (CAPTCHA). Scraping stopped - the system does not bypass it. "
                        "Wait a while, lower the daily limit, then try again."
                    )
                    db.log_activity("ERROR", "SCRAPER", self.last_error)
                    await browser.close()
                    return []

                # Collect extra links because some will be duplicates already in SQLite or closed businesses
                listings = await self._collect_listing_links(page, wanted=max_leads * 3)
                if not listings:
                    self.last_error = f"Google Maps returned no listings for '{search_query}'."
                    db.log_activity("WARN", "SCRAPER", self.last_error)

                for listing in listings:
                    if len(scraped) >= max_leads:
                        break

                    if db.is_duplicate_lead(business_name=listing.get("label", ""), place_url=listing["url"]):
                        db.log_activity("INFO", "SCRAPER", f"Skipped duplicate (already in SQLite): {listing.get('label') or listing['url']}")
                        continue

                    try:
                        await asyncio.sleep(random.uniform(2.0, 4.0))  # polite, human-like pacing
                        lead = await self._extract_place_details(page, listing, location, category)
                    except Exception as exc:
                        db.log_activity("WARN", "SCRAPER", f"Listing failed ({listing.get('label') or listing['url']}): {exc}")
                        if await self._is_captcha_page(page):
                            self.last_error = "Google asked for human verification (CAPTCHA) mid-run. Scraping stopped."
                            db.log_activity("ERROR", "SCRAPER", self.last_error)
                            break
                        continue

                    if not lead:
                        continue

                    if db.is_duplicate_lead(
                        business_name=lead["business_name"], phone=lead["phone"],
                        website=lead["website"], place_url=lead["place_url"],
                        email=lead.get("email", ""),
                    ):
                        db.log_activity("INFO", "SCRAPER", f"Skipped duplicate (already in SQLite): {lead['business_name']}")
                        continue

                    scraped.append(lead)
                    db.log_activity(
                        "SUCCESS",
                        "SCRAPER",
                        f"REAL BUSINESS #{len(scraped)}: {lead['business_name']} | {lead['category']} | "
                        f"Phone: {lead['phone'] or 'N/A'} | Address: {lead['address'] or 'N/A'} | "
                        f"Rating: {lead['rating'] or 'N/A'} ({lead['reviews_count']} reviews) | "
                        f"Website: {lead['website'] or 'NO WEBSITE (HIGH PRIORITY)'}",
                    )
                    if on_lead_callback:
                        await on_lead_callback(lead)

                await browser.close()
        except Exception as exc:
            self.last_error = f"Google Maps scraper error: {exc}"
            db.log_activity("ERROR", "SCRAPER", self.last_error)

        db.log_activity("INFO", "SCRAPER", f"Google Maps scraping finished: {len(scraped)} new real businesses.")
        return scraped

    # Backward-compatible alias
    scrape_google_maps_playwright = scrape_google_maps


maps_scraper = GoogleMapsScraper()
