import re
from pathlib import Path
from typing import Any, Dict, Tuple

from config import settings
from workers.creative_director import (
    detect_creative_archetype,
    render_scrollytelling_demo_html,
)


def make_demo_slug(lead_id: int, business_name: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "-", (business_name or "business").lower()).strip("-")[:45]
    return f"{clean or 'business'}-{lead_id}"


def detect_niche(category: str, business_name: str) -> str:
    """
    Map every scraped business category cleanly into its exact 1-of-10
    browser-inspected reference design theme.
    """
    text = f"{category or ''} {business_name or ''}".lower()

    # 1. Medical Spas & Aesthetic Wellness (Spa Magic)
    if any(k in text for k in (
        "med spa", "medspa", "medical spa", "aesthetic", "skincare", "skin spa",
        "skin club", "cosmetic center", "dermatol", "laser", "wellness", "day spa", "massage",
    )):
        return "medspa"

    # 2. Dentists & Dental / Medical Clinics (ClinicMaster)
    if any(k in text for k in (
        "dent", "orthodont", "oral", "clinic", "doctor", "physio", "chiro",
        "vet", "veterin", "animal", "hospital", "medical", "optometr", "podiatr",
    )):
        return "dentist"

    # 3. Auto Repair & Automotive (Carserv)
    if any(k in text for k in (
        "auto", "motor", "car ", "garage", "mechanic", "tyre", "tire",
        "collision", "brake", "mot ", "automotive", "dealership", "body shop", "autos", "towing",
    )):
        return "auto"

    # 4. Roofing Contractors (Roofora)
    if any(k in text for k in (
        "roof", "gutter", "siding", "construct", "remodel", "solar", "builder",
    )):
        return "roofing"

    # 5. Plumbers, HVAC & Home Trades (PipePro)
    if any(k in text for k in (
        "plumb", "drain", "pipe", "hvac", "heating", "cooling", "air condition",
        "electr", "handyman", "locksmith", "pest", "clean", "landscap", "tree", "paint",
    )):
        return "plumber"

    # 6. Boutique Hotels & Luxury Real Estate (Hotelux)
    if any(k in text for k in (
        "hotel", "inn", "resort", "lodge", "suites", "auberge", "ritz",
        "real estate", "properties", "broker", "vacation rental", "interior design",
    )):
        return "hotel"

    # 7. Gyms & Fitness Centers (Fitmas)
    if any(k in text for k in (
        "gym", "fitness", "crossfit", "yoga", "pilates", "athletic",
        "barbell", "trainer", "boxing", "martial", "dance", "swim",
    )):
        return "gym"

    # 8. Hair Salons & Hairdressers (HairCare)
    if any(k in text for k in (
        "salon", "hair", "barber", "beauty", "nail", "lash", "brow", "makeup", "extensions",
    )):
        return "salon"

    # 9. Restaurants, Cafes, Coffee Shops & Bakeries (TasteBud)
    if any(k in text for k in (
        "restaurant", "cafe", "café", "coffee", "bakery", "bistro", "pizza", "grill",
        "food", "bar", "pub", "steakhouse", "lounge", "kitchen", "tea", "sushi",
        "thai", "italian", "mexican", "seafood", "halal", "diner", "roaster", "brasserie", "winer",
    )):
        return "restaurant"

    # 10. Law Firms, CPAs & Professional Services (Lawsy)
    return "law"


class DemoWebsiteGenerator:
    """
    Autonomous Creative Director & Product-Specific Scrollytelling Generator:
    Renders bespoke, responsive, interactive category websites tailored to each
    lead's brand & product—featuring a 400vh sticky HTML5 Canvas exploded-view
    disassembly/reassembly hero, industry-matched palette & typography, and
    conversion-focused booking/ordering UX. Uses 0 extra LLM credits per lead.
    """

    def get_public_demo_url(self, lead_id: int, business_name: str) -> str:
        slug = make_demo_slug(lead_id, business_name)
        return f"{settings.PUBLIC_PAGES_URL}/demos/{slug}.html"

    def render_demo_html(
        self, lead: Dict[str, Any], asset_prefix: str = "../assets/scrollytelling"
    ) -> str:
        return render_scrollytelling_demo_html(
            lead=lead,
            asset_prefix=asset_prefix,
            owner_whatsapp=settings.AGENCY_OWNER_WHATSAPP,
            owner_email=settings.GMAIL_ADDRESS,
        )

    def generate_demo_for_lead(self, lead: Dict[str, Any]) -> Tuple[str, Path]:
        lead_id = int(lead.get("id") or 0)
        business_name = lead.get("business_name") or f"business-{lead_id}"
        slug = make_demo_slug(lead_id, business_name)

        settings.DEMOS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = settings.DEMOS_DIR / f"{slug}.html"
        html_content = self.render_demo_html(lead, asset_prefix="../assets/scrollytelling")
        out_path.write_text(html_content, encoding="utf-8")

        public_url = f"{settings.PUBLIC_PAGES_URL}/demos/{slug}.html"
        return public_url, out_path


demo_generator = DemoWebsiteGenerator()
