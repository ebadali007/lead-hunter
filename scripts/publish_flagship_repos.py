import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database import db
from workers.github_publisher import github_publisher


# 10 Flagship Public Portfolio Repositories (1 per inspected industry theme)
FLAGSHIP_SPECS = [
    (71,  "dental-care-clinic-web",   "Modern responsive Dental Clinic web app with floating pill nav, notched hover-flip service cards & interactive before/after slider."),
    (190, "pipepro-plumbing-web",     "Neo-brutalist Plumbing & Drain Services website with high-contrast bordered layout, instant dispatch booking & service strips."),
    (10,  "tastebud-restaurant-web",  "Artisanal Restaurant & Fine Dining web app featuring diagonal black/gold header, split-pill hover CTAs & curated digital menu."),
    (165, "haircare-salon-web",       "Editorial Hair Salon & Styling website with transparent-to-sticky nav, concentric-ring service icons & online reservation form."),
    (191, "lawsy-legal-counsel-web",  "Executive Law Firm & Legal Counsel website with Playfair Display editorial hero, dark-inversion process cards & case evaluation."),
    (244, "roofora-roofing-web",      "Roofing Contractor website featuring sky-blue pill navigation, floating trust cards & flex-expanding dark navy service accordion."),
    (248, "hotelux-boutique-hotel",   "Luxury Boutique Hotel website with angled dual-tone topbar, curtain-sweep CTAs, ripple play button & availability booking bar."),
    (183, "spamagic-medspa-web",      "Clinical-Luxury Medical Spa website featuring high-key editorial hero, cursive section watermarks & interactive treatment menu."),
    (226, "fitmas-fitness-club-web",  "Athletic Gym & Strength Club website with slanted header, skewed parallelogram CTAs, hollow stroke hero & membership tiers."),
    (262, "carserv-auto-repair-web",  "Automotive Repair & Diagnostics web app with floating-to-sticky cobalt nav, staggered ice-blue cards & 24/7 emergency split banner."),
]


def main():
    published = []
    for lead_id, repo_name, desc in FLAGSHIP_SPECS:
        lead = db.get_lead_by_id(lead_id)
        if not lead:
            print(f"SKIP: Lead #{lead_id} not found")
            continue
        res = github_publisher.publish_website_repo(lead, repo_name=repo_name, description=desc)
        if res.get("ok"):
            published.append(res)
            print(f"PUBLISHED [{res['niche']}]: {res['repo_url']} -> LIVE: {res['live_url']} (assets: {res['assets_uploaded']})")
        else:
            print(f"ERROR [{repo_name}]: {res.get('error')}")
    print(f"DONE: Successfully published {len(published)}/{len(FLAGSHIP_SPECS)} public GitHub repositories!")


if __name__ == "__main__":
    main()
