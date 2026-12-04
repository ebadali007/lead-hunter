import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import httpx
from bs4 import BeautifulSoup

from database import db
from workers.maps_scraper import (
    DESKTOP_USER_AGENT,
    extract_instagram_handle,
    extract_social_from_soup,
    maps_scraper,
)


async def scan_lead_socials(lead: dict, sem: asyncio.Semaphore, client: httpx.AsyncClient):
    """Fast single-pass homepage + /contact scan + DuckDuckGo fallback for Instagram IDs."""
    lid = lead["id"]
    bname = (lead.get("business_name") or "").strip()
    website = (lead.get("website") or "").strip()
    loc = (lead.get("location") or "").strip()

    ig_url = (lead.get("instagram_url") or "").strip()
    fb_url = (lead.get("facebook_url") or "").strip()
    form_url = (lead.get("contact_form_url") or "").strip()

    if ig_url:
        return lid, ig_url, fb_url, form_url, False

    async with sem:
        # 1. Scan business website homepage (and /contact if discovered) for Instagram/FB/Form links
        if website:
            url = website if website.startswith(("http://", "https://")) else "https://" + website
            try:
                resp = await client.get(url)
                if resp.status_code == 200 and resp.text:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    socials = extract_social_from_soup(soup, str(resp.url), resp.text)
                    ig_url = socials.get("instagram_url") or ig_url
                    fb_url = socials.get("facebook_url") or fb_url
                    form_url = socials.get("contact_form_url") or form_url

                    # Check discovered contact page if IG still missing
                    if not ig_url and form_url and form_url != str(resp.url):
                        try:
                            r2 = await client.get(form_url)
                            if r2.status_code == 200 and r2.text:
                                s2 = BeautifulSoup(r2.text, "html.parser")
                                soc2 = extract_social_from_soup(s2, str(r2.url), r2.text)
                                ig_url = soc2.get("instagram_url") or ig_url
                                fb_url = soc2.get("facebook_url") or fb_url
                        except Exception:
                            pass
            except Exception:
                pass

        # 2. If still no IG found and high-value lead (No Website or top priority), search DuckDuckGo HTML
        if not ig_url and (not website or int(lead.get("buying_signal_score") or 0) >= 75):
            try:
                await asyncio.sleep(0.35)  # polite pacing
                ig_url = await maps_scraper.discover_instagram_by_search(bname, loc)
            except Exception:
                pass

    changed = bool(ig_url or fb_url or form_url)
    return lid, ig_url, fb_url, form_url, changed


async def main():
    leads = db.get_leads(limit=1000)
    print(f"Scanning {len(leads)} leads for real Instagram IDs, Facebook pages & Contact Forms...")

    sem = asyncio.Semaphore(18)
    headers = {
        "User-Agent": DESKTOP_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False, headers=headers) as client:
        tasks = [scan_lead_socials(lead, sem, client) for lead in leads]
        results = await asyncio.gather(*tasks)

    ig_found = 0
    fb_found = 0
    form_found = 0
    samples = []

    lead_map = {l["id"]: l for l in leads}
    for lid, ig_url, fb_url, form_url, changed in results:
        if ig_url:
            ig_found += 1
            if len(samples) < 15:
                samples.append((lead_map[lid]["business_name"], extract_instagram_handle(ig_url), ig_url))
        if fb_url:
            fb_found += 1
        if form_url:
            form_found += 1
        if changed:
            db.update_lead_enrichment(
                lead_id=lid,
                instagram_url=ig_url,
                facebook_url=fb_url,
                contact_form_url=form_url,
            )

    print(f"DONE! Real Instagram IDs found: {ig_found}/{len(leads)} | Facebook: {fb_found} | Contact Forms: {form_found}")
    for bname, handle, url in samples:
        print(f"  IG READY: {bname} -> {handle} ({url})")


if __name__ == "__main__":
    asyncio.run(main())
