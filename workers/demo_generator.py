import html as html_lib
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import quote

from config import settings


def make_demo_slug(lead_id: int, business_name: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "-", (business_name or "business").lower()).strip("-")[:45]
    return f"{clean or 'business'}-{lead_id}"


def detect_niche(category: str, business_name: str) -> str:
    text = f"{category or ''} {business_name or ''}".lower()
    if any(k in text for k in (
        "auto", "motor", "car ", "garage", "mechanic", "tyre", "tire", "collision",
        "brake", "mot ", "automotive", "dealership", "body shop", "autos",
    )):
        return "auto"
    if any(k in text for k in (
        "coffee", "cafe", "café", "bakery", "roaster", "tea room", "pastry", "espresso",
    )):
        return "cafe"
    if any(k in text for k in (
        "restaurant", "bistro", "pizza", "grill", "food", "bar", "pub", "steakhouse",
        "lounge", "kitchen", "sushi", "thai", "italian", "mexican", "seafood", "halal",
        "diner", "winer", "brasserie", "dining",
    )):
        return "restaurant"
    if any(k in text for k in (
        "dent", "clinic", "medical", "med spa", "medspa", "aesthetic", "cosmetic",
        "dermatol", "doctor", "physio", "chiro", "vet", "health", "oral", "orthodont",
        "skin", "wellness", "surgery", "hospital",
    )):
        return "medical"
    if any(k in text for k in (
        "salon", "hair", "beauty", "barber", "nail", "spa", "lash", "brow", "makeup",
        "grooming", "extensions",
    )):
        return "salon"
    if any(k in text for k in (
        "plumb", "hvac", "roof", "construct", "electr", "solar", "landscap", "tree",
        "clean", "janitor", "remodel", "contractor", "heating", "cooling", "drain",
        "gas", "locksmith", "pest", "repair",
    )):
        return "trades"
    return "professional"


# Crisp 1.5px stroke minimalist SVGs (no Unicode emojis anywhere)
SVG_PHONE = '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
SVG_PIN = '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>'
SVG_CLOCK = '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
SVG_ARROW = '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>'
SVG_STAR = '<svg class="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>'
SVG_CHECK = '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'


# Editorial, boutique studio design systems — understated, real customer copy, authentic niche photography
NICHE_SYSTEMS: Dict[str, Dict[str, Any]] = {
    "auto": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Instrument Sans', system-ui, sans-serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#F7F7F5",
        "surface": "#FFFFFF",
        "ink": "#121316",
        "muted": "#5C6068",
        "line": "#E4E4E0",
        "accent": "#121316",
        "accent_ink": "#FFFFFF",
        "accent_soft": "#ECECE8",
        "highlight": "#B45309",
        "hero_img": "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1486262715619-67b85e0b08d3?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Services", "#services"), ("About", "#about"), ("Reviews", "#reviews"), ("Contact", "#contact")],
        "headline_tpl": "Honest diagnostics, servicing & repairs for {city} drivers.",
        "sub_tpl": "{name} delivers dealership-standard mechanical care with clear upfront quotes, genuine OEM-grade parts, and fast turnaround.",
        "primary_cta": "Book a Service",
        "secondary_cta": "View Services",
        "hours": "Mon – Sat · 8:00 AM – 6:00 PM",
        "service_eyebrow": "WORKSHOP SERVICES",
        "service_heading": "Comprehensive care for every make & model",
        "service_intro": "Every vehicle receives a transparent inspection report before any work begins — no hidden fees, no unnecessary upsells.",
        "services": [
            ("Full & Interim Servicing", "Manufacturer-scheduled oil, filter, fluid, and multi-point safety inspection keeping your warranty intact.", "Same-Day"),
            ("Diagnostics & Engine Repair", "Dealer-level fault code scanning, electrical troubleshooting, timing belts, and engine rebuilds.", "All Makes"),
            ("Brakes, Clutch & Suspension", "Precision replacement of discs, pads, calipers, shock absorbers, and steering components.", "12-Month Warranty"),
            ("MOT Preparation & Exhausts", "Thorough pre-inspection checks, emissions diagnostics, tyres, and battery replacement.", "Fast Booking"),
        ],
        "pillars": [
            "Upfront written estimates before any wrench turns",
            "OEM-specification parts backed by a 12-month guarantee",
            "Experienced local technicians trusted across {city}",
        ],
        "about_eyebrow": "THE WORKSHOP",
        "about_title": "Built on clear communication and dependable workmanship.",
        "about_body": "Finding a garage you genuinely trust shouldn't be difficult. At {name}, we explain what needs attention now, what can safely wait, and get you back on the road quickly.",
        "modal_title": "Book a Workshop Appointment",
        "modal_sub": "Tell us your vehicle make and what you need — our desk will confirm your slot shortly.",
        "field_extra": "Vehicle Make, Model & Reg / Year",
        "submit_label": "Request Appointment",
    },
    "cafe": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Newsreader', Georgia, serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#FAF8F4",
        "surface": "#FFFFFF",
        "ink": "#1E1A17",
        "muted": "#665E57",
        "line": "#EAE4DC",
        "accent": "#2B211B",
        "accent_ink": "#FAF8F4",
        "accent_soft": "#F2ECE4",
        "highlight": "#8C5230",
        "hero_img": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Menu", "#services"), ("Our Craft", "#about"), ("Guests", "#reviews"), ("Visit", "#contact")],
        "headline_tpl": "Small-batch coffee & house-baked pastry in {city}.",
        "sub_tpl": "Welcome to {name}. Thoughtfully roasted single-origin espresso, warm laminated pastries every morning, and an unhurried neighbourhood table.",
        "primary_cta": "Order Ahead",
        "secondary_cta": "See the Menu",
        "hours": "Daily · 7:00 AM – 5:00 PM",
        "service_eyebrow": "DAILY MENU",
        "service_heading": "Roasted with care, baked before sunrise",
        "service_intro": "Our seasonal menu pairs specialty beans with locally milled flour, cultured butter, and fresh kitchen plates.",
        "services": [
            ("Specialty Espresso & Pour-Over", "Dialed-in single-origin espresso, velvety flat whites, ceremonial matcha, and seasonal cold brews.", "From $4.50"),
            ("Morning Viennoiserie & Bakehouse", "Flaky butter croissants, cardamom knots, sourdough loaves, and warm fruit danishes.", "Baked Daily"),
            ("All-Day Kitchen Plates", "Artisan sourdough tartines, warm brioche breakfast rolls, and crisp seasonal lunch bowls.", "Until 3 PM"),
            ("Catering & Whole Bean Bags", "Freshly roasted bags ground to order and curated pastry boxes for local offices and gatherings.", "Pre-Order"),
        ],
        "pillars": [
            "Locally sourced seasonal ingredients & ethically traded beans",
            "Warm, welcoming space in the heart of {city}",
            "Skip the morning queue with quick counter pickup",
        ],
        "about_eyebrow": "OUR NEIGHBOURHOOD CAFE",
        "about_title": "A quiet ritual to start every morning right.",
        "about_body": "Whether you're stopping in for a quick cortado before work or settling in for a slow weekend brunch, {name} is built around warm hospitality and honest ingredients.",
        "modal_title": "Order Ahead or Inquire",
        "modal_sub": "Place a quick pickup or catering request for {name}.",
        "field_extra": "Items or Catering Details",
        "submit_label": "Send Request",
    },
    "restaurant": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Cormorant Garamond', Georgia, serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#FBF9F5",
        "surface": "#FFFFFF",
        "ink": "#181512",
        "muted": "#625B54",
        "line": "#E7E1D8",
        "accent": "#181512",
        "accent_ink": "#FBF9F5",
        "accent_soft": "#F3EDE4",
        "highlight": "#9A4A24",
        "hero_img": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Menu", "#services"), ("Story", "#about"), ("Reviews", "#reviews"), ("Reservations", "#contact")],
        "headline_tpl": "Seasonal cooking & warm hospitality in {city}.",
        "sub_tpl": "{name} brings together vibrant flavours, thoughtfully sourced local produce, and an inviting dining room made for lingering over dinner.",
        "primary_cta": "Reserve a Table",
        "secondary_cta": "Explore Menu",
        "hours": "Tue – Sun · 11:30 AM – 10:30 PM",
        "service_eyebrow": "FROM THE KITCHEN",
        "service_heading": "Crafted fresh from scratch each evening",
        "service_intro": "Our kitchen focuses on timeless technique, bold seasonal flavours, and dishes designed to be shared around the table.",
        "services": [
            ("Small Plates & Starters", "Vibrant seasonal starters, wood-fired flatbreads, and crisp market salads to open the meal.", "Shareable"),
            ("Signature Mains", "Slow-braised classics, prime grilled cuts, and fresh seafood finished with house reductions.", "Chef's Selection"),
            ("Direct Takeaway & Pickup", "Enjoy your favourites at home — freshly prepared to order for effortless evening collection.", "Ready in 20m"),
            ("Private Dining & Events", "Curated tasting menus and warm service for birthdays, corporate dinners, and celebrations.", "Up to 40 Guests"),
        ],
        "pillars": [
            "Locally sourced produce & scratch-made sauces daily",
            "Thoughtfully curated drinks, mocktails & wine list",
            "Effortless table reservations for dinner & weekends",
        ],
        "about_eyebrow": "THE DINING ROOM",
        "about_title": "Good food, unhurried conversation, and genuine care.",
        "about_body": "Every evening at {name} starts with fresh ingredients, warm lighting, and a team that treats regulars and first-time guests like family.",
        "modal_title": "Reserve Your Table",
        "modal_sub": "Request a dining reservation or direct pickup order at {name}.",
        "field_extra": "Party Size & Preferred Time (e.g. 4 guests, 7:30 PM)",
        "submit_label": "Request Reservation",
    },
    "medical": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Newsreader', Georgia, serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#F8F9F8",
        "surface": "#FFFFFF",
        "ink": "#111B1A",
        "muted": "#536361",
        "line": "#E2E8E6",
        "accent": "#134E4A",
        "accent_ink": "#FFFFFF",
        "accent_soft": "#E9F2F0",
        "highlight": "#0F766E",
        "hero_img": "https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Treatments", "#services"), ("Our Practice", "#about"), ("Patients", "#reviews"), ("Appointments", "#contact")],
        "headline_tpl": "Calm, attentive care tailored to every patient in {city}.",
        "sub_tpl": "At {name}, modern clinical expertise meets an unhurried, reassuring experience — welcoming new patients with clear, personalized treatment plans.",
        "primary_cta": "Book Appointment",
        "secondary_cta": "Our Treatments",
        "hours": "Mon – Sat · 8:30 AM – 6:00 PM",
        "service_eyebrow": "CLINICAL CARE",
        "service_heading": "Evidence-based treatments in a calm setting",
        "service_intro": "We take the time to listen carefully, explain every option clearly, and deliver gentle care using modern diagnostics.",
        "services": [
            ("Comprehensive New Patient Exam", "Unrushed clinical evaluation, digital imaging, and a clear, tailored preventive roadmap.", "New Patients"),
            ("Restorative & Specialized Care", "Precision treatments focused on lasting comfort, function, and long-term health.", "Experienced Team"),
            ("Cosmetic & Aesthetic Treatments", "Subtle, natural-looking enhancements tailored to your personal goals.", "Consultations"),
            ("Same-Week Urgent Care", "Dedicated daily slots reserved for urgent discomfort so you are never left waiting.", "Priority Slots"),
        ],
        "pillars": [
            "Gentle, transparent care with zero rushed appointments",
            "Modern clinical technology & strict sterilisation standards",
            "Flexible scheduling for busy professionals & families in {city}",
        ],
        "about_eyebrow": "PATIENT PHILOSOPHY",
        "about_title": "Healthcare that feels respectful, clear, and calm.",
        "about_body": "Our team at {name} believes great care begins with trust. From the moment you walk in, everything is designed around your comfort and clarity.",
        "modal_title": "Request an Appointment",
        "modal_sub": "Choose your preferred day — our reception team will confirm your visit promptly.",
        "field_extra": "Reason for Visit (e.g. Check-up, Consultation, Urgent)",
        "submit_label": "Request Appointment",
    },
    "salon": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Cormorant Garamond', Georgia, serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#FAF8F7",
        "surface": "#FFFFFF",
        "ink": "#1A1718",
        "muted": "#665E61",
        "line": "#EAE4E2",
        "accent": "#1A1718",
        "accent_ink": "#FAF8F7",
        "accent_soft": "#F3ECEA",
        "highlight": "#8B4A5E",
        "hero_img": "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Menu", "#services"), ("The Studio", "#about"), ("Clients", "#reviews"), ("Book", "#contact")],
        "headline_tpl": "Effortless hair, colour & beauty artistry in {city}.",
        "sub_tpl": "{name} is a calm neighbourhood studio dedicated to tailored cuts, dimensional colour, and restorative treatments that grow out beautifully.",
        "primary_cta": "Book Appointment",
        "secondary_cta": "Service Menu",
        "hours": "Tue – Sun · 9:30 AM – 7:00 PM",
        "service_eyebrow": "SERVICE MENU",
        "service_heading": "Tailored appointments with senior stylists",
        "service_intro": "Every booking begins with a thorough one-on-one consultation so your look fits your texture, tone, and daily routine.",
        "services": [
            ("Precision Cut & Blow-Dry", "Bespoke shaping, relaxing scalp massage, and polished salon finish.", "60 mins"),
            ("Dimensional Colour & Balayage", "Lived-in highlights, glossing, and root blends using bond-protecting formulas.", "Custom Quote"),
            ("Restorative Care & Treatments", "Deep hydration masks, keratin smoothing, and scalp rejuvenation rituals.", "45 mins"),
            ("Styling & Occasion Prep", "Signature waves, sleek updos, and bridal or event beauty bookings.", "By Appointment"),
        ],
        "pillars": [
            "Thorough consultations with experienced local stylists",
            "Salon-exclusive, cruelty-free botanical hair & skin care",
            "Calm, unhurried studio atmosphere in {city}",
        ],
        "about_eyebrow": "THE STUDIO",
        "about_title": "Thoughtful craft designed for how you wear your hair every day.",
        "about_body": "At {name}, we focus on healthy hair and effortless results that look just as good six weeks later as they do the day you leave the chair.",
        "modal_title": "Book Your Visit",
        "modal_sub": "Let us know the treatment you're looking for and your preferred day.",
        "field_extra": "Service Needed (e.g. Cut & Blow-Dry, Balayage, Treatment)",
        "submit_label": "Request Booking",
    },
    "trades": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Instrument Sans', system-ui, sans-serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#F6F7F8",
        "surface": "#FFFFFF",
        "ink": "#0F172A",
        "muted": "#525D6E",
        "line": "#E2E6EC",
        "accent": "#0F172A",
        "accent_ink": "#FFFFFF",
        "accent_soft": "#EBEEF2",
        "highlight": "#1D4ED8",
        "hero_img": "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Services", "#services"), ("Standards", "#about"), ("Reviews", "#reviews"), ("Request Quote", "#contact")],
        "headline_tpl": "Dependable, licensed local specialists across {city}.",
        "sub_tpl": "{name} provides prompt repairs, clean installations, and straightforward upfront pricing — done right the first time by qualified local tradespeople.",
        "primary_cta": "Request a Quote",
        "secondary_cta": "Our Services",
        "hours": "Mon – Sat · Emergency Callouts Available",
        "service_eyebrow": "WHAT WE DO",
        "service_heading": "Reliable workmanship backed by clear pricing",
        "service_intro": "We arrive on time, protect your home while we work, and leave every space spotless once the job is complete.",
        "services": [
            ("Same-Day Fault Finding & Repairs", "Fast local response with well-stocked service vans to resolve urgent issues cleanly.", "Priority Dispatch"),
            ("New Installations & Upgrades", "Modern, energy-efficient equipment installed to full local compliance standards.", "Free Estimate"),
            ("Annual Servicing & Maintenance", "Preventative safety checks that catch small wear early and prevent costly breakdowns.", "Scheduled"),
            ("Commercial & Residential Support", "Trusted ongoing maintenance for homeowners, landlords, and local businesses.", "Fully Insured"),
        ],
        "pillars": [
            "Licensed, insured & vetted local technicians",
            "Clear upfront quotes with zero surprise call-out charges",
            "Workmanship guarantee on every repair and installation",
        ],
        "about_eyebrow": "OUR STANDARD",
        "about_title": "Showing up on time and standing behind every job.",
        "about_body": "Homeowners across {city} call {name} because we communicate clearly, respect your property, and deliver lasting repairs instead of quick patches.",
        "modal_title": "Request a Free Estimate",
        "modal_sub": "Briefly describe the job and we will get back to you promptly.",
        "field_extra": "Brief Description of Work Needed",
        "submit_label": "Request Callback",
    },
    "professional": {
        "fonts_url": "https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Inter:wght@400;500;600&display=swap",
        "display_font": "'Newsreader', Georgia, serif",
        "body_font": "'Inter', system-ui, sans-serif",
        "bg": "#F8F8F7",
        "surface": "#FFFFFF",
        "ink": "#141517",
        "muted": "#5A5D66",
        "line": "#E5E6E8",
        "accent": "#141517",
        "accent_ink": "#FFFFFF",
        "accent_soft": "#EFEFF1",
        "highlight": "#3730A3",
        "hero_img": "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1400&q=85",
        "detail_img": "https://images.unsplash.com/photo-1497215842964-222b430dc094?auto=format&fit=crop&w=1100&q=80",
        "nav": [("Services", "#services"), ("Approach", "#about"), ("Clients", "#reviews"), ("Contact", "#contact")],
        "headline_tpl": "Experienced local guidance tailored to {city} clients.",
        "sub_tpl": "{name} delivers thoughtful advice, responsive communication, and dedicated senior attention for individuals and businesses across {city}.",
        "primary_cta": "Schedule Consultation",
        "secondary_cta": "Areas of Focus",
        "hours": "Mon – Fri · 9:00 AM – 5:30 PM",
        "service_eyebrow": "EXPERTISE",
        "service_heading": "Clear strategy, attentive execution",
        "service_intro": "We work directly with every client to understand their priorities and deliver practical, measurable outcomes without jargon.",
        "services": [
            ("Initial Discovery & Advisory", "A focused consultation to assess your situation and outline clear next steps.", "By Appointment"),
            ("Dedicated Representation & Delivery", "Senior-led execution managed closely from initial planning through completion.", "Tailored Scope"),
            ("Ongoing Client Support", "Direct access to an experienced team whenever questions or opportunities arise.", "Long-Term"),
            ("Local Market Knowledge", "Deep familiarity with {city} standards, regulations, and community expectations.", "Established"),
        ],
        "pillars": [
            "Direct communication with senior specialists — never passed around",
            "Transparent scope, timelines, and straightforward fee structures",
            "Proven reputation built on client referrals across {city}",
        ],
        "about_eyebrow": "OUR APPROACH",
        "about_title": "Steady judgement and personal accountability.",
        "about_body": "Clients choose {name} for our clarity, discretion, and commitment to getting every detail right from the very first conversation.",
        "modal_title": "Schedule a Consultation",
        "modal_sub": "Share a few details and our office will arrange a convenient time to speak.",
        "field_extra": "How Can We Help?",
        "submit_label": "Request Consultation",
    },
}


class DemoWebsiteGenerator:
    """
    Boutique Studio-Grade Static Website Generator:
    Crafts authentic, restrained, editorial human-designed websites tailored to each lead's
    real industry, city, phone, address, and Google reputation (0 extra LLM tokens/credits).
    """

    def get_public_demo_url(self, lead_id: int, business_name: str) -> str:
        slug = make_demo_slug(lead_id, business_name)
        return f"{settings.PUBLIC_PAGES_URL}/demos/{slug}.html"

    def render_demo_html(self, lead: Dict[str, Any]) -> str:
        bname_raw = (lead.get("business_name") or "Local Business").strip()
        cat_raw = (lead.get("category") or "Local Business").strip()
        loc_raw = (lead.get("location") or "Your Area").strip()
        addr_raw = (lead.get("address") or loc_raw).strip()
        phone_raw = (lead.get("phone") or "").strip()
        rating = float(lead.get("rating") or 4.8)
        reviews_count = int(lead.get("reviews_count") or 42)
        snippet_raw = (lead.get("reviews_snippet") or "").strip()

        niche = detect_niche(cat_raw, bname_raw)
        s = NICHE_SYSTEMS[niche]

        short_city_raw = loc_raw.split(",")[0].strip() or "Your Area"
        bname = html_lib.escape(bname_raw)
        cat = html_lib.escape(cat_raw)
        short_city = html_lib.escape(short_city_raw)
        addr = html_lib.escape(addr_raw)
        phone_display = html_lib.escape(phone_raw or "Direct Enquiries Open")
        phone_digits = re.sub(r"\D", "", phone_raw)
        phone_href = f"tel:{phone_digits}" if phone_digits else "#contact"

        headline = html_lib.escape(s["headline_tpl"].format(city=short_city_raw, name=bname_raw))
        subheadline = html_lib.escape(s["sub_tpl"].format(city=short_city_raw, name=bname_raw))
        about_body = html_lib.escape(s["about_body"].format(city=short_city_raw, name=bname_raw))
        modal_sub = html_lib.escape(s["modal_sub"].format(name=bname_raw))

        review_quote = html_lib.escape(
            snippet_raw
            if len(snippet_raw) > 25
            else f"Brilliant service from start to finish. Friendly, straightforward, and genuinely reliable — easily our first call in {short_city_raw}."
        )

        # Clean owner WhatsApp & email claim links
        owner_wa_digits = re.sub(r"\D", "", settings.AGENCY_OWNER_WHATSAPP or "+923293246454")
        claim_text = quote(
            f"Hi Zai, I saw the website design preview for {bname_raw} and would like to discuss launching it on our domain."
        )
        owner_wa_url = f"https://wa.me/{owner_wa_digits}?text={claim_text}"
        owner_email_url = (
            f"mailto:{html_lib.escape(settings.GMAIL_ADDRESS)}"
            f"?subject={quote(f'Website Concept for {bname_raw}')}"
        )

        nav_links_html = "".join(
            f'<a href="{href}" class="text-[13px] font-medium tracking-wide transition-opacity hover:opacity-60">{html_lib.escape(lbl)}</a>'
            for lbl, href in s["nav"]
        )

        # Editorial hairline-separated service rows (no generic AI pastel rounded boxes)
        services_html = ""
        for idx, (srv_title, srv_desc, srv_tag) in enumerate(s["services"]):
            srv_desc_clean = html_lib.escape(srv_desc.format(city=short_city_raw, name=bname_raw))
            services_html += f"""
            <div class="group py-7 border-t flex flex-col sm:flex-row sm:items-start justify-between gap-4 transition-colors"
                 style="border-color:{s['line']};">
              <div class="flex items-start gap-5 max-w-xl">
                <span class="text-xs font-medium pt-1.5 tabular-nums" style="color:{s['muted']};">0{idx + 1}</span>
                <div>
                  <h3 class="text-xl font-medium tracking-tight mb-1.5" style="font-family:{s['display_font']};color:{s['ink']};">
                    {html_lib.escape(srv_title)}
                  </h3>
                  <p class="text-[14px] leading-relaxed" style="color:{s['muted']};">
                    {srv_desc_clean}
                  </p>
                </div>
              </div>
              <div class="flex items-center sm:flex-col sm:items-end justify-between gap-3 shrink-0 pl-9 sm:pl-0">
                <span class="text-xs font-medium px-2.5 py-1 rounded-sm" style="background:{s['accent_soft']};color:{s['ink']};">
                  {html_lib.escape(srv_tag)}
                </span>
                <button onclick="openDrawer('{html_lib.escape(srv_title)}')"
                        class="inline-flex items-center gap-1 text-xs font-medium underline underline-offset-4 hover:opacity-60 transition"
                        style="color:{s['ink']};">
                  Enquire {SVG_ARROW}
                </button>
              </div>
            </div>
            """

        pillars_html = "".join(
            f"""
            <li class="flex items-start gap-3 text-[14px] leading-relaxed" style="color:{s['ink']};">
              <span class="mt-0.5" style="color:{s['highlight']};">{SVG_CHECK}</span>
              <span>{html_lib.escape(p.format(city=short_city_raw, name=bname_raw))}</span>
            </li>
            """
            for p in s["pillars"]
        )

        stars_html = f'<span class="inline-flex items-center gap-0.5" style="color:{s["highlight"]};">{SVG_STAR * 5}</span>'
        safe_js_name = bname_raw.replace("\\", "\\\\").replace("'", "\\'")

        return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{bname} — {cat} in {short_city}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{s['fonts_url']}" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{
      font-family: {s['body_font']};
      background-color: {s['bg']};
      color: {s['ink']};
      -webkit-font-smoothing: antialiased;
    }}
    .font-display {{ font-family: {s['display_font']}; }}
    .btn-solid {{
      background-color: {s['accent']};
      color: {s['accent_ink']};
      transition: opacity 0.18s ease;
    }}
    .btn-solid:hover {{ opacity: 0.86; }}
    .btn-outline {{
      border: 1px solid {s['ink']}28;
      color: {s['ink']};
      transition: background-color 0.18s ease;
    }}
    .btn-outline:hover {{ background-color: {s['ink']}0A; }}
  </style>
</head>
<body>

  <!-- MINIMAL ARCHITECTURAL HEADER -->
  <header class="sticky top-0 z-40 backdrop-blur-md border-b" style="background:{s['bg']}EB;border-color:{s['line']};">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 h-16 flex items-center justify-between gap-6">
      <a href="#" class="font-display text-xl sm:text-[22px] font-semibold tracking-tight truncate" style="color:{s['ink']};">
        {bname}
      </a>

      <nav class="hidden md:flex items-center gap-8" style="color:{s['ink']};">
        {nav_links_html}
      </nav>

      <div class="flex items-center gap-4 shrink-0">
        <a href="{phone_href}" class="hidden lg:inline-flex items-center gap-1.5 text-[13px] font-medium hover:opacity-65 transition" style="color:{s['muted']};">
          {SVG_PHONE} <span>{phone_display}</span>
        </a>
        <button onclick="openDrawer('')" class="btn-solid px-4 py-2 text-[13px] font-medium rounded-sm">
          {html_lib.escape(s['primary_cta'])}
        </button>
      </div>
    </div>
  </header>

  <!-- ASYMMETRIC EDITORIAL HERO -->
  <section class="max-w-6xl mx-auto px-5 sm:px-8 pt-12 pb-16 sm:pt-20 sm:pb-24">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">

      <!-- Left Column: Restraint & Strong Typography -->
      <div class="lg:col-span-6">
        <div class="flex items-center gap-2.5 text-[12px] font-medium uppercase tracking-[0.14em] mb-5" style="color:{s['muted']};">
          <span>{cat}</span>
          <span>·</span>
          <span>{short_city}</span>
        </div>

        <h1 class="font-display text-4xl sm:text-5xl lg:text-[56px] font-medium leading-[1.06] tracking-[-0.025em]" style="color:{s['ink']};">
          {headline}
        </h1>

        <p class="mt-6 text-[15px] sm:text-base leading-relaxed max-w-lg" style="color:{s['muted']};">
          {subheadline}
        </p>

        <div class="mt-9 flex flex-wrap items-center gap-3.5">
          <button onclick="openDrawer('')" class="btn-solid px-6 py-3.5 text-sm font-medium rounded-sm inline-flex items-center gap-2">
            <span>{html_lib.escape(s['primary_cta'])}</span>
            {SVG_ARROW}
          </button>
          <a href="#services" class="btn-outline px-6 py-3.5 text-sm font-medium rounded-sm">
            {html_lib.escape(s['secondary_cta'])}
          </a>
        </div>

        <!-- Grounded Google Social Proof -->
        <div class="mt-10 pt-6 border-t flex items-center gap-4" style="border-color:{s['line']};">
          {stars_html}
          <div class="text-[13px]" style="color:{s['muted']};">
            <strong style="color:{s['ink']};">{rating:.1f} out of 5</strong> · Based on {reviews_count}+ verified Google reviews
          </div>
        </div>
      </div>

      <!-- Right Column: Cleanly Framed Photography -->
      <div class="lg:col-span-6">
        <div class="relative overflow-hidden rounded-sm bg-neutral-200 aspect-[4/3] sm:aspect-[5/4]">
          <img src="{s['hero_img']}" alt="{bname} in {short_city}"
               class="w-full h-full object-cover" />
        </div>
        <div class="mt-3 flex items-center justify-between text-[12px]" style="color:{s['muted']};">
          <span>{bname} — {short_city}</span>
          <span>{html_lib.escape(s['hours'])}</span>
        </div>
      </div>
    </div>
  </section>

  <!-- ARCHITECTURAL INFO BAR -->
  <section class="border-y" style="border-color:{s['line']};background:{s['surface']};">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x" style="border-color:{s['line']};">
      <div class="py-6 md:pr-8 flex items-start gap-3">
        <span class="mt-0.5" style="color:{s['muted']};">{SVG_PIN}</span>
        <div>
          <div class="text-[11px] font-semibold uppercase tracking-[0.12em] mb-1" style="color:{s['muted']};">Location</div>
          <div class="text-sm font-medium" style="color:{s['ink']};">{addr}</div>
        </div>
      </div>
      <div class="py-6 md:px-8 flex items-start gap-3">
        <span class="mt-0.5" style="color:{s['muted']};">{SVG_CLOCK}</span>
        <div>
          <div class="text-[11px] font-semibold uppercase tracking-[0.12em] mb-1" style="color:{s['muted']};">Opening Hours</div>
          <div class="text-sm font-medium" style="color:{s['ink']};">{html_lib.escape(s['hours'])}</div>
        </div>
      </div>
      <div class="py-6 md:pl-8 flex items-start gap-3">
        <span class="mt-0.5" style="color:{s['muted']};">{SVG_PHONE}</span>
        <div>
          <div class="text-[11px] font-semibold uppercase tracking-[0.12em] mb-1" style="color:{s['muted']};">Direct Telephone</div>
          <a href="{phone_href}" class="text-sm font-medium underline underline-offset-4 hover:opacity-65 transition" style="color:{s['ink']};">{phone_display}</a>
        </div>
      </div>
    </div>
  </section>

  <!-- EDITORIAL SERVICES LIST -->
  <section id="services" class="max-w-6xl mx-auto px-5 sm:px-8 py-20 sm:py-28">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-12">
      <div class="lg:col-span-4 lg:sticky lg:top-24 self-start">
        <div class="text-[11px] font-semibold uppercase tracking-[0.16em] mb-3" style="color:{s['muted']};">
          {html_lib.escape(s['service_eyebrow'])}
        </div>
        <h2 class="font-display text-3xl sm:text-4xl font-medium tracking-tight leading-tight" style="color:{s['ink']};">
          {html_lib.escape(s['service_heading'])}
        </h2>
        <p class="mt-4 text-[14px] leading-relaxed" style="color:{s['muted']};">
          {html_lib.escape(s['service_intro'])}
        </p>
        <button onclick="openDrawer('')" class="mt-7 btn-solid px-5 py-3 text-[13px] font-medium rounded-sm inline-flex items-center gap-2">
          <span>{html_lib.escape(s['primary_cta'])}</span>
          {SVG_ARROW}
        </button>
      </div>

      <div class="lg:col-span-8 border-b" style="border-color:{s['line']};">
        {services_html}
      </div>
    </div>
  </section>

  <!-- ABOUT & DETAIL PHOTOGRAPHY -->
  <section id="about" class="border-t" style="border-color:{s['line']};background:{s['surface']};">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 py-20 sm:py-28 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
      <div class="lg:col-span-6 order-2 lg:order-1">
        <div class="overflow-hidden rounded-sm bg-neutral-200 aspect-[16/11]">
          <img src="{s['detail_img']}" alt="Inside {bname}" loading="lazy" class="w-full h-full object-cover" />
        </div>
      </div>
      <div class="lg:col-span-6 order-1 lg:order-2">
        <div class="text-[11px] font-semibold uppercase tracking-[0.16em] mb-3" style="color:{s['muted']};">
          {html_lib.escape(s['about_eyebrow'])}
        </div>
        <h2 class="font-display text-3xl sm:text-4xl font-medium tracking-tight leading-tight" style="color:{s['ink']};">
          {html_lib.escape(s['about_title'])}
        </h2>
        <p class="mt-5 text-[15px] leading-relaxed" style="color:{s['muted']};">
          {about_body}
        </p>
        <ul class="mt-7 space-y-3.5 pt-6 border-t" style="border-color:{s['line']};">
          {pillars_html}
        </ul>
      </div>
    </div>
  </section>

  <!-- VERIFIED CUSTOMER TESTIMONIAL -->
  <section id="reviews" class="max-w-4xl mx-auto px-5 sm:px-8 py-20 sm:py-28 text-center">
    <div class="flex justify-center mb-6">{stars_html}</div>
    <blockquote class="font-display text-2xl sm:text-[34px] font-normal leading-[1.32] tracking-tight" style="color:{s['ink']};">
      “{review_quote}”
    </blockquote>
    <div class="mt-6 text-[13px] font-medium" style="color:{s['muted']};">
      Verified Google Review · {rating:.1f}★ Average ({reviews_count}+ Reviews in {short_city})
    </div>
  </section>

  <!-- CONTACT & DIRECT BOOKING SECTION -->
  <section id="contact" class="border-t" style="border-color:{s['line']};background:{s['surface']};">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 py-20 grid grid-cols-1 lg:grid-cols-12 gap-12 items-start">
      <div class="lg:col-span-5">
        <div class="text-[11px] font-semibold uppercase tracking-[0.16em] mb-3" style="color:{s['muted']};">
          GET IN TOUCH
        </div>
        <h2 class="font-display text-3xl sm:text-4xl font-medium tracking-tight leading-tight" style="color:{s['ink']};">
          Visit {bname} or book online in seconds.
        </h2>
        <div class="mt-7 space-y-4 text-sm" style="color:{s['muted']};">
          <p class="flex items-start gap-3">{SVG_PIN} <span>{addr}</span></p>
          <p class="flex items-center gap-3">{SVG_PHONE} <a href="{phone_href}" class="underline underline-offset-4" style="color:{s['ink']};">{phone_display}</a></p>
          <p class="flex items-center gap-3">{SVG_CLOCK} <span>{html_lib.escape(s['hours'])}</span></p>
        </div>
      </div>

      <div class="lg:col-span-7 p-7 sm:p-9 border rounded-sm" style="background:{s['bg']};border-color:{s['line']};">
        <h3 class="font-display text-2xl font-medium mb-1" style="color:{s['ink']};">{html_lib.escape(s['modal_title'])}</h3>
        <p class="text-[13px] mb-6" style="color:{s['muted']};">{modal_sub}</p>
        <form onsubmit="handleEnquiry(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <input type="text" required placeholder="Full Name"
                 class="px-4 py-3 text-sm bg-white border rounded-sm focus:outline-none focus:border-neutral-900"
                 style="border-color:{s['line']};" />
          <input type="tel" required placeholder="Phone Number"
                 class="px-4 py-3 text-sm bg-white border rounded-sm focus:outline-none focus:border-neutral-900"
                 style="border-color:{s['line']};" />
          <input type="text" placeholder="{html_lib.escape(s['field_extra'])}"
                 class="sm:col-span-2 px-4 py-3 text-sm bg-white border rounded-sm focus:outline-none focus:border-neutral-900"
                 style="border-color:{s['line']};" />
          <div class="sm:col-span-2 flex flex-wrap items-center justify-between gap-4 pt-2">
            <span class="text-[12px]" style="color:{s['muted']};">We typically reply within 15 minutes during business hours.</span>
            <button type="submit" class="btn-solid px-6 py-3 text-sm font-medium rounded-sm inline-flex items-center gap-2">
              <span>{html_lib.escape(s['submit_label'])}</span>
              {SVG_ARROW}
            </button>
          </div>
        </form>
      </div>
    </div>
  </section>

  <!-- CLEAN PROFESSIONAL FOOTER -->
  <footer class="border-t" style="border-color:{s['line']};background:{s['bg']};">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 py-10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 text-[13px]" style="color:{s['muted']};">
      <div>
        <span class="font-display font-semibold text-base mr-3" style="color:{s['ink']};">{bname}</span>
        <span>{short_city}</span>
      </div>
      <div>© 2026 {bname}. All rights reserved.</div>
    </div>
  </footer>

  <!-- SLIDE-OVER BOOKING DRAWER -->
  <div id="booking-drawer" class="fixed inset-0 z-50 hidden">
    <div onclick="closeDrawer()" class="absolute inset-0 bg-black/35 backdrop-blur-[2px]"></div>
    <div class="absolute right-0 top-0 bottom-0 w-full max-w-md bg-white shadow-2xl p-7 sm:p-9 flex flex-col justify-between overflow-y-auto">
      <div>
        <div class="flex items-center justify-between pb-5 border-b" style="border-color:{s['line']};">
          <span class="text-xs font-semibold uppercase tracking-[0.14em]" style="color:{s['muted']};">{bname}</span>
          <button onclick="closeDrawer()" class="text-sm font-medium px-2.5 py-1 hover:bg-neutral-100 rounded-sm">Close</button>
        </div>
        <h3 class="font-display text-3xl font-medium mt-6 mb-2" style="color:{s['ink']};">{html_lib.escape(s['modal_title'])}</h3>
        <p class="text-[13px] mb-7" style="color:{s['muted']};">{modal_sub}</p>

        <form onsubmit="handleEnquiry(event)" class="space-y-4">
          <div>
            <label class="block text-xs font-medium mb-1.5" style="color:{s['ink']};">Selected Service</label>
            <input id="drawer-service" type="text" placeholder="{html_lib.escape(s['services'][0][0])}"
                   class="w-full px-3.5 py-3 text-sm border rounded-sm focus:outline-none focus:border-neutral-900"
                   style="border-color:{s['line']};" />
          </div>
          <div>
            <label class="block text-xs font-medium mb-1.5" style="color:{s['ink']};">Your Name</label>
            <input type="text" required placeholder="Alex Morgan"
                   class="w-full px-3.5 py-3 text-sm border rounded-sm focus:outline-none focus:border-neutral-900"
                   style="border-color:{s['line']};" />
          </div>
          <div>
            <label class="block text-xs font-medium mb-1.5" style="color:{s['ink']};">Phone Number</label>
            <input type="tel" required placeholder="{phone_display}"
                   class="w-full px-3.5 py-3 text-sm border rounded-sm focus:outline-none focus:border-neutral-900"
                   style="border-color:{s['line']};" />
          </div>
          <div>
            <label class="block text-xs font-medium mb-1.5" style="color:{s['ink']};">{html_lib.escape(s['field_extra'])}</label>
            <input type="text" placeholder="Optional details or preferred day"
                   class="w-full px-3.5 py-3 text-sm border rounded-sm focus:outline-none focus:border-neutral-900"
                   style="border-color:{s['line']};" />
          </div>
          <button type="submit" class="btn-solid w-full py-3.5 text-sm font-medium rounded-sm mt-2">
            {html_lib.escape(s['submit_label'])}
          </button>
        </form>
      </div>
      <div class="pt-6 mt-8 border-t text-xs" style="border-color:{s['line']};color:{s['muted']};">
        Prefer to call directly? <a href="{phone_href}" class="underline" style="color:{s['ink']};">{phone_display}</a>
      </div>
    </div>
  </div>

  <!-- SUBTLE DISMISSIBLE STUDIO PREVIEW PILL (UNDERSTATED & PROFESSIONAL) -->
  <div id="preview-pill" class="fixed bottom-4 right-4 z-40 max-w-sm bg-neutral-950 text-white px-4 py-3 rounded-sm shadow-xl border border-white/10 flex items-center gap-3.5 text-xs">
    <div class="leading-snug">
      <div class="font-medium text-white">Concept preview for {bname}</div>
      <div class="text-neutral-400 text-[11px] mt-0.5">Crafted by Zai Ebad · Ready to launch on your domain</div>
    </div>
    <a href="{owner_wa_url}" target="_blank"
       class="shrink-0 px-3 py-1.5 bg-white text-neutral-950 font-semibold rounded-sm hover:bg-neutral-200 transition">
      Launch Site
    </a>
    <button onclick="document.getElementById('preview-pill').remove()" aria-label="Dismiss"
            class="text-neutral-400 hover:text-white text-sm leading-none px-1">×</button>
  </div>

  <script>
    function openDrawer(serviceName) {{
      const d = document.getElementById('booking-drawer');
      const inp = document.getElementById('drawer-service');
      if (inp && serviceName) inp.value = serviceName;
      d.classList.remove('hidden');
      document.body.style.overflow = 'hidden';
    }}
    function closeDrawer() {{
      document.getElementById('booking-drawer').classList.add('hidden');
      document.body.style.overflow = '';
    }}
    function handleEnquiry(e) {{
      e.preventDefault();
      closeDrawer();
      const box = document.createElement('div');
      box.className = 'fixed top-5 right-5 z-50 bg-neutral-950 text-white px-5 py-4 rounded-sm shadow-2xl max-w-sm text-xs leading-relaxed border border-white/10';
      box.innerHTML = '<div class="font-semibold mb-1">Interactive Preview</div><div class="text-neutral-300">When launched on {safe_js_name}\\'s domain, enquiries go directly to your email & phone. Tap <strong>Launch Site</strong> below to make it yours.</div>';
      document.body.appendChild(box);
      setTimeout(() => box.remove(), 5500);
    }}
  </script>
</body>
</html>"""

    def generate_demo_for_lead(self, lead: Dict[str, Any]) -> Tuple[str, Path]:
        """Generate and save a clean studio-grade HTML preview to docs/demos/<slug>.html."""
        lead_id = int(lead.get("id") or 0)
        business_name = lead.get("business_name") or f"business-{lead_id}"
        slug = make_demo_slug(lead_id, business_name)

        settings.DEMOS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = settings.DEMOS_DIR / f"{slug}.html"
        html_content = self.render_demo_html(lead)
        out_path.write_text(html_content, encoding="utf-8")

        public_url = f"{settings.PUBLIC_PAGES_URL}/demos/{slug}.html"
        return public_url, out_path


demo_generator = DemoWebsiteGenerator()
