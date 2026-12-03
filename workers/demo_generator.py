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
        "restaurant", "cafe", "café", "bakery", "coffee", "bistro", "pizza", "grill",
        "food", "bar", "pub", "steakhouse", "lounge", "kitchen", "tea", "sushi",
        "thai", "italian", "mexican", "seafood", "halal", "diner", "roaster", "winer",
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
        "clean", "janitor", "remodel", "contractor", "auto", "repair", "collision",
        "heating", "cooling", "drain", "gas", "garage", "locksmith", "pest",
    )):
        return "home_service"
    return "professional"


# Curated high-resolution, reliable Unsplash photography per niche
NICHE_THEMES: Dict[str, Dict[str, Any]] = {
    "restaurant": {
        "theme_name": "Culinary Luxury",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap",
        "display_font": "'Playfair Display', Georgia, serif",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg_page": "#FAF7F2",
        "bg_surface": "#FFFFFF",
        "bg_dark": "#1C1410",
        "accent": "#C86D2D",
        "accent_hover": "#A85620",
        "accent_soft": "#FDF1E6",
        "text_main": "#1F1916",
        "text_muted": "#6B5E57",
        "hero_img": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1600&q=85",
        "card_imgs": [
            "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=800&q=80",
        ],
        "nav_links": ["Menu", "Reserve Table", "Reviews", "Location"],
        "primary_cta": "Order Direct (0% Fees)",
        "secondary_cta": "Reserve a Table",
        "modal_title": "Direct Commission-Free Order & Table Booking",
        "modal_subtitle": "Orders go straight to your kitchen — zero 30% UberEats / DoorDash fees.",
        "action_label": "Confirm Reservation / Order",
        "section_eyebrow": "CURATED FAVORITES",
        "section_title": "Signature Offerings Crafted Fresh Daily",
        "offerings": [
            ("Chef's Signature Selection", "Prepared daily using locally sourced seasonal ingredients with bold, memorable flavors.", "$24", "Most Popular"),
            ("House Tasting Experience", "Our guests' #1 choice for dinners, date nights, and weekend celebrations.", "$38", "Guest Favorite"),
            ("Artisan Express Pickup", "Skip third-party markups — order direct from your phone and pick up hot in 15 mins.", "$18", "0% App Fees"),
        ],
        "benefits": [
            ("0% Commission Ordering", "Keep 100% of every online order instead of paying 25–30% to delivery apps."),
            ("1-Tap Mobile Table Booking", "Let Google Maps visitors reserve a table in 15 seconds with automatic SMS reminders."),
            ("VIP Loyalty & Repeat Guests", "Capture customer emails & WhatsApp opt-ins to fill slow weeknights automatically."),
        ],
    },
    "medical": {
        "theme_name": "Clinical Luxury",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap",
        "display_font": "'Fraunces', Georgia, serif",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg_page": "#F6FAF9",
        "bg_surface": "#FFFFFF",
        "bg_dark": "#0C2426",
        "accent": "#0F766E",
        "accent_hover": "#115E59",
        "accent_soft": "#E6F5F3",
        "text_main": "#0F1E20",
        "text_muted": "#52686A",
        "hero_img": "https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1600&q=85",
        "card_imgs": [
            "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1579684385127-1ef15d508118?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=800&q=80",
        ],
        "nav_links": ["Treatments", "Patient Care", "Reviews", "Book Visit"],
        "primary_cta": "Book Appointment Online",
        "secondary_cta": "Call Clinic Directly",
        "modal_title": "Instant 24/7 Online Appointment Booking",
        "modal_subtitle": "Patients choose a time slot in 20 seconds — automated SMS confirmations slash no-shows.",
        "action_label": "Request Appointment Slot",
        "section_eyebrow": "PERSONALIZED CARE",
        "section_title": "Modern Treatments Designed Around Your Comfort",
        "offerings": [
            ("Comprehensive Consultation", "Thorough 1-on-1 evaluation with transparent treatment plans and modern diagnostics.", "Book Online", "New Patients"),
            ("Signature Aesthetic & Care", "Gentle, evidence-based treatments tailored for natural, long-lasting results.", "Most Requested", "Top Rated"),
            ("Same-Week Priority Visits", "Fast online scheduling with zero phone tag and instant digital intake forms.", "Fast Access", "24/7 Booking"),
        ],
        "benefits": [
            ("24/7 Self-Service Booking", "Convert after-hours mobile searchers into booked patients while your front desk sleeps."),
            ("Automated No-Show Reminders", "Instant SMS & email confirmations reduce missed appointments by up to 40%."),
            ("Premium Trust & Authority", "Showcase your Google reviews, specialists, and care standards with a calming, luxury UI."),
        ],
    },
    "salon": {
        "theme_name": "Editorial Chic",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap",
        "display_font": "'Cormorant Garamond', Georgia, serif",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg_page": "#FBF8F7",
        "bg_surface": "#FFFFFF",
        "bg_dark": "#1B1618",
        "accent": "#9D4E6D",
        "accent_hover": "#7D3B55",
        "accent_soft": "#F9EDF2",
        "text_main": "#1E191B",
        "text_muted": "#6B5E63",
        "hero_img": "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1600&q=85",
        "card_imgs": [
            "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?auto=format&fit=crop&w=800&q=80",
        ],
        "nav_links": ["Services", "Lookbook", "Reviews", "Book Now"],
        "primary_cta": "Book Your Appointment",
        "secondary_cta": "Explore Services",
        "modal_title": "1-Tap Salon Appointment Booking",
        "modal_subtitle": "Clients book right from Instagram & Google Maps — no DMs missed, no deposit hassle.",
        "action_label": "Reserve My Chair",
        "section_eyebrow": "SIGNATURE MENU",
        "section_title": "Bespoke Styling & Self-Care Experiences",
        "offerings": [
            ("Signature Cut & Blowout", "Precision tailoring, relaxing wash ritual, and camera-ready finish.", "From $75", "Bestseller"),
            ("Dimensional Color & Gloss", "Custom balayage, highlights, and bond-protecting luxury gloss.", "From $165", "Signature"),
            ("Luxury Restorative Ritual", "Deep hydration & scalp rejuvenation designed to restore natural shine.", "From $95", "VIP Favorite"),
        ],
        "benefits": [
            ("Instagram-to-Chair Booking", "Turn profile visitors into confirmed bookings in 3 taps directly on mobile."),
            ("Deposit & Cancellation Guard", "Protect stylists' calendars from last-minute cancellations with automated reminders."),
            ("Editorial Portfolio Showcase", "Highlight your best transformations alongside real 5-star Google client reviews."),
        ],
    },
    "home_service": {
        "theme_name": "Trusted Authority",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap",
        "display_font": "'Space Grotesk', system-ui, sans-serif",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg_page": "#F4F6FA",
        "bg_surface": "#FFFFFF",
        "bg_dark": "#0F172A",
        "accent": "#D97706",
        "accent_hover": "#B45309",
        "accent_soft": "#FEF3C7",
        "text_main": "#0F172A",
        "text_muted": "#475569",
        "hero_img": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1600&q=85",
        "card_imgs": [
            "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1581094794329-c8112a89af12?auto=format&fit=crop&w=800&q=80",
        ],
        "nav_links": ["Services", "Instant Quote", "Reviews", "Emergency Call"],
        "primary_cta": "Get Instant Free Quote",
        "secondary_cta": "24/7 Emergency Dispatch",
        "modal_title": "60-Second Instant Estimate & Dispatch Request",
        "modal_subtitle": "Leads hit your phone via WhatsApp & SMS in 2 seconds so you beat competitors to every job.",
        "action_label": "Request Fast Callback",
        "section_eyebrow": "LICENSED & INSURED PROS",
        "section_title": "Fast, Reliable Service Backed by Upfront Pricing",
        "offerings": [
            ("Same-Day Emergency Repair", "Rapid local dispatch with fully stocked trucks and transparent upfront quotes.", "Fast Dispatch", "24/7 Available"),
            ("Full System Upgrade & Install", "High-efficiency installations completed cleanly, on schedule, and warranty-backed.", "Free Estimate", "Guaranteed"),
            ("Preventative Inspection & Tune-Up", "Catch expensive breakdowns early with our thorough multi-point safety check.", "Flat Rate", "Most Popular"),
        ],
        "benefits": [
            ("Instant Mobile Quote Capture", "Homeowners tap once to send job details + photos directly to your WhatsApp/SMS."),
            ("Local Google Maps Domination", "Lightning-fast (<1.2s) mobile site built to convert urgent local search traffic."),
            ("Trust That Wins Bigger Jobs", "Prominent 5-star reviews, guarantees, and upfront pricing convert 2x more estimates."),
        ],
    },
    "professional": {
        "theme_name": "Executive Modern",
        "fonts_url": "https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap",
        "display_font": "'DM Serif Display', Georgia, serif",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg_page": "#F8FAFC",
        "bg_surface": "#FFFFFF",
        "bg_dark": "#0F172A",
        "accent": "#4F46E5",
        "accent_hover": "#4338CA",
        "accent_soft": "#EEF2FF",
        "text_main": "#0F172A",
        "text_muted": "#475569",
        "hero_img": "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1600&q=85",
        "card_imgs": [
            "https://images.unsplash.com/photo-1556761175-b413da4baf72?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1497215842964-222b430dc094?auto=format&fit=crop&w=800&q=80",
        ],
        "nav_links": ["Expertise", "Client Results", "Reviews", "Consultation"],
        "primary_cta": "Book Free Consultation",
        "secondary_cta": "Explore Services",
        "modal_title": "Schedule Your Private Consultation",
        "modal_subtitle": "Prospective clients book directly into your calendar with pre-qualified project details.",
        "action_label": "Confirm Consultation Request",
        "section_eyebrow": "CLIENT-FIRST EXCELLENCE",
        "section_title": "Tailored Solutions Built for Measurable Results",
        "offerings": [
            ("Strategic Advisory & Assessment", "Clear, senior-level roadmap tailored to your exact goals and local market.", "Free Intro Call", "Recommended"),
            ("Dedicated Full-Service Execution", "Hands-on specialists delivering reliable outcomes with transparent communication.", "Custom Scope", "Most Popular"),
            ("Priority Ongoing Partnership", "Direct access to our experienced team whenever new opportunities arise.", "Retainer / VIP", "Trusted"),
        ],
        "benefits": [
            ("Instant Credibility on Mobile", "First impressions happen in 3 seconds — convert high-value prospects effortlessly."),
            ("Automated Consultation Funnel", "Qualify leads and schedule calls 24/7 without endless back-and-forth emails."),
            ("Direct WhatsApp & Live Inquiry", "Capture urgent inquiries immediately while prospects are actively comparing options."),
        ],
    },
}


class DemoWebsiteGenerator:
    """
    Zero-Cost, Agency-Grade Niche Website Prototype Generator:
    Generates bespoke, interactive, responsive HTML demo websites for every scraped lead
    and publishes them to docs/demos/<slug>.html (live on GitHub Pages!).
    Uses 0 extra LLM tokens/credits per demo.
    """

    def get_public_demo_url(self, lead_id: int, business_name: str) -> str:
        slug = make_demo_slug(lead_id, business_name)
        return f"{settings.PUBLIC_PAGES_URL}/demos/{slug}.html"

    def render_demo_html(self, lead: Dict[str, Any]) -> str:
        bname_raw = (lead.get("business_name") or "Your Business").strip()
        cat_raw = (lead.get("category") or "Local Business").strip()
        loc_raw = (lead.get("location") or "Your Area").strip()
        addr_raw = (lead.get("address") or loc_raw).strip()
        phone_raw = (lead.get("phone") or "").strip()
        rating = float(lead.get("rating") or 4.8)
        reviews_count = int(lead.get("reviews_count") or 48)
        snippet_raw = (lead.get("reviews_snippet") or "").strip()
        buying_signal = (lead.get("buying_signal") or "").strip()

        niche = detect_niche(cat_raw, bname_raw)
        t = NICHE_THEMES[niche]

        bname = html_lib.escape(bname_raw)
        cat = html_lib.escape(cat_raw)
        loc = html_lib.escape(loc_raw)
        addr = html_lib.escape(addr_raw)
        phone = html_lib.escape(phone_raw or "Direct Line Available")
        phone_digits = re.sub(r"\D", "", phone_raw)
        phone_href = f"tel:{phone_digits}" if phone_digits else "#book-modal"

        short_city = html_lib.escape(loc_raw.split(",")[0].strip() or "Your City")
        review_quote = html_lib.escape(
            snippet_raw
            if len(snippet_raw) > 25
            else f"Hands down the best {cat_raw.lower()} experience in {loc_raw.split(',')[0].strip()}. Friendly team, outstanding quality, and attention to every detail!"
        )

        # Owner claim WhatsApp link (goes to Zai Ebad!)
        owner_wa_digits = re.sub(r"\D", "", settings.AGENCY_OWNER_WHATSAPP or "+923293246454")
        claim_msg = quote(
            f"Hi Zai! I just viewed the custom website demo you created for {bname_raw} and would love to discuss putting it live for our business."
        )
        owner_wa_url = f"https://wa.me/{owner_wa_digits}?text={claim_msg}"
        owner_email_url = (
            f"mailto:{html_lib.escape(settings.GMAIL_ADDRESS)}"
            f"?subject={quote(f'Live Website Demo for {bname_raw}')}"
            f"&body={quote(f'Hi Zai, I checked out the custom demo for {bname_raw} and would like to talk about launching it on our domain.')}"
        )

        # Build offerings cards
        offerings_html = ""
        for idx, (title, desc, price, badge) in enumerate(t["offerings"]):
            img_url = t["card_imgs"][idx % len(t["card_imgs"])]
            offerings_html += f"""
            <article class="group rounded-3xl overflow-hidden bg-white border border-black/5 shadow-sm hover:shadow-xl transition-all duration-300 flex flex-col">
              <div class="relative h-52 overflow-hidden bg-slate-200">
                <img src="{img_url}" alt="{html_lib.escape(title)}" loading="lazy"
                     class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                <span class="absolute top-4 left-4 px-3 py-1 rounded-full text-[11px] font-bold tracking-wide bg-white/95 text-slate-900 shadow-sm">
                  {html_lib.escape(badge)}
                </span>
              </div>
              <div class="p-6 flex-1 flex flex-col justify-between">
                <div>
                  <div class="flex items-start justify-between gap-3 mb-2">
                    <h3 class="text-xl font-bold leading-snug" style="font-family:{t['display_font']};color:{t['text_main']};">
                      {html_lib.escape(title)}
                    </h3>
                    <span class="shrink-0 text-sm font-extrabold px-2.5 py-1 rounded-lg" style="background:{t['accent_soft']};color:{t['accent']};">
                      {html_lib.escape(price)}
                    </span>
                  </div>
                  <p class="text-sm leading-relaxed" style="color:{t['text_muted']};">
                    {html_lib.escape(desc)}
                  </p>
                </div>
                <button onclick="openBookingModal('{html_lib.escape(title)}')"
                        class="mt-5 w-full py-2.5 px-4 rounded-xl text-xs font-bold transition border"
                        style="border-color:{t['accent']}33;color:{t['accent']};background:{t['accent_soft']}66;"
                        onmouseover="this.style.background='{t['accent']}';this.style.color='#fff';"
                        onmouseout="this.style.background='{t['accent_soft']}66';this.style.color='{t['accent']}';">
                  Select &amp; Book →
                </button>
              </div>
            </article>
            """

        benefits_html = ""
        for idx, (b_title, b_desc) in enumerate(t["benefits"]):
            benefits_html += f"""
            <div class="p-7 rounded-3xl bg-white border border-black/5 shadow-sm">
              <div class="w-11 h-11 rounded-2xl flex items-center justify-center font-extrabold text-sm mb-5"
                   style="background:{t['accent_soft']};color:{t['accent']};">
                0{idx + 1}
              </div>
              <h3 class="text-lg font-bold mb-2" style="color:{t['text_main']};">{html_lib.escape(b_title)}</h3>
              <p class="text-sm leading-relaxed" style="color:{t['text_muted']};">{html_lib.escape(b_desc)}</p>
            </div>
            """

        nav_html = "".join(
            f'<a href="#{anchor}" class="text-sm font-semibold hover:opacity-75 transition">{html_lib.escape(lbl)}</a>'
            for lbl, anchor in zip(t["nav_links"], ["offerings", "why-us", "reviews", "location"])
        )

        # Subtle audit insight pill for the owner preview bar
        signal_pill = (
            f'<span class="hidden md:inline-flex items-center px-2.5 py-1 rounded-full bg-amber-400/20 text-amber-200 text-[11px] font-bold">{html_lib.escape(buying_signal)}</span>'
            if buying_signal
            else ""
        )

        return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{bname} — {cat} in {short_city} | Custom Website Preview</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{t['fonts_url']}" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{
      font-family: {t['body_font']};
      background-color: {t['bg_page']};
      color: {t['text_main']};
      padding-bottom: 92px;
    }}
    .display-font {{ font-family: {t['display_font']}; }}
    .btn-primary {{
      background-color: {t['accent']};
      color: #ffffff;
      transition: all 0.2s ease;
    }}
    .btn-primary:hover {{
      background-color: {t['accent_hover']};
      transform: translateY(-1px);
    }}
  </style>
</head>
<body class="antialiased">

  <!-- TOP NAVIGATION -->
  <nav class="sticky top-0 z-40 backdrop-blur-md bg-white/85 border-b border-black/5">
    <div class="max-w-6xl mx-auto px-5 h-18 py-3.5 flex items-center justify-between gap-4">
      <a href="#" class="flex items-center gap-2.5 min-w-0">
        <span class="w-9 h-9 rounded-xl flex items-center justify-center font-extrabold text-white text-sm shrink-0 shadow-sm"
              style="background:{t['accent']};">
          {html_lib.escape(bname_raw[:2].upper())}
        </span>
        <div class="min-w-0">
          <div class="font-extrabold text-base tracking-tight truncate" style="color:{t['text_main']};">{bname}</div>
          <div class="text-[11px] font-medium truncate" style="color:{t['text_muted']};">{short_city} • ★ {rating:.1f}</div>
        </div>
      </a>

      <div class="hidden md:flex items-center gap-7" style="color:{t['text_main']};">
        {nav_html}
      </div>

      <div class="flex items-center gap-2.5 shrink-0">
        <a href="{phone_href}" class="hidden sm:inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold border border-black/10 hover:bg-black/5 transition">
          📞 {phone}
        </a>
        <button onclick="openBookingModal('')" class="btn-primary px-4 py-2.5 rounded-xl text-xs font-extrabold shadow-sm">
          {html_lib.escape(t['primary_cta'])}
        </button>
      </div>
    </div>
  </nav>

  <!-- HERO SECTION -->
  <header class="relative overflow-hidden" style="background:{t['bg_dark']};">
    <div class="absolute inset-0">
      <img src="{t['hero_img']}" alt="{bname}" class="w-full h-full object-cover opacity-35" />
      <div class="absolute inset-0 bg-gradient-to-t from-black/85 via-black/55 to-black/40"></div>
    </div>

    <div class="relative max-w-6xl mx-auto px-5 py-20 md:py-28 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-8 text-white">
        <div class="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-white/15 text-xs font-semibold text-amber-300 mb-6">
          <span>★★★★★</span>
          <span class="text-white">{rating:.1f} Rated on Google ({reviews_count}+ Verified Reviews) • {short_city}</span>
        </div>

        <h1 class="display-font text-4xl sm:text-5xl lg:text-6xl font-bold leading-[1.08] tracking-tight text-white">
          {short_city}'s Favorite <span style="color:#FBBF24;">{cat}</span> Experience — Now Effortless Online.
        </h1>

        <p class="mt-5 text-base sm:text-lg text-slate-200 max-w-2xl leading-relaxed">
          Welcome to <strong class="text-white">{bname}</strong>. Discover our full offerings, read verified local reviews, and book or order directly from your phone in seconds — with instant confirmation.
        </p>

        <div class="mt-8 flex flex-wrap items-center gap-3.5">
          <button onclick="openBookingModal('')"
                  class="btn-primary px-7 py-4 rounded-2xl text-sm font-extrabold shadow-lg">
            {html_lib.escape(t['primary_cta'])} →
          </button>
          <a href="#offerings"
             class="px-7 py-4 rounded-2xl text-sm font-bold bg-white/10 hover:bg-white/20 text-white border border-white/20 backdrop-blur-md transition">
            {html_lib.escape(t['secondary_cta'])}
          </a>
        </div>

        <div class="mt-10 grid grid-cols-3 gap-4 max-w-lg pt-6 border-t border-white/15">
          <div>
            <div class="text-2xl font-extrabold text-white">{rating:.1f}★</div>
            <div class="text-xs text-slate-300 mt-0.5">Google Rating</div>
          </div>
          <div>
            <div class="text-2xl font-extrabold text-white">{reviews_count}+</div>
            <div class="text-xs text-slate-300 mt-0.5">Happy Customers</div>
          </div>
          <div>
            <div class="text-2xl font-extrabold text-white">&lt; 1.2s</div>
            <div class="text-xs text-slate-300 mt-0.5">Mobile Load Speed</div>
          </div>
        </div>
      </div>

      <!-- FLOATING QUICK ACTION CARD -->
      <div class="lg:col-span-4">
        <div class="rounded-3xl bg-white p-6 shadow-2xl border border-white/20">
          <div class="text-xs font-extrabold uppercase tracking-wider mb-1" style="color:{t['accent']};">
            INSTANT MOBILE ACCESS
          </div>
          <h2 class="display-font text-2xl font-bold mb-2" style="color:{t['text_main']};">
            Quick Request for {bname}
          </h2>
          <p class="text-xs mb-5" style="color:{t['text_muted']};">
            Experience how fast your customers can book or inquire on mobile:
          </p>
          <form onsubmit="handleDemoSubmit(event)" class="space-y-3">
            <input type="text" required placeholder="Your Name"
                   class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm focus:outline-none focus:ring-2" />
            <input type="tel" required placeholder="Phone / WhatsApp Number"
                   class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm focus:outline-none focus:ring-2" />
            <select class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm">
              <option>{html_lib.escape(t['offerings'][0][0])}</option>
              <option>{html_lib.escape(t['offerings'][1][0])}</option>
              <option>{html_lib.escape(t['offerings'][2][0])}</option>
            </select>
            <button type="submit" class="btn-primary w-full py-3.5 rounded-xl text-sm font-extrabold shadow-md">
              {html_lib.escape(t['action_label'])}
            </button>
          </form>
          <p class="text-[11px] text-center mt-3" style="color:{t['text_muted']};">
            🔒 Instant confirmation sent via SMS &amp; Email
          </p>
        </div>
      </div>
    </div>
  </header>

  <!-- FEATURED OFFERINGS -->
  <section id="offerings" class="max-w-6xl mx-auto px-5 py-20">
    <div class="text-center max-w-2xl mx-auto mb-12">
      <div class="text-xs font-extrabold uppercase tracking-[0.18em] mb-2" style="color:{t['accent']};">
        {html_lib.escape(t['section_eyebrow'])}
      </div>
      <h2 class="display-font text-3xl sm:text-4xl font-bold tracking-tight" style="color:{t['text_main']};">
        {html_lib.escape(t['section_title'])}
      </h2>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-7">
      {offerings_html}
    </div>
  </section>

  <!-- WHY CUSTOMERS LOVE THIS UPGRADE -->
  <section id="why-us" class="py-16 border-y border-black/5 bg-white/60">
    <div class="max-w-6xl mx-auto px-5">
      <div class="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-10">
        <div>
          <div class="text-xs font-extrabold uppercase tracking-[0.18em] mb-2" style="color:{t['accent']};">
            BUILT FOR CONVERSION
          </div>
          <h2 class="display-font text-3xl font-bold" style="color:{t['text_main']};">
            Why Local Customers Choose {bname}
          </h2>
        </div>
        <button onclick="openBookingModal('')" class="btn-primary px-5 py-3 rounded-xl text-xs font-extrabold self-start">
          Try Interactive Booking Flow →
        </button>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        {benefits_html}
      </div>
    </div>
  </section>

  <!-- VERIFIED GOOGLE REVIEW SPOTLIGHT -->
  <section id="reviews" class="max-w-5xl mx-auto px-5 py-20">
    <div class="rounded-[2rem] p-8 sm:p-12 text-center shadow-sm border border-black/5" style="background:{t['bg_surface']};">
      <div class="text-amber-400 text-2xl tracking-widest mb-4">★★★★★</div>
      <blockquote class="display-font text-2xl sm:text-3xl font-semibold leading-snug max-w-3xl mx-auto" style="color:{t['text_main']};">
        “{review_quote}”
      </blockquote>
      <div class="mt-6 text-sm font-bold" style="color:{t['accent']};">
        Verified Google Customer • {rating:.1f}★ Average across {reviews_count}+ Reviews
      </div>
    </div>
  </section>

  <!-- LOCATION & CONTACT CARD -->
  <section id="location" class="max-w-6xl mx-auto px-5 pb-20">
    <div class="rounded-[2rem] p-8 sm:p-12 text-white grid grid-cols-1 md:grid-cols-2 gap-8 items-center"
         style="background:{t['bg_dark']};">
      <div>
        <div class="text-xs font-extrabold uppercase tracking-[0.18em] text-amber-300 mb-2">VISIT OR CONTACT US</div>
        <h2 class="display-font text-3xl sm:text-4xl font-bold mb-4">{bname}</h2>
        <div class="space-y-3 text-sm text-slate-300">
          <p>📍 <strong class="text-white">Address:</strong> {addr}</p>
          <p>📞 <strong class="text-white">Phone:</strong> <a href="{phone_href}" class="underline text-amber-300">{phone}</a></p>
          <p>⭐ <strong class="text-white">Reputation:</strong> {rating:.1f} Stars ({reviews_count}+ Verified Reviews)</p>
        </div>
      </div>
      <div class="flex flex-col sm:flex-row md:flex-col lg:flex-row gap-3 md:justify-end">
        <button onclick="openBookingModal('')" class="btn-primary px-6 py-4 rounded-2xl text-sm font-extrabold">
          {html_lib.escape(t['primary_cta'])}
        </button>
        <a href="{phone_href}" class="px-6 py-4 rounded-2xl text-sm font-bold bg-white/10 hover:bg-white/20 text-white text-center border border-white/15 transition">
          📞 Call Now
        </a>
      </div>
    </div>
  </section>

  <!-- INTERACTIVE DEMO MODAL -->
  <div id="book-modal" class="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm hidden items-center justify-center p-4">
    <div class="bg-white rounded-3xl max-w-md w-full p-7 shadow-2xl relative">
      <button onclick="closeBookingModal()" class="absolute top-5 right-5 w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 font-bold text-xs">✕</button>
      <div class="text-[11px] font-extrabold uppercase tracking-wider mb-1" style="color:{t['accent']};">INTERACTIVE PREVIEW</div>
      <h3 class="display-font text-2xl font-bold mb-1" style="color:{t['text_main']};">{html_lib.escape(t['modal_title'])}</h3>
      <p class="text-xs mb-5" style="color:{t['text_muted']};">{html_lib.escape(t['modal_subtitle'])}</p>
      <form onsubmit="handleDemoSubmit(event)" class="space-y-3">
        <input id="modal-service" type="text" placeholder="Selected Service" class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm font-semibold" />
        <input type="text" required placeholder="Customer Full Name" class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm" />
        <input type="tel" required placeholder="Mobile Number (for SMS Confirmation)" class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm" />
        <input type="date" class="w-full px-3.5 py-2.5 rounded-xl bg-slate-50 border border-slate-200 text-sm" />
        <button type="submit" class="btn-primary w-full py-3.5 rounded-xl text-sm font-extrabold">
          {html_lib.escape(t['action_label'])}
        </button>
      </form>
    </div>
  </div>

  <!-- FLOATING CREATOR CLAIM BAR (CONVERTS BUSINESS OWNER INTO PAYING CLIENT!) -->
  <div class="fixed bottom-0 inset-x-0 z-50 bg-slate-950/95 backdrop-blur-md border-t border-white/10 text-white px-4 py-3 shadow-2xl">
    <div class="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
      <div class="flex items-center gap-3 text-center sm:text-left">
        <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse shrink-0 hidden sm:inline-block"></span>
        <div class="text-xs sm:text-sm">
          <span class="font-bold text-white">Custom Website Preview for {bname}</span>
          <span class="text-slate-400 hidden md:inline"> • Designed by Zai Ebad (Launch on your domain in 48h)</span>
        </div>
        {signal_pill}
      </div>
      <div class="flex items-center gap-2 shrink-0">
        <a href="{owner_wa_url}" target="_blank"
           class="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-extrabold text-xs transition shadow-md">
          💬 Claim This Website (WhatsApp)
        </a>
        <a href="{owner_email_url}"
           class="px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white font-bold text-xs border border-white/15 transition">
          📧 Email Zai
        </a>
      </div>
    </div>
  </div>

  <script>
    function openBookingModal(serviceName) {{
      const modal = document.getElementById('book-modal');
      const inp = document.getElementById('modal-service');
      if (inp && serviceName) inp.value = serviceName;
      modal.classList.remove('hidden');
      modal.classList.add('flex');
    }}
    function closeBookingModal() {{
      const modal = document.getElementById('book-modal');
      modal.classList.add('hidden');
      modal.classList.remove('flex');
    }}
    function handleDemoSubmit(e) {{
      e.preventDefault();
      closeBookingModal();
      alert('✨ Demo Preview! When we launch this site on {bname_raw.replace("'", "")}\\'s domain, every booking & order goes straight to your phone/email with 0% commission. Tap "Claim This Website" below to get started!');
    }}
  </script>
</body>
</html>"""

    def generate_demo_for_lead(self, lead: Dict[str, Any]) -> Tuple[str, Path]:
        """Generate and save a static HTML live demo page to docs/demos/<slug>.html and return (public_url, file_path)."""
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
