"""
Autonomous Creative Director & Product-Specific Scrollytelling Engine.

Combines:
1. Industry- & Brand-Tailored Creative Direction (palette, typography, lighting, copy, section rhythm)
   so every business receives a bespoke design system instead of generic cookie-cutter dark mode.
2. Scroll-Driven HTML5 <canvas> Exploded-View Scrollytelling (400vh sticky viewport, preloader gate,
   72-frame damped scroll interpolation, 0% / 30% / 60% / 90% story milestones, contain scaling,
   and seamless background blending).
3. Complete Conversion-Focused Landing Experience (bento architecture, verified Google review proof,
   interactive booking/order drawer, and Next.js 14 App Router component export support).
"""

import html as html_lib
import re
from typing import Any, Dict, List, Optional, Tuple


# -----------------------------------------------------------------------------
# INDUSTRY CREATIVE DIRECTION MATRIX
# Deliberately varies light/editorial vs dark/studio aesthetics to fit each brand.
# -----------------------------------------------------------------------------
CREATIVE_PROFILES: Dict[str, Dict[str, Any]] = {
    "fine_dining": {
        "key": "fine_dining",
        "mode": "dark",
        "bg_hex": "#090807",
        "surface_hex": "#14110F",
        "surface_alt_hex": "#1C1714",
        "border_hex": "rgba(212, 163, 89, 0.22)",
        "text_primary": "#F6F1EA",
        "text_muted": "#B5ACA1",
        "accent_hex": "#D4A359",
        "accent_contrast": "#090807",
        "rim_hex": "#F59E0B",
        "display_font": "Playfair Display",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Playfair+Display:ital,wght@0,500;0,700;1,500&display=swap",
        "aesthetic_label": "Editorial Nocturne Gastronomy",
        "product_name": "Signature Tasting Course & Direct Table Engine",
        "start_image": "culinary_start.webp",
        "exploded_image": "culinary_exploded.webp",
        "layers": [
            {"code": "LYR-01", "name": "Foraged Finish & Aroma", "spec": "Black truffle shavings & cold-pressed Tuscan olive emulsion", "color": "#D4A359"},
            {"code": "LYR-02", "name": "Artisan Reduction Core", "spec": "24-month aged Parmigiano & slow-simmered heritage glaze", "color": "#E5B973"},
            {"code": "LYR-03", "name": "Hand-Cut Pasta Matrix", "spec": "Bronze-die stone-ground semolina rolled fresh every morning", "color": "#C98D46"},
            {"code": "LYR-04", "name": "Kiln-Fired Ceramic Vessel", "spec": "Thermal-retaining matte stoneware + 0% commission direct ordering", "color": "#5C4E41"},
        ],
        "hero_kicker": "Culinary Craftsmanship & Direct Reservations",
        "hero_headline": "Every Course. Engineered for Emotion.",
        "story_30_title": "Deconstructed to Pure Technique",
        "story_30_body": "From hand-rolled dough to finishing oil, every element arrives at peak temperature—now mirrored by an equally refined direct booking & zero-commission ordering experience.",
        "story_60_title": "Zero Middlemen. 100% Guest Ownership.",
        "story_60_body": "Stop surrendering 25% of every takeout order and diner relationship to third-party delivery apps. Own your reservations, specials, and repeat guests directly.",
        "story_90_title": "Ready to Serve {bname} Online.",
        "cta_primary": "Reserve a Table / Order Direct",
        "cta_secondary": "Explore Tasting Menu",
        "services": [
            ("Direct Commission-Free Ordering", "Keep 100% of every takeout & catering check with instant kitchen & SMS alerts."),
            ("1-Tap Table Reservations", "Frictionless mobile table booking synced with private dining & chef tasting menus."),
            ("Chef's Seasonal Showcase", "Editorial visual storytelling that converts local Google searchers into tonight's covers."),
            ("VIP Repeat Diner Club", "Automated birthday & seasonal tasting invites that turn first-time diners into regulars."),
        ],
    },
    "coffee_bakery": {
        "key": "coffee_bakery",
        "mode": "light",
        "bg_hex": "#F6EFE6",
        "surface_hex": "#FFFFFF",
        "surface_alt_hex": "#EDE3D5",
        "border_hex": "rgba(35, 23, 16, 0.14)",
        "text_primary": "#231710",
        "text_muted": "#6B5B50",
        "accent_hex": "#B84A27",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#D97706",
        "display_font": "Fraunces",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
        "aesthetic_label": "Warm Artisan Patisserie & Roastery",
        "product_name": "Precision Espresso & Morning Bake Architecture",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "EXT-01", "name": "Microfoam & Crema Crown", "spec": "9-bar velvet extraction calibrated to 93°C thermal stability", "color": "#D97706"},
            {"code": "EXT-02", "name": "Single-Origin Roast Core", "spec": "Small-batch washed Ethiopian & Colombian heirloom beans", "color": "#92400E"},
            {"code": "EXT-03", "name": "Laminated Butter Layers", "spec": "72-hour cold-fermented sourdough & cultured French butter", "color": "#B84A27"},
            {"code": "EXT-04", "name": "Express Mobile Pickup", "spec": "Skip-the-line morning pre-order & digital pastry box checkout", "color": "#3F2A1D"},
        ],
        "hero_kicker": "Small-Batch Craft & Morning Pre-Orders",
        "hero_headline": "Crafted Fresh. Ordered in Seconds.",
        "story_30_title": "Precision in Every Layer",
        "story_30_body": "Just like laminated pastry and 9-bar espresso extraction, a great neighborhood cafe deserves a digital storefront that feels warm, tactile, and effortless.",
        "story_60_title": "Morning Rush, Automated.",
        "story_60_body": "Let commuters pre-order espresso flights and pastry boxes in two taps—zero app commissions, instant pickup slots, and automated loyalty stamps.",
        "story_90_title": "Taste {bname} Without the Wait.",
        "cta_primary": "Pre-Order Pickup Now",
        "cta_secondary": "View Daily Bake List",
        "services": [
            ("Express Morning Pre-Order", "Let busy commuters order coffee & pastries before they leave home—zero line friction."),
            ("Custom Cake & Catering Requests", "Structured celebration & office pastry box forms that capture high-ticket orders 24/7."),
            ("Digital Roast & Menu Showcase", "Rich mobile menu highlighting allergens, seasonal drinks, and single-origin drops."),
            ("Neighborhood Loyalty Engine", "Turn daily coffee runs into recurring subscribers with automated perk notifications."),
        ],
    },
    "dental": {
        "key": "dental",
        "mode": "light",
        "bg_hex": "#F3F2ED",
        "surface_hex": "#FFFFFF",
        "surface_alt_hex": "#EAE7DF",
        "border_hex": "rgba(19, 27, 46, 0.12)",
        "text_primary": "#131B2E",
        "text_muted": "#525B70",
        "accent_hex": "#0D9488",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#0EA5E9",
        "display_font": "Cormorant Garamond",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
        "aesthetic_label": "Serene Porcelain Clinical Studio",
        "product_name": "3D Digital Smile & Zirconia Implant System",
        "start_image": "dental_start.webp",
        "exploded_image": "dental_exploded.webp",
        "layers": [
            {"code": "DNT-01", "name": "Translucent Zirconia Enamel", "spec": "Hand-layered monolithic ceramic matched to natural light refraction", "color": "#0EA5E9"},
            {"code": "DNT-02", "name": "3D CBCT Digital Fit Core", "spec": "Sub-20 micron intraoral scan eliminating messy putty impressions", "color": "#0D9488"},
            {"code": "DNT-03", "name": "Custom Titanium Abutment", "spec": "Precision-milled collar engineered for zero gum irritation", "color": "#64748B"},
            {"code": "DNT-04", "name": "Biocompatible Root Fixture", "spec": "Guided placement architecture with 24/7 online patient scheduling", "color": "#1E293B"},
        ],
        "hero_kicker": "Gentle Digital Dentistry & Patient Serenity",
        "hero_headline": "Precision Smiles. Zero Clinic Anxiety.",
        "story_30_title": "Engineered Down to the Micron",
        "story_30_body": "Modern patients expect clarity before they sit in the chair. Reveal your 3D diagnostics, gentle technology, and transparent care plans cleanly.",
        "story_60_title": "Every Layer Built for Comfort",
        "story_60_body": "Capture high-value implant, aligner, and cosmetic inquiries after clinic hours with 24/7 mobile self-scheduling and automated SMS reminders.",
        "story_90_title": "Book Your Visit at {bname}.",
        "cta_primary": "Book Appointment Online",
        "cta_secondary": "Explore Treatments",
        "services": [
            ("24/7 Self-Serve Patient Booking", "Patients searching at night lock in checkups or emergency slots without waiting for front desk."),
            ("Cosmetic & Aligner Lead Funnels", "Dedicated visual explainers for whitening, veneers, and clear aligners that convert consultations."),
            ("SSL & HIPAA-Ready Trust Polish", "Eliminate browser 'Not Secure' warnings and win immediate confidence from new families."),
            ("Automated No-Show Reduction", "Instant calendar confirmations and reminders that keep every hygiene & doctor chair filled."),
        ],
    },
    "medspa": {
        "key": "medspa",
        "mode": "light",
        "bg_hex": "#F9F5F0",
        "surface_hex": "#FFFFFF",
        "surface_alt_hex": "#EFE7DE",
        "border_hex": "rgba(30, 23, 21, 0.12)",
        "text_primary": "#1E1715",
        "text_muted": "#6D5D55",
        "accent_hex": "#B47B63",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#D4A373",
        "display_font": "Cormorant Garamond",
        "body_font": "DM Sans",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,500&family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap",
        "aesthetic_label": "Quiet Luxury Aesthetic Atelier",
        "product_name": "Cellular Renewal & Clinical Precision System",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "SPA-01", "name": "Precision Applicator Tip", "spec": "Targeted dermal delivery calibrated for balanced natural symmetry", "color": "#D4A373"},
            {"code": "SPA-02", "name": "Bio-Peptide Active Serum", "spec": "Medical-grade hyaluronic & collagen synthesis matrix", "color": "#B47B63"},
            {"code": "SPA-03", "name": "Thermal Calibration Chamber", "spec": "Comfort-controlled laser & microneedling wavelength optics", "color": "#8C5E4A"},
            {"code": "SPA-04", "name": "Private VIP Concierge Flow", "spec": "Instant treatment pairing & recurring membership booking", "color": "#2E231F"},
        ],
        "hero_kicker": "Aesthetic Medicine & Restorative Rituals",
        "hero_headline": "Subtle Science. Luminous Confidence.",
        "story_30_title": "Formulated for Natural Harmony",
        "story_30_body": "Discerning aesthetic clients judge your clinical precision within three seconds of opening your site on mobile.",
        "story_60_title": "Effortless Midnight Bookings",
        "story_60_body": "Turn Instagram profile visitors into booked facials, laser packages, and injectable consultations with a serene, mobile-first booking experience.",
        "story_90_title": "Begin Your Ritual at {bname}.",
        "cta_primary": "Schedule Private Consultation",
        "cta_secondary": "View Treatment Menu",
        "services": [
            ("Instagram-to-Booking Funnel", "Convert social scrollers straight into high-ticket treatment packages in 30 seconds."),
            ("Interactive Treatment Guides", "Educate clients on downtime, expected results, and pairing plans before consultation."),
            ("VIP Membership Showcase", "Highlight monthly glow memberships to create predictable recurring clinic revenue."),
            ("Instant Concierge Inquiry", "Capture warm leads with discreet SMS/WhatsApp consultation callbacks."),
        ],
    },
    "salon": {
        "key": "salon",
        "mode": "light",
        "bg_hex": "#F8F4EE",
        "surface_hex": "#FFFFFF",
        "surface_alt_hex": "#ECE5DA",
        "border_hex": "rgba(22, 22, 24, 0.12)",
        "text_primary": "#161618",
        "text_muted": "#5E5A55",
        "accent_hex": "#A84A3A",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#C86D51",
        "display_font": "Playfair Display",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Playfair+Display:ital,wght@0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
        "aesthetic_label": "Editorial Beauty & Hair Atelier",
        "product_name": "Bespoke Color Chemistry & Sculpted Finish",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "STY-01", "name": "Mirror-Gloss Sealant", "spec": "Botanical bond-building cuticle shield for lasting vibrancy", "color": "#C86D51"},
            {"code": "STY-02", "name": "Custom Pigment Formulation", "spec": "Ammonia-free dimensional balayage & tone architecture", "color": "#A84A3A"},
            {"code": "STY-03", "name": "Precision Ergonomic Shear", "spec": "Japanese cobalt steel craft tailored to natural movement", "color": "#52525B"},
            {"code": "STY-04", "name": "Stylist Chair Scheduler", "spec": "Zero-commission direct appointment & deposit booking", "color": "#1F1D1B"},
        ],
        "hero_kicker": "Tailored Hair Architecture & Color",
        "hero_headline": "Signature Looks. Booked Effortlessly.",
        "story_30_title": "Craftsmanship Behind Every Strand",
        "story_30_body": "Showcase your stylists, color transformations, and studio atmosphere with editorial photography and fluid motion.",
        "story_60_title": "Zero Booking App Fees",
        "story_60_body": "Keep client relationships and booking deposits 100% yours instead of sending new clients through marketplace directories.",
        "story_90_title": "Reserve Your Chair at {bname}.",
        "cta_primary": "Book Stylist Session",
        "cta_secondary": "Explore Service Menu",
        "services": [
            ("Stylist & Service Matching", "Clients pick cut, balayage, or keratin care and lock in their preferred stylist instantly."),
            ("Visual Lookbook Integration", "Showcase transformations cleanly without slow third-party gallery embeds."),
            ("Automated Rebooking Reminders", "Invite color clients back right at week 6–8 with one-click appointment links."),
            ("Deposit & Cancellation Guard", "Protect studio chair revenue with clean booking policies built into checkout."),
        ],
    },
    "auto": {
        "key": "auto",
        "mode": "dark",
        "bg_hex": "#050505",
        "surface_hex": "#101114",
        "surface_alt_hex": "#181A20",
        "border_hex": "rgba(255, 255, 255, 0.12)",
        "text_primary": "#F3F4F6",
        "text_muted": "#9CA3AF",
        "accent_hex": "#EF4444",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#F97316",
        "display_font": "Space Grotesk",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;700&display=swap",
        "aesthetic_label": "Precision Carbon Performance Lab",
        "product_name": "Carbon-Ceramic Rotor & 6-Piston Assembly",
        "start_image": "auto_start.webp",
        "exploded_image": "",
        "layers": [
            {"code": "AUT-01", "name": "Monoblock 6-Piston Caliper", "spec": "Forged aerospace aluminum housing with ventilated titanium pistons", "color": "#EF4444"},
            {"code": "AUT-02", "name": "Cross-Drilled Ceramic Rotor", "spec": "High-thermal-capacity carbon disc engineered for zero fade", "color": "#CBD5E1"},
            {"code": "AUT-03", "name": "CNC Billet Center Hat", "spec": "Floating bobbins allowing radial thermal expansion under load", "color": "#94A3B8"},
            {"code": "AUT-04", "name": "OBD-II Bay Diagnostics", "spec": "Live bay scheduling, transparent estimates & instant tow dispatch", "color": "#334155"},
        ],
        "hero_kicker": "Master Diagnostics & Performance Care",
        "hero_headline": "Precision Engineering. Zero Guesswork.",
        "story_30_title": "Every Component Inspected",
        "story_30_body": "Show car owners the transparency, diagnostic depth, and OEM-grade standards that separate your shop from chain garages.",
        "story_60_title": "Instant Estimates. Full Bay Calendar.",
        "story_60_body": "Turn stranded drivers and enthusiasts searching on mobile into booked service bays with 1-tap diagnostics & VIN/model quote intake.",
        "story_90_title": "Schedule Service at {bname}.",
        "cta_primary": "Book Service Bay / Estimate",
        "cta_secondary": "View Diagnostic Capabilities",
        "services": [
            ("60-Second Service Quote Intake", "Capture vehicle year, make, model & symptom directly from any smartphone."),
            ("Emergency Roadside & Tow Button", "1-tap urgent dispatch so drivers in trouble call you first—not a national chain."),
            ("Transparent Inspection Proof", "Highlight OEM parts, warranties, and verified local reviews to earn instant trust."),
            ("Automated Maintenance Reminders", "Bring clients back automatically for seasonal brakes, fluids, and tire rotations."),
        ],
    },
    "roofing": {
        "key": "roofing",
        "mode": "dark",
        "bg_hex": "#0A101B",
        "surface_hex": "#121A2B",
        "surface_alt_hex": "#19243A",
        "border_hex": "rgba(245, 158, 11, 0.22)",
        "text_primary": "#F8FAFC",
        "text_muted": "#94A3B8",
        "accent_hex": "#F59E0B",
        "accent_contrast": "#0A101B",
        "rim_hex": "#FBBF24",
        "display_font": "Space Grotesk",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;700&display=swap",
        "aesthetic_label": "Architectural Storm-Shield Engineering",
        "product_name": "Multi-Layer Architectural Roof Envelope",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "RFG-01", "name": "Class-4 Impact Shingle / Seam", "spec": "130 mph wind-rated architectural armor with UV-reflective granules", "color": "#F59E0B"},
            {"code": "RFG-02", "name": "Synthetic Ice & Water Shield", "spec": "Self-sealing waterproof membrane protecting valleys & eaves", "color": "#38BDF8"},
            {"code": "RFG-03", "name": "Structural OSB & Baffle Deck", "spec": "Precision-fastened sheathing engineered for continuous ridge airflow", "color": "#94A3B8"},
            {"code": "RFG-04", "name": "24-Hour Drone Inspection Flow", "spec": "Instant storm-damage estimate capture & insurance documentation", "color": "#334155"},
        ],
        "hero_kicker": "Licensed Structural Protection",
        "hero_headline": "Built Against Every Storm. Layer by Layer.",
        "story_30_title": "See Beyond the Surface",
        "story_30_body": "Homeowners rarely see the underlayment, flashing, and ventilation that prevent leaks. Visualize your full 4-layer protection system.",
        "story_60_title": "Capture Urgent Storm Leads First",
        "story_60_body": "When storms hit, homeowners request quotes from the fastest, most credible mobile site—never waiting on slow forms.",
        "story_90_title": "Inspect Your Property with {bname}.",
        "cta_primary": "Request Free Roof Inspection",
        "cta_secondary": "See 4-Layer System",
        "services": [
            ("Instant Storm Inspection Funnel", "Capture roof age, address & leak urgency in under 30 seconds on mobile."),
            ("Warranty & Licensing Proof", "Put manufacturer certifications, insurance, and local ratings front and center."),
            ("Emergency Tarp & Leak Dispatch", "Priority click-to-call & WhatsApp routing for urgent homeowner water leaks."),
            ("High-Ticket Replacement Showcase", "Visual before/after galleries that build trust for $15k+ full roof replacements."),
        ],
    },
    "plumber": {
        "key": "plumber",
        "mode": "dark",
        "bg_hex": "#08121E",
        "surface_hex": "#0F1D2F",
        "surface_alt_hex": "#16283E",
        "border_hex": "rgba(6, 182, 212, 0.22)",
        "text_primary": "#F1F5F9",
        "text_muted": "#94A3B8",
        "accent_hex": "#06B6D4",
        "accent_contrast": "#08121E",
        "rim_hex": "#F59E0B",
        "display_font": "Space Grotesk",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;700&display=swap",
        "aesthetic_label": "Precision Mechanical & Trade Systems",
        "product_name": "Copper Manifold & Smart Thermal Core",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "TRD-01", "name": "Precision Brass Valve Array", "spec": "Zero-leak quarter-turn isolation zones with digital pressure telemetry", "color": "#F59E0B"},
            {"code": "TRD-02", "name": "High-Efficiency Heat Exchanger", "spec": "98% thermal transfer stainless & copper coil architecture", "color": "#06B6D4"},
            {"code": "TRD-03", "name": "Hydro-Balance Manifold", "spec": "Whisper-quiet variable flow distribution across every zone", "color": "#38BDF8"},
            {"code": "TRD-04", "name": "60-Minute Rapid Dispatch", "spec": "1-tap emergency booking & instant SMS homeowner arrival alerts", "color": "#1E3A5F"},
        ],
        "hero_kicker": "Rapid Dispatch & Master Trades",
        "hero_headline": "Engineered Reliability. On Site Fast.",
        "story_30_title": "Built to Clean Code Standards",
        "story_30_body": "Homeowners with burst pipes or failing HVAC want proof of mastery, upfront pricing clarity, and immediate dispatch.",
        "story_60_title": "Win the 60-Second Emergency Search",
        "story_60_body": "An ultra-fast (<1s) mobile site with instant tap-to-dispatch captures urgent jobs while slow competitor sites still load.",
        "story_90_title": "Dispatch {bname} Today.",
        "cta_primary": "Request Rapid Service",
        "cta_secondary": "Explore Trade Capabilities",
        "services": [
            ("1-Tap Emergency Dispatch", "Sticky mobile call + SMS callback bar for urgent leaks, drains, and HVAC outages."),
            ("Upfront Estimate Qualification", "Capture issue type & zip code so technicians arrive prepared on trip one."),
            ("Local Service Area SEO", "Rank across surrounding neighborhoods with clean schema and verified review proof."),
            ("Annual Maintenance Plans", "Convert one-time repair calls into recurring seasonal tune-up memberships."),
        ],
    },
    "hotel": {
        "key": "hotel",
        "mode": "light",
        "bg_hex": "#F3EFE7",
        "surface_hex": "#FFFFFF",
        "surface_alt_hex": "#E8E2D6",
        "border_hex": "rgba(24, 27, 24, 0.12)",
        "text_primary": "#181B18",
        "text_muted": "#5C5F58",
        "accent_hex": "#9E7843",
        "accent_contrast": "#FFFFFF",
        "rim_hex": "#C59B5F",
        "display_font": "Cormorant Garamond",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,500&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
        "aesthetic_label": "Architectural Hospitality & Estates",
        "product_name": "Axonometric Glass Pavilion & Suite Architecture",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "ARC-01", "name": "Cantilevered Timber Canopy", "spec": "Acoustic cedar soffit framing panoramic skyline & garden light", "color": "#B58D54"},
            {"code": "ARC-02", "name": "Low-E Acoustic Glazing", "spec": "Triple-pane floor-to-ceiling stillness with motorized linen shading", "color": "#64748B"},
            {"code": "ARC-03", "name": "Curated Suite Interior", "spec": "Hand-troweled lime plaster, bespoke walnut joinery & smart climate", "color": "#9E7843"},
            {"code": "ARC-04", "name": "Direct Commission-Free Stay", "spec": "Book direct without 18% OTA fees—instant concierge confirmation", "color": "#272A26"},
        ],
        "hero_kicker": "Architectural Stays & Private Estates",
        "hero_headline": "Spaces Designed to Slow Time.",
        "story_30_title": "Every Material Intentional",
        "story_30_body": "From limestone thresholds to circadian suite lighting, let guests experience the architecture before they arrive.",
        "story_60_title": "Reclaim OTA Commissions",
        "story_60_body": "Drive guests away from 15–20% booking portals directly to your own high-converting reservation & private viewing flow.",
        "story_90_title": "Reserve Direct with {bname}.",
        "cta_primary": "Check Dates / Book Private Tour",
        "cta_secondary": "Explore Suites & Spaces",
        "services": [
            ("0% Commission Direct Booking", "Convert browsers directly instead of losing 18% per night to Booking.com or Airbnb."),
            ("Private Event & Inquiry Concierge", "Capture corporate retreats, weddings, and VIP buyer inquiries effortlessly."),
            ("Editorial Neighbourhood Guide", "Curated dining and local cultural highlights that elevate stay perceived value."),
            ("Mobile-First Suite Gallery", "Instant room comparison and transparent amenity breakdowns on any screen."),
        ],
    },
    "gym": {
        "key": "gym",
        "mode": "dark",
        "bg_hex": "#060709",
        "surface_hex": "#0F1116",
        "surface_alt_hex": "#171A22",
        "border_hex": "rgba(212, 255, 0, 0.20)",
        "text_primary": "#F4F6F8",
        "text_muted": "#9CA3AF",
        "accent_hex": "#D4FF00",
        "accent_contrast": "#060709",
        "rim_hex": "#22D3EE",
        "display_font": "Syne",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Syne:wght@600;700;800&display=swap",
        "aesthetic_label": "Kinetic Performance Biomechanics",
        "product_name": "Precision-Machined Athletic Performance Core",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "KIN-01", "name": "Knurled Chromoly Interface", "spec": "1.2mm diamond-cut grip geometry built for zero-slip power transfer", "color": "#D4FF00"},
            {"code": "KIN-02", "name": "Telemetry Force Ring", "spec": "Velocity-based tracking & structured progressive overload blocks", "color": "#22D3EE"},
            {"code": "KIN-03", "name": "Calibrated Iron Core", "spec": "Competition-spec ±10g balance for explosive functional movement", "color": "#94A3B8"},
            {"code": "KIN-04", "name": "Trial Pass Conversion Flow", "spec": "Instant 7-day intro pass booking & coach assessment scheduling", "color": "#1E293B"},
        ],
        "hero_kicker": "Strength, Conditioning & Coaching",
        "hero_headline": "Engineered for Peak Output.",
        "story_30_title": "Precision Training Architecture",
        "story_30_body": "Move beyond generic gym templates. Express the intensity, coaching pedigree, and community energy of your floor.",
        "story_60_title": "Turn Visitors into Trial Members",
        "story_60_body": "A frictionless 2-step Trial Pass & Coach Assessment funnel turns local searches into recurring monthly memberships.",
        "story_90_title": "Train at {bname}.",
        "cta_primary": "Claim Free Intro Session",
        "cta_secondary": "Explore Programs",
        "services": [
            ("Frictionless Trial Pass Funnel", "Convert curious locals into booked intro workouts in under 20 seconds."),
            ("Live Class & Coaching Showcase", "Present small-group training, recovery zones, and coach credentials clearly."),
            ("Transparent Membership Tiers", "Clean tier comparison that boosts direct online sign-ups without phone tag."),
            ("Transformation & Proof Grid", "Highlight real member reviews and measurable performance milestones."),
        ],
    },
    "law": {
        "key": "law",
        "mode": "dark",
        "bg_hex": "#0B0E14",
        "surface_hex": "#121722",
        "surface_alt_hex": "#19202E",
        "border_hex": "rgba(200, 162, 90, 0.24)",
        "text_primary": "#F4F1EA",
        "text_muted": "#9AA3B2",
        "accent_hex": "#C8A25A",
        "accent_contrast": "#0B0E14",
        "rim_hex": "#E2B96F",
        "display_font": "Playfair Display",
        "body_font": "Inter",
        "mono_font": "JetBrains Mono",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Playfair+Display:wght@600;700&display=swap",
        "aesthetic_label": "Sovereign Advisory & Legal Counsel",
        "product_name": "Strategic Case & Risk Defense Architecture",
        "start_image": "",
        "exploded_image": "",
        "layers": [
            {"code": "LEX-01", "name": "Executive Case Brief", "spec": "Rapid merit assessment, precedent mapping & decisive strategy", "color": "#C8A25A"},
            {"code": "LEX-02", "name": "Regulatory & IP Shield", "spec": "Ironclad contract structuring & corporate liability defense", "color": "#E2B96F"},
            {"code": "LEX-03", "name": "Evidentiary Trial Matrix", "spec": "Litigation-grade preparation built for high-stakes negotiation", "color": "#94A3B8"},
            {"code": "LEX-04", "name": "Confidential Intake Portal", "spec": "SSL-secured 24/7 private case review & attorney callback", "color": "#334155"},
        ],
        "hero_kicker": "Strategic Counsel & Decisive Advocacy",
        "hero_headline": "Clarity Under Pressure. Built to Win.",
        "story_30_title": "Every Clause Structured",
        "story_30_body": "High-value clients evaluate authority and discretion immediately. Replace dated templates with unmistakable executive poise.",
        "story_60_title": "Confidential Intake, 24/7",
        "story_60_body": "Capture qualified case consultations securely on mobile with instant encrypted callback confirmation—never losing urgent retainers.",
        "story_90_title": "Consult with {bname}.",
        "cta_primary": "Request Confidential Consultation",
        "cta_secondary": "Explore Practice Areas",
        "services": [
            ("Confidential Case Intake", "Structured, mobile-first consultation forms routed straight to senior partners."),
            ("Practice Authority Architecture", "Clear breakdown of practice areas, outcomes, and partner credentials."),
            ("Enterprise SSL & Speed Trust", "Zero browser security warnings—projecting institutional credibility on every visit."),
            ("Direct Calendar Scheduling", "Eliminate intake back-and-forth with immediate discovery call slot booking."),
        ],
    },
}


def _has_any_keyword(text: str, keywords: Tuple[str, ...]) -> bool:
    """Match whole words/phrases cleanly so 'vet' never matches 'Vetri' and 'tea' never matches 'steak'."""
    for kw in keywords:
        if re.search(rf"\b{re.escape(kw)}", text):
            return True
    return False


def detect_creative_archetype(category: str, business_name: str) -> str:
    """Resolve the most accurate brand & product creative archetype from category + business name."""
    text = f"{category or ''} {business_name or ''}".lower()

    if _has_any_keyword(text, ("med spa", "medspa", "medical spa", "aesthetic", "skincare", "skin spa", "dermatol", "laser", "wellness", "day spa", "massage")):
        return "medspa"
    if _has_any_keyword(text, ("dent", "orthodont", "oral surgery", "oral care", "dental", "clinic", "doctor", "physio", "chiro", "veterin", "animal hospital", "hospital", "medical", "optometr", "podiatr")):
        return "dental"
    if _has_any_keyword(text, ("coffee", "cafe", "café", "bakery", "roaster", "pastry", "patisserie", "tea room", "tea house", "espresso", "bake")):
        return "coffee_bakery"
    if _has_any_keyword(text, ("salon", "hair", "barber", "beauty", "nail", "lash", "brow", "makeup")):
        return "salon"
    if _has_any_keyword(text, ("auto", "motor", "car", "garage", "mechanic", "tyre", "tire", "collision", "brake", "automotive", "dealership", "body shop", "towing", "detailing")):
        return "auto"
    if _has_any_keyword(text, ("roof", "gutter", "siding", "construct", "remodel", "solar", "builder")):
        return "roofing"
    if _has_any_keyword(text, ("plumb", "drain", "pipe", "hvac", "heating", "cooling", "air condition", "electr", "handyman", "locksmith", "pest", "clean", "landscap", "tree", "paint")):
        return "plumber"
    if _has_any_keyword(text, ("hotel", "inn", "resort", "lodge", "suites", "real estate", "properties", "broker", "vacation rental", "interior design", "architect")):
        return "hotel"
    if _has_any_keyword(text, ("gym", "fitness", "crossfit", "yoga", "pilates", "athletic", "barbell", "trainer", "boxing", "martial", "dance", "swim")):
        return "gym"
    if _has_any_keyword(text, ("restaurant", "bistro", "pizza", "pizzeria", "grill", "food", "bar", "pub", "steakhouse", "lounge", "kitchen", "sushi", "thai", "italian", "mexican", "seafood", "halal", "diner", "brasserie", "winer", "cucina", "osteria", "trattoria")):
        return "fine_dining"
    return "law"


def build_creative_direction(lead: Dict[str, Any], asset_prefix: str = "../assets/scrollytelling") -> Dict[str, Any]:
    """Build a complete brand/product Creative Direction blueprint for a hunted lead."""
    bname = (lead.get("business_name") or "Local Business").strip()
    cat = (lead.get("category") or "Local Business").strip()
    loc = (lead.get("location") or "Your Area").strip()
    city = loc.split(",")[0].strip() or "Your Area"
    addr = (lead.get("address") or loc).strip()
    phone = (lead.get("phone") or "").strip()
    email = (lead.get("email") or "").strip()
    website = (lead.get("website") or "").strip()
    rating = float(lead.get("rating") or 4.9)
    reviews_count = int(lead.get("reviews_count") or 120)
    snippet = (lead.get("reviews_snippet") or "").strip()
    buying_signal = (lead.get("buying_signal") or "").strip()

    archetype = detect_creative_archetype(cat, bname)
    profile = dict(CREATIVE_PROFILES[archetype])

    phone_digits = re.sub(r"\D", "", phone)
    clean_prefix = asset_prefix.rstrip("/")
    start_img = f"{clean_prefix}/{profile['start_image']}" if profile.get("start_image") else ""
    exploded_img = f"{clean_prefix}/{profile['exploded_image']}" if profile.get("exploded_image") else ""

    if snippet and len(snippet) > 24:
        clean_snip = snippet.strip()
        # Trim mid-word truncation (e.g., "...looks brand" or trailing broken fragments)
        if clean_snip.endswith(("…", "...")):
            review_quote = clean_snip
        elif clean_snip[-1] not in ".!?\"'":
            words = clean_snip.rsplit(" ", 1)
            review_quote = (words[0] if len(words) > 1 else clean_snip).rstrip(",;:-") + "…"
        else:
            review_quote = clean_snip
    else:
        review_quote = (
            f"Exceptional quality and attentive service from start to finish. "
            f"Easily our favorite {cat.lower()} in {city}."
        )

    return {
        "archetype": archetype,
        "profile": profile,
        "bname": bname,
        "cat": cat,
        "loc": loc,
        "city": city,
        "addr": addr,
        "phone_display": phone or "Book Online Anytime",
        "phone_href": f"tel:{phone_digits}" if phone_digits else "#booking-modal",
        "email": email or f"hello@{re.sub(r'[^a-z0-9]', '', bname.lower())[:18] or 'studio'}.com",
        "website": website,
        "rating": rating,
        "rating_str": f"{rating:.1f}",
        "reviews_count": reviews_count,
        "review_quote": review_quote,
        "buying_signal": buying_signal or "Conversion & Mobile UX Upgrade",
        "start_img_url": start_img,
        "exploded_img_url": exploded_img,
        "story_90_title": profile["story_90_title"].format(bname=bname),
    }


def _render_emblem_svg(archetype: str, accent: str, text_color: str) -> str:
    """Bespoke minimalist geometric monogram/emblem per archetype."""
    return (
        f'<svg class="w-8 h-8 shrink-0" viewBox="0 0 36 36" fill="none" aria-hidden="true">'
        f'<rect x="1" y="1" width="34" height="34" rx="9" stroke="{accent}" stroke-width="1.5"/>'
        f'<circle cx="18" cy="18" r="7.5" stroke="{text_color}" stroke-width="1.5"/>'
        f'<circle cx="18" cy="18" r="2.5" fill="{accent}"/>'
        f'</svg>'
    )


def render_scrollytelling_demo_html(
    lead: Dict[str, Any],
    asset_prefix: str = "../assets/scrollytelling",
    owner_whatsapp: str = "+923293246454",
    owner_email: str = "zaiebad56@gmail.com",
) -> str:
    """
    Render a complete, production-ready, self-contained HTML5 Canvas Scrollytelling
    + Multi-Section Conversion Website tailored to the lead's brand, product, and industry.
    """
    cd = build_creative_direction(lead, asset_prefix=asset_prefix)
    p = cd["profile"]
    esc = html_lib.escape

    bname = esc(cd["bname"])
    bname_js = cd["bname"].replace("\\", "\\\\").replace("'", "\\'")
    cat = esc(cd["cat"])
    city = esc(cd["city"])
    addr = esc(cd["addr"])
    phone = esc(cd["phone_display"])
    phone_href = esc(cd["phone_href"])

    import json
    from urllib.parse import quote

    wa_digits = re.sub(r"\D", "", owner_whatsapp or "+923293246454")
    wa_msg_text = (
        f"Hi Zai! I just viewed the interactive scrollytelling preview you created "
        f"for {cd['bname']} and would love to launch it."
    )
    wa_url = f"https://wa.me/{wa_digits}?text={quote(wa_msg_text)}"

    layers_json = json.dumps(p["layers"])
    is_dark = p["mode"] == "dark"
    nav_bg = "rgba(9, 8, 7, 0.72)" if is_dark else "rgba(247, 245, 240, 0.78)"
    overlay_pill_bg = "rgba(20, 17, 15, 0.76)" if is_dark else "rgba(255, 255, 255, 0.84)"
    card_shadow = "0 20px 50px rgba(0,0,0,0.45)" if is_dark else "0 20px 50px rgba(19,27,46,0.08)"
    hero_badge_bg = "rgba(255,255,255,0.06)" if is_dark else "rgba(19,27,46,0.05)"

    service_cards = ""
    for idx, (s_title, s_desc) in enumerate(p["services"]):
        service_cards += f"""
        <article onclick="openBookingModal('{esc(s_title)}')" class="group cursor-pointer rounded-2xl p-7 transition-all duration-300 hover:-translate-y-1"
                 style="background:{p['surface_hex']};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
          <div class="flex items-center justify-between mb-5">
            <span class="font-mono text-xs tracking-widest uppercase px-2.5 py-1 rounded-md"
                  style="background:{p['surface_alt_hex']};color:{p['accent_hex']};">0{idx + 1}</span>
            <span class="text-xs font-medium opacity-60 group-hover:opacity-100 transition" style="color:{p['accent_hex']};">Explore &rarr;</span>
          </div>
          <h3 class="text-xl font-semibold tracking-tight mb-2.5" style="font-family:'{p['display_font']}',serif;color:{p['text_primary']};">{esc(s_title)}</h3>
          <p class="text-sm leading-relaxed" style="color:{p['text_muted']};">{esc(s_desc)}</p>
        </article>
        """

    layer_cards = ""
    for lyr in p["layers"]:
        layer_cards += f"""
        <div class="rounded-xl p-5 flex items-start gap-4" style="background:{p['surface_hex']};border:1px solid {p['border_hex']};">
          <div class="w-3 h-3 rounded-full mt-1.5 shrink-0" style="background:{lyr['color']};box-shadow:0 0 14px {lyr['color']};"></div>
          <div>
            <div class="font-mono text-[11px] uppercase tracking-widest mb-1" style="color:{p['accent_hex']};">{esc(lyr['code'])}</div>
            <div class="font-semibold text-base mb-1" style="color:{p['text_primary']};">{esc(lyr['name'])}</div>
            <div class="text-xs leading-relaxed" style="color:{p['text_muted']};">{esc(lyr['spec'])}</div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{bname} — {esc(p['aesthetic_label'])} | {city}</title>
  <meta name="description" content="Interactive product showcase and digital booking experience crafted for {bname} in {city}." />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'%3E%3Crect width='36' height='36' rx='9' fill='%23090807'/%3E%3Ccircle cx='18' cy='18' r='8' fill='none' stroke='%23ffffff' stroke-width='2'/%3E%3Ccircle cx='18' cy='18' r='3' fill='%23d4a359'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{p['fonts_url']}" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    :root {{
      --bg: {p['bg_hex']};
      --surface: {p['surface_hex']};
      --text: {p['text_primary']};
      --muted: {p['text_muted']};
      --accent: {p['accent_hex']};
    }}
    html, body {{
      background-color: {p['bg_hex']};
      color: {p['text_primary']};
      font-family: '{p['body_font']}', system-ui, -apple-system, sans-serif;
      overflow-x: clip;
    }}
    .font-display {{ font-family: '{p['display_font']}', serif; }}
    .font-mono {{ font-family: '{p['mono_font']}', monospace; }}
    .story-panel {{
      transition: opacity 0.22s ease-out, transform 0.28s ease-out;
      will-change: opacity, transform;
    }}
    @keyframes spinSlow {{
      to {{ transform: rotate(360deg); }}
    }}
    .loader-ring {{
      animation: spinSlow 0.9s linear infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .story-panel {{ transition: none !important; }}
    }}
  </style>
</head>
<body class="antialiased selection:opacity-90">

  <!-- LOADING GATE OVERLAY -->
  <div id="scrolly-loader" class="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 transition-opacity duration-500"
       style="background:{p['bg_hex']};">
    <div class="w-12 h-12 rounded-full border-2 border-t-transparent loader-ring"
         style="border-color:{p['border_hex']};border-top-color:{p['accent_hex']};"></div>
    <div class="font-mono text-xs tracking-widest uppercase" style="color:{p['text_muted']};">
      Preparing {bname} Studio &middot; <span id="loader-pct">0%</span>
    </div>
  </div>

  <!-- MINIMAL STICKY HEADER -->
  <header class="fixed top-0 inset-x-0 z-40 backdrop-blur-md border-b"
          style="background:{nav_bg};border-color:{p['border_hex']};">
    <div class="max-w-7xl mx-auto px-4 sm:px-8 h-16 flex items-center justify-between gap-3">
      <a href="#top" class="inline-flex items-center gap-2.5 min-w-0 flex-1">
        {_render_emblem_svg(cd['archetype'], p['accent_hex'], p['text_primary'])}
        <div class="min-w-0">
          <div class="font-display font-bold text-sm sm:text-lg truncate leading-tight" style="color:{p['text_primary']};">{bname}</div>
          <div class="font-mono text-[10px] uppercase tracking-widest truncate" style="color:{p['text_muted']};">{city} &middot; {cat}</div>
        </div>
      </a>

      <nav class="hidden xl:flex items-center gap-7 text-xs font-medium tracking-wide uppercase shrink-0" style="color:{p['text_muted']};">
        <a href="#scrolly-stage" class="hover:opacity-100 opacity-85 transition">Showcase</a>
        <a href="#architecture" class="hover:opacity-100 opacity-85 transition">Craft</a>
        <a href="#services" class="hover:opacity-100 opacity-85 transition">Services</a>
        <a href="#reviews" class="hover:opacity-100 opacity-85 transition">Reviews</a>
      </nav>

      <div class="flex items-center gap-2.5 shrink-0">
        <a href="{phone_href}" class="hidden lg:inline-flex whitespace-nowrap text-xs font-mono px-3 py-2 rounded-lg border transition hover:opacity-80"
           style="border-color:{p['border_hex']};color:{p['text_primary']};">
          {phone}
        </a>
        <button onclick="openBookingModal('{esc(p['cta_primary'])}')"
                class="whitespace-nowrap shrink-0 px-3.5 sm:px-4 py-2 rounded-lg text-xs font-semibold tracking-wide transition hover:opacity-90"
                style="background:{p['accent_hex']};color:{p['accent_contrast']};">
          {esc(p['cta_primary'])}
        </button>
      </div>
    </div>
  </header>

  <!-- ===================================================================== -->
  <!-- PROMPT 1: 400VH STICKY HTML5 CANVAS EXPLODED-VIEW SCROLLYTELLING STAGE -->
  <!-- ===================================================================== -->
  <section id="scrolly-stage" class="relative" style="height:400vh;background:{p['bg_hex']};">
    <div id="top" class="sticky top-0 h-screen w-full overflow-hidden flex items-center justify-center" style="background:{p['bg_hex']};">
      <canvas id="product-canvas" class="block w-full h-full" style="background:{p['bg_hex']};"></canvas>

      <!-- 0% SCROLL: UPPER-CENTER EDITORIAL HERO OVERLAY (CLEAR OF PRODUCT) -->
      <div id="overlay-0" class="story-panel pointer-events-none absolute inset-x-0 top-[4.5rem] sm:top-20 px-4 sm:px-6 text-center max-w-2xl mx-auto">
        <div class="rounded-3xl px-5 py-4 sm:px-7 sm:py-5 backdrop-blur-md"
             style="background:{overlay_pill_bg};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
          <div class="inline-flex flex-wrap items-center justify-center gap-x-2.5 gap-y-1 px-3 py-1 rounded-full text-[10px] sm:text-[11px] font-mono uppercase tracking-widest mb-2.5"
               style="background:{hero_badge_bg};border:1px solid {p['border_hex']};color:{p['accent_hex']};">
            <span>★ {cd['rating_str']} ({cd['reviews_count']}+ Reviews)</span>
            <span class="hidden sm:inline">&bull;</span>
            <span>{esc(p['hero_kicker'])}</span>
          </div>
          <h1 class="font-display text-3xl sm:text-5xl font-bold tracking-tight leading-[1.06] mb-2.5"
              style="color:{p['text_primary']};">
            {esc(p['hero_headline'])}
          </h1>
          <p class="text-xs sm:text-sm max-w-xl mx-auto mb-3.5 leading-relaxed" style="color:{p['text_muted']};">
            Scroll to disassemble {bname}&rsquo;s {esc(p['product_name'])} &mdash; and see how every layer works together.
          </p>
          <div class="inline-flex items-center gap-2 font-mono text-[10px] sm:text-[11px] uppercase tracking-widest px-3.5 py-1.5 rounded-full"
               style="background:{hero_badge_bg};border:1px solid {p['border_hex']};color:{p['text_primary']};">
            <span>Scroll to Explode</span>
            <span style="color:{p['accent_hex']};">&darr;</span>
          </div>
        </div>
      </div>

      <!-- 30% SCROLL: LEFT-ALIGNED DISASSEMBLY STORY #1 -->
      <div id="overlay-30" class="story-panel pointer-events-none opacity-0 absolute inset-x-4 bottom-28 sm:bottom-24 lg:inset-x-auto lg:left-6 lg:bottom-auto lg:top-1/2 lg:-translate-y-1/2 lg:max-w-xs p-5 sm:p-6 rounded-2xl backdrop-blur-md"
           style="background:{overlay_pill_bg};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
        <div class="font-mono text-[11px] uppercase tracking-widest mb-1.5" style="color:{p['accent_hex']};">01 / Precision Separation</div>
        <h2 class="font-display text-xl sm:text-2xl font-bold tracking-tight mb-2" style="color:{p['text_primary']};">
          {esc(p['story_30_title'])}
        </h2>
        <p class="text-xs sm:text-sm leading-relaxed" style="color:{p['text_muted']};">
          {esc(p['story_30_body'])}
        </p>
      </div>

      <!-- 60% SCROLL: RIGHT-ALIGNED FULL EXPLODED VIEW STORY #2 -->
      <div id="overlay-60" class="story-panel pointer-events-none opacity-0 absolute inset-x-4 bottom-28 sm:bottom-24 lg:inset-x-auto lg:right-6 lg:bottom-auto lg:top-1/2 lg:-translate-y-1/2 lg:max-w-xs p-5 sm:p-6 rounded-2xl backdrop-blur-md"
           style="background:{overlay_pill_bg};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
        <div class="font-mono text-[11px] uppercase tracking-widest mb-1.5" style="color:{p['accent_hex']};">02 / Internal Architecture</div>
        <h2 class="font-display text-xl sm:text-2xl font-bold tracking-tight mb-2" style="color:{p['text_primary']};">
          {esc(p['story_60_title'])}
        </h2>
        <p class="text-xs sm:text-sm leading-relaxed" style="color:{p['text_muted']};">
          {esc(p['story_60_body'])}
        </p>
      </div>

      <!-- 90% SCROLL: CENTERED REASSEMBLED CTA -->
      <div id="overlay-90" class="story-panel opacity-0 absolute inset-x-4 sm:inset-x-auto sm:left-1/2 sm:-translate-x-1/2 bottom-28 sm:bottom-20 text-center max-w-xl w-auto sm:w-full">
        <div class="p-5 sm:p-7 rounded-2xl backdrop-blur-md"
             style="background:{overlay_pill_bg};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
          <div class="font-mono text-[11px] uppercase tracking-widest mb-1.5" style="color:{p['accent_hex']};">03 / Seamless Experience</div>
          <h2 class="font-display text-2xl sm:text-4xl font-bold tracking-tight mb-4" style="color:{p['text_primary']};">
            {esc(cd['story_90_title'])}
          </h2>
          <div class="flex flex-wrap items-center justify-center gap-3">
            <button onclick="openBookingModal('{esc(p['cta_primary'])}')"
                    class="px-5 py-2.5 sm:px-6 sm:py-3 rounded-xl text-xs sm:text-sm font-semibold transition hover:opacity-90"
                    style="background:{p['accent_hex']};color:{p['accent_contrast']};">
              {esc(p['cta_primary'])}
            </button>
            <a href="#services" class="px-5 py-2.5 sm:px-6 sm:py-3 rounded-xl text-xs sm:text-sm font-medium border transition hover:opacity-80"
               style="border-color:{p['border_hex']};color:{p['text_primary']};">
              {esc(p['cta_secondary'])}
            </a>
          </div>
        </div>
      </div>

      <!-- REDUCED MOTION / MANUAL FRAME SCRUBBAR -->
      <div class="absolute bottom-16 sm:bottom-4 left-1/2 -translate-x-1/2 sm:left-6 sm:translate-x-0 z-20 flex items-center gap-3 px-3.5 py-1.5 rounded-full backdrop-blur-md text-[11px] font-mono whitespace-nowrap"
           style="background:{overlay_pill_bg};border:1px solid {p['border_hex']};color:{p['text_muted']};">
        <span id="frame-readout" class="whitespace-nowrap">FRAME 01 / 72</span>
        <input id="manual-scrub" type="range" min="0" max="71" value="0" aria-label="Scrub product disassembly frame"
               class="w-24 sm:w-28 accent-current cursor-pointer" style="color:{p['accent_hex']};" />
      </div>
    </div>
  </section>

  <!-- ===================================================================== -->
  <!-- SECTION 2: COMPONENT BREAKDOWN & CRAFT ARCHITECTURE                   -->
  <!-- ===================================================================== -->
  <section id="architecture" class="py-24 px-5 sm:px-8 border-t" style="border-color:{p['border_hex']};">
    <div class="max-w-7xl mx-auto">
      <div class="max-w-2xl mb-14">
        <div class="font-mono text-xs uppercase tracking-widest mb-3" style="color:{p['accent_hex']};">
          {esc(p['aesthetic_label'])}
        </div>
        <h2 class="font-display text-3xl sm:text-5xl font-bold tracking-tight mb-4" style="color:{p['text_primary']};">
          Inside {bname}&rsquo;s Experience
        </h2>
        <p class="text-base leading-relaxed" style="color:{p['text_muted']};">
          Every detail of how {bname} serves {city}&mdash;deconstructed into clear layers built for conversion and lasting trust.
        </p>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
        {layer_cards}
      </div>
    </div>
  </section>

  <!-- ===================================================================== -->
  <!-- SECTION 3: CONVERSION BENTO GRID & CAPABILITIES                       -->
  <!-- ===================================================================== -->
  <section id="services" class="py-24 px-5 sm:px-8 border-t" style="border-color:{p['border_hex']};background:{p['surface_alt_hex']};">
    <div class="max-w-7xl mx-auto">
      <div class="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-14">
        <div>
          <div class="font-mono text-xs uppercase tracking-widest mb-3" style="color:{p['accent_hex']};">
            Built Around Your Customers
          </div>
          <h2 class="font-display text-3xl sm:text-5xl font-bold tracking-tight" style="color:{p['text_primary']};">
            Designed to Turn Visits Into Revenue
          </h2>
        </div>
        <button onclick="openBookingModal('{esc(p['cta_primary'])}')"
                class="self-start md:self-auto px-6 py-3 rounded-xl text-sm font-semibold transition hover:opacity-90"
                style="background:{p['accent_hex']};color:{p['accent_contrast']};">
          {esc(p['cta_primary'])}
        </button>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        {service_cards}
      </div>
    </div>
  </section>

  <!-- ===================================================================== -->
  <!-- SECTION 4: VERIFIED GOOGLE REPUTATION & DIRECT CONTACT                -->
  <!-- ===================================================================== -->
  <section id="reviews" class="py-24 px-5 sm:px-8 border-t" style="border-color:{p['border_hex']};">
    <div class="max-w-5xl mx-auto rounded-3xl p-8 sm:p-12"
         style="background:{p['surface_hex']};border:1px solid {p['border_hex']};box-shadow:{card_shadow};">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
        <div class="lg:col-span-7">
          <div class="font-mono text-xs uppercase tracking-widest mb-3" style="color:{p['accent_hex']};">
            Verified Local Reputation &middot; {cd['rating_str']} ★ ({cd['reviews_count']}+ Google Reviews)
          </div>
          <blockquote class="font-display text-2xl sm:text-3xl italic leading-snug mb-6" style="color:{p['text_primary']};">
            &ldquo;{esc(cd['review_quote'])}&rdquo;
          </blockquote>
          <div class="text-sm space-y-1.5" style="color:{p['text_muted']};">
            <div><strong style="color:{p['text_primary']};">Location:</strong> {addr}</div>
            <div><strong style="color:{p['text_primary']};">Direct Line:</strong> <a href="{phone_href}" class="underline">{phone}</a></div>
          </div>
        </div>

        <div class="lg:col-span-5 rounded-2xl p-6" style="background:{p['surface_alt_hex']};border:1px solid {p['border_hex']};">
          <div class="font-mono text-[11px] uppercase tracking-widest mb-2" style="color:{p['accent_hex']};">Instant Request</div>
          <h3 class="font-display text-2xl font-bold mb-4" style="color:{p['text_primary']};">Connect with {bname}</h3>
          <form onsubmit="submitPreviewForm(event)" class="space-y-3">
            <input id="inline-name" name="full_name" type="text" required aria-label="Your Full Name" placeholder="Your Full Name"
                   class="w-full px-3.5 py-2.5 rounded-lg text-sm border focus:outline-none focus:ring-2"
                   style="background:{p['surface_hex']};border-color:{p['border_hex']};color:{p['text_primary']};" />
            <input id="inline-contact" name="contact" type="tel" required aria-label="Phone or Email" placeholder="Phone or Email"
                   class="w-full px-3.5 py-2.5 rounded-lg text-sm border focus:outline-none focus:ring-2"
                   style="background:{p['surface_hex']};border-color:{p['border_hex']};color:{p['text_primary']};" />
            <button type="submit" class="w-full py-3 rounded-lg text-sm font-semibold transition hover:opacity-90"
                    style="background:{p['accent_hex']};color:{p['accent_contrast']};">
              {esc(p['cta_primary'])}
            </button>
          </form>
        </div>
      </div>
    </div>
  </section>

  <footer class="py-10 px-5 sm:px-8 border-t text-xs" style="border-color:{p['border_hex']};color:{p['text_muted']};">
    <div class="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
      <div>&copy; 2026 {bname} &middot; {city} &middot; {cat}</div>
      <div class="font-mono">Custom Interactive Concept by Zai Ebad</div>
    </div>
  </footer>

  <!-- INTERACTIVE BOOKING MODAL -->
  <div id="booking-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-4">
    <div onclick="closeBookingModal()" class="absolute inset-0 bg-black/65 backdrop-blur-sm"></div>
    <div class="relative rounded-2xl max-w-md w-full p-7 shadow-2xl"
         style="background:{p['surface_hex']};border:1px solid {p['border_hex']};color:{p['text_primary']};">
      <button onclick="closeBookingModal()" aria-label="Close"
              class="absolute top-4 right-4 w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm"
              style="background:{p['surface_alt_hex']};color:{p['text_primary']};">&times;</button>
      <div class="font-mono text-[11px] uppercase tracking-widest mb-1" style="color:{p['accent_hex']};">{bname}</div>
      <h3 class="font-display text-2xl font-bold mb-1">Request Confirmation</h3>
      <p class="text-xs mb-5" style="color:{p['text_muted']};">Interactive preview — live bookings go straight to {bname}&rsquo;s inbox &amp; phone.</p>
      <form onsubmit="submitPreviewForm(event)" class="space-y-3">
        <input id="modal-service-input" name="service" type="text" aria-label="Service" placeholder="Service"
               class="w-full px-3.5 py-2.5 rounded-lg text-sm border focus:outline-none focus:ring-2"
               style="background:{p['surface_alt_hex']};border-color:{p['border_hex']};color:{p['text_primary']};" />
        <input id="modal-name-input" name="full_name" type="text" required aria-label="Full Name" placeholder="Full Name"
               class="w-full px-3.5 py-2.5 rounded-lg text-sm border focus:outline-none focus:ring-2"
               style="background:{p['surface_alt_hex']};border-color:{p['border_hex']};color:{p['text_primary']};" />
        <input id="modal-phone-input" name="phone" type="tel" required aria-label="Phone Number" placeholder="Phone Number"
               class="w-full px-3.5 py-2.5 rounded-lg text-sm border focus:outline-none focus:ring-2"
               style="background:{p['surface_alt_hex']};border-color:{p['border_hex']};color:{p['text_primary']};" />
        <button type="submit" class="w-full py-3 rounded-lg text-sm font-semibold transition hover:opacity-90"
                style="background:{p['accent_hex']};color:{p['accent_contrast']};">
          Confirm Request
        </button>
      </form>
    </div>
  </div>

  <!-- STUDIO PREVIEW BAR -->
  <div id="studio-preview-badge" class="fixed bottom-3 inset-x-3 sm:inset-x-auto sm:bottom-4 sm:right-4 z-40 px-4 py-2.5 rounded-xl shadow-2xl border flex items-center justify-between sm:justify-start gap-3 text-xs backdrop-blur-md"
       style="background:{overlay_pill_bg};border-color:{p['border_hex']};color:{p['text_primary']};">
    <div class="min-w-0 leading-snug">
      <div class="font-semibold whitespace-nowrap">Interactive Demo &middot; Zai Ebad</div>
      <div class="text-[11px] whitespace-nowrap" style="color:{p['text_muted']};">Ready to launch in 48h</div>
    </div>
    <div class="flex items-center gap-2 shrink-0">
      <a href="{esc(wa_url)}" target="_blank" class="px-3 py-1.5 rounded-lg font-semibold whitespace-nowrap transition hover:opacity-90"
         style="background:{p['accent_hex']};color:{p['accent_contrast']};">
        Launch Site
      </a>
      <button onclick="document.getElementById('studio-preview-badge').remove()" aria-label="Dismiss" class="px-1 text-base leading-none opacity-70 hover:opacity-100">&times;</button>
    </div>
  </div>

  <script>
    (function () {{
      const TOTAL_FRAMES = 72;
      const CONFIG = {{
        archetype: "{cd['archetype']}",
        bg: "{p['bg_hex']}",
        surface: "{p['surface_hex']}",
        accent: "{p['accent_hex']}",
        rim: "{p['rim_hex']}",
        text: "{p['text_primary']}",
        muted: "{p['text_muted']}",
        isDark: {str(is_dark).lower()},
        layers: {layers_json},
        startImgUrl: "{esc(cd['start_img_url'])}",
        explodedImgUrl: "{esc(cd['exploded_img_url'])}"
      }};

      const stage = document.getElementById("scrolly-stage");
      const canvas = document.getElementById("product-canvas");
      const ctx = canvas.getContext("2d");
      const loader = document.getElementById("scrolly-loader");
      const loaderPct = document.getElementById("loader-pct");
      const readout = document.getElementById("frame-readout");
      const manualScrub = document.getElementById("manual-scrub");

      const ov0 = document.getElementById("overlay-0");
      const ov30 = document.getElementById("overlay-30");
      const ov60 = document.getElementById("overlay-60");
      const ov90 = document.getElementById("overlay-90");

      const frames = new Array(TOTAL_FRAMES);
      let loadedImages = {{ start: null, exploded: null }};
      let isReady = false;
      let targetProgress = 0;
      let currentProgress = 0;
      let cssW = window.innerWidth;
      let cssH = window.innerHeight;
      let manualMode = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      function loadImage(url) {{
        return new Promise((resolve) => {{
          if (!url) return resolve(null);
          const img = new Image();
          img.onload = () => {{
            if (img.decode) {{
              img.decode().then(() => resolve(img)).catch(() => resolve(img));
            }} else {{
              resolve(img);
            }}
          }};
          img.onerror = () => resolve(null);
          img.src = url;
        }});
      }}

      function drawContainImage(c, img, w, h, scaleExtra, yOffset) {{
        if (!img || !img.naturalWidth) return;
        const padX = w * 0.06;
        const padY = h * 0.06;
        const availW = Math.max(120, w - padX * 2);
        const availH = Math.max(160, h - padY * 2);
        const ratio = Math.min(availW / img.naturalWidth, availH / img.naturalHeight) * scaleExtra;
        const dw = img.naturalWidth * ratio;
        const dh = img.naturalHeight * ratio;
        const cx = w / 2;
        const cy = h / 2 + yOffset;
        const dx = cx - dw / 2;
        const dy = cy - dh / 2;

        // Elliptical unit-circle mask scaled strictly inside dw/2 and dh/2
        // guarantees alpha reaches exact 0.0 BEFORE touching any image edge.
        const tmp = document.createElement("canvas");
        tmp.width = w;
        tmp.height = h;
        const tc = tmp.getContext("2d");
        tc.drawImage(img, dx, dy, dw, dh);
        tc.globalCompositeOperation = "destination-in";
        tc.save();
        tc.translate(cx, cy);
        tc.scale(Math.max(dw * 0.47, 60), Math.max(dh * 0.44, 60));
        const mask = tc.createRadialGradient(0, 0, 0.56, 0, 0, 1.0);
        mask.addColorStop(0, "rgba(0,0,0,1)");
        mask.addColorStop(0.74, "rgba(0,0,0,0.88)");
        mask.addColorStop(1, "rgba(0,0,0,0)");
        tc.fillStyle = mask;
        tc.fillRect(-1.5, -1.5, 3, 3);
        tc.restore();

        c.drawImage(tmp, 0, 0);
      }}

      function drawAutoExplodedAssembly(c, cx, cy, baseR, explode, frameRatio) {{
        const spread = explode * Math.min(baseR * 0.92, 130);
        // 1. Cross-drilled Carbon-Ceramic Rotor Disc (left-center)
        const rotorX = cx - spread * 0.25;
        c.save();
        c.translate(rotorX, cy);
        c.scale(0.82, 1.0);
        const discGrad = c.createRadialGradient(0, 0, baseR * 0.35, 0, 0, baseR);
        discGrad.addColorStop(0, "#1E222A");
        discGrad.addColorStop(0.75, "#333944");
        discGrad.addColorStop(1, "#12151A");
        c.beginPath();
        c.arc(0, 0, baseR, 0, Math.PI * 2);
        c.fillStyle = discGrad;
        c.fill();
        c.lineWidth = 2;
        c.strokeStyle = "#64748B";
        c.stroke();

        // Cross-drilled vents
        c.fillStyle = "#050505";
        for (let a = 0; a < 16; a++) {{
          const ang = (a / 16) * Math.PI * 2 + frameRatio * 0.4;
          for (let rStep = 0.54; rStep <= 0.86; rStep += 0.16) {{
            c.beginPath();
            c.arc(Math.cos(ang) * baseR * rStep, Math.sin(ang) * baseR * rStep, 2.5, 0, Math.PI * 2);
            c.fill();
          }}
        }}
        c.restore();

        // 2. Forged CNC Billet Hat (separated forward-left)
        const hatX = cx - spread * 0.95;
        c.save();
        c.translate(hatX, cy);
        c.scale(0.78, 1.0);
        const hatGrad = c.createLinearGradient(-baseR * 0.4, -baseR * 0.4, baseR * 0.4, baseR * 0.4);
        hatGrad.addColorStop(0, "#94A3B8");
        hatGrad.addColorStop(1, "#334155");
        c.beginPath();
        c.arc(0, 0, baseR * 0.42, 0, Math.PI * 2);
        c.fillStyle = hatGrad;
        c.fill();
        c.lineWidth = 1.6;
        c.strokeStyle = "#E2E8F0";
        c.stroke();
        c.beginPath();
        c.arc(0, 0, baseR * 0.16, 0, Math.PI * 2);
        c.fillStyle = CONFIG.bg;
        c.fill();
        c.restore();

        // 3. Anodized Crimson 6-Piston Monoblock Caliper Arc (separated right)
        const calX = cx + spread * 0.85;
        c.save();
        c.translate(calX, cy);
        c.beginPath();
        c.arc(0, 0, baseR * 0.92, -0.72, 0.72);
        c.arc(0, 0, baseR * 0.58, 0.72, -0.72, true);
        c.closePath();
        const calGrad = c.createLinearGradient(baseR * 0.4, -baseR * 0.7, baseR * 0.95, baseR * 0.7);
        calGrad.addColorStop(0, "#EF4444");
        calGrad.addColorStop(0.5, "#B91C1C");
        calGrad.addColorStop(1, "#7F1D1D");
        c.fillStyle = calGrad;
        c.fill();
        c.lineWidth = 1.6;
        c.strokeStyle = "#FCA5A5";
        c.stroke();
        c.restore();
      }}

      function drawCoffeeExplodedAssembly(c, cx, cy, baseW, explode) {{
        const spread = explode * Math.min(baseW * 0.28, 72);
        const layers = [
          {{ y: -1.45, w: 0.76, h: 0.22, fillTop: "#F59E0B", fillBot: "#B45309", rim: "#FDE68A" }}, // Crema crown
          {{ y: -0.5, w: 0.68, h: 0.18, fillTop: "#78350F", fillBot: "#451A03", rim: "#D97706" }},  // Ristretto core
          {{ y: 0.48, w: 0.84, h: 0.24, fillTop: "#D6D3D1", fillBot: "#78716C", rim: "#A8A29E" }},  // Steel filter basket
          {{ y: 1.45, w: 0.94, h: 0.28, fillTop: "#B84A27", fillBot: "#5C2412", rim: "#D97706" }},  // Walnut & brass base
        ];
        layers.forEach((ly) => {{
          const py = cy + ly.y * (20 + spread);
          const rw = baseW * ly.w;
          const rh = rw * ly.h;
          c.save();
          c.shadowColor = "rgba(35, 23, 16, 0.18)";
          c.shadowBlur = 22;
          c.shadowOffsetY = 10;
          const grad = c.createLinearGradient(cx - rw / 2, py, cx + rw / 2, py);
          grad.addColorStop(0, ly.fillTop);
          grad.addColorStop(1, ly.fillBot);
          c.beginPath();
          c.ellipse(cx, py, rw / 2, rh / 2, 0, 0, Math.PI * 2);
          c.fillStyle = grad;
          c.fill();
          c.shadowColor = "transparent";
          c.lineWidth = 1.6;
          c.strokeStyle = ly.rim;
          c.stroke();
          c.restore();
        }});
      }}

      function drawProceduralAssembly(c, w, h, explodeAmount, frameRatio, yOffset) {{
        const cx = w / 2;
        const cy = h / 2 + yOffset;
        const baseW = Math.min(w * 0.42, 340);

        const glow = c.createRadialGradient(cx, cy, 12, cx, cy, baseW * 1.15);
        glow.addColorStop(0, CONFIG.accent + "28");
        glow.addColorStop(0.6, CONFIG.accent + "0C");
        glow.addColorStop(1, "rgba(0,0,0,0)");
        c.fillStyle = glow;
        c.fillRect(0, 0, w, h);

        if (CONFIG.archetype === "auto") {{
          drawAutoExplodedAssembly(c, cx, cy, Math.min(w, h) * 0.20, explodeAmount, frameRatio);
          return;
        }}
        if (CONFIG.archetype === "coffee_bakery") {{
          drawCoffeeExplodedAssembly(c, cx, cy, baseW, explodeAmount);
          return;
        }}

        // Shaded 3D extruded architectural / precision discs for remaining archetypes
        const layers = CONFIG.layers;
        const count = layers.length;
        const baseH = baseW * 0.30;
        for (let i = count - 1; i >= 0; i--) {{
          const lyr = layers[i];
          const normIdx = i - (count - 1) / 2;
          const maxSpread = Math.min(h * 0.10, 68);
          const py = cy + normIdx * (14 + explodeAmount * maxSpread);
          const layerScale = 1 - i * 0.04;
          const rw = baseW * layerScale;
          const rh = baseH * layerScale;

          c.save();
          c.shadowColor = CONFIG.isDark ? "rgba(0,0,0,0.65)" : "rgba(15,23,42,0.14)";
          c.shadowBlur = 24;
          c.shadowOffsetY = 12;
          const grad = c.createLinearGradient(cx - rw / 2, py - rh / 2, cx + rw / 2, py + rh / 2);
          grad.addColorStop(0, CONFIG.isDark ? "#23262F" : "#FFFFFF");
          grad.addColorStop(1, CONFIG.isDark ? "#101218" : "#DFDBD0");
          c.beginPath();
          c.ellipse(cx, py, rw / 2, rh / 2, 0, 0, Math.PI * 2);
          c.fillStyle = grad;
          c.fill();
          c.shadowColor = "transparent";
          c.lineWidth = 1.6;
          c.strokeStyle = lyr.color;
          c.stroke();
          c.restore();
        }}
      }}

      function drawOppositeCallouts(c, w, h, t, explode) {{
        // Draw precision callouts ONLY on wide desktop (>=1200px) and strictly on the
        // opposite side of the active story card so zero overlap occurs.
        if (w < 1200 || explode < 0.32) return;
        const showRight = t < 0.45; // #overlay-30 is on the left
        const side = showRight ? 1 : -1;
        const alpha = Math.min(1, (explode - 0.32) / 0.25);

        CONFIG.layers.forEach((lyr, origIdx) => {{
          const matchesSide = showRight ? (origIdx % 2 === 0) : (origIdx % 2 === 1);
          if (!matchesSide) return;
          const yPos = h * (0.24 + origIdx * 0.17);
          const xStart = w / 2 + side * Math.min(155, w * 0.11);
          const xEnd = w / 2 + side * Math.min(265, w * 0.19);
          c.save();
          c.globalAlpha = alpha * 0.9;
          c.strokeStyle = lyr.color;
          c.lineWidth = 1.4;
          c.beginPath();
          c.moveTo(xStart, yPos);
          c.lineTo(xEnd, yPos);
          c.stroke();

          c.fillStyle = lyr.color;
          c.beginPath();
          c.arc(xStart, yPos, 3, 0, Math.PI * 2);
          c.fill();

          c.fillStyle = CONFIG.text;
          c.font = "600 12px 'JetBrains Mono', monospace";
          c.textAlign = side > 0 ? "left" : "right";
          c.fillText(lyr.code + " · " + lyr.name, xEnd + side * 10, yPos + 4);
          c.restore();
        }});
      }}

      function preRenderFrame(index, frameW, frameH) {{
        const off = document.createElement("canvas");
        off.width = frameW;
        off.height = frameH;
        const oc = off.getContext("2d");

        oc.fillStyle = CONFIG.bg;
        oc.fillRect(0, 0, frameW, frameH);

        const t = index / (TOTAL_FRAMES - 1);
        let explode = 0;
        if (t <= 0.60) {{
          explode = Math.sin((t / 0.60) * (Math.PI / 2));
        }} else {{
          explode = Math.cos(((t - 0.60) / 0.40) * (Math.PI / 2));
        }}
        explode = Math.max(0, Math.min(1, explode));

        // At 0% scroll, nudge product downward so upper-center #overlay-0 sits in clean air
        const heroDrop = Math.max(0, 1 - t / 0.22) * Math.min(frameH * 0.22, 175);

        if (loadedImages.start && loadedImages.exploded) {{
          // Crisp transition window (0.24..0.42) eliminates muddy mid-scroll ghosting
          const blend = Math.max(0, Math.min(1, (explode - 0.24) / 0.18));
          if (blend < 0.99) {{
            oc.save();
            oc.globalAlpha = 1 - blend;
            drawContainImage(oc, loadedImages.start, frameW, frameH, 0.80 + explode * 0.08, heroDrop);
            oc.restore();
          }}
          if (blend > 0.01) {{
            oc.save();
            oc.globalAlpha = blend;
            drawContainImage(oc, loadedImages.exploded, frameW, frameH, 0.88 + explode * 0.07, 0);
            oc.restore();
          }}
          drawOppositeCallouts(oc, frameW, frameH, t, explode);
        }} else if (loadedImages.start) {{
          const blend = Math.max(0, Math.min(1, (explode - 0.24) / 0.20));
          if (blend < 0.99) {{
            oc.save();
            oc.globalAlpha = 1 - blend;
            drawContainImage(oc, loadedImages.start, frameW, frameH, 0.80 + explode * 0.08, heroDrop);
            oc.restore();
          }}
          if (blend > 0.01) {{
            oc.save();
            oc.globalAlpha = blend;
            drawProceduralAssembly(oc, frameW, frameH, explode, t, 0);
            oc.restore();
          }}
          drawOppositeCallouts(oc, frameW, frameH, t, explode);
        }} else {{
          drawProceduralAssembly(oc, frameW, frameH, explode, t, heroDrop);
          drawOppositeCallouts(oc, frameW, frameH, t, explode);
        }}

        return off;
      }}

      function paintFrameIndex(idx) {{
        const frame = frames[idx];
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.fillStyle = CONFIG.bg;
        ctx.fillRect(0, 0, cssW, cssH);
        if (frame) {{
          ctx.drawImage(frame, 0, 0, cssW, cssH);
        }}
      }}

      function resizeAndRebuildFrames() {{
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        cssW = Math.max(320, canvas.clientWidth || window.innerWidth);
        cssH = Math.max(480, canvas.clientHeight || window.innerHeight);
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);

        for (let i = 0; i < TOTAL_FRAMES; i++) {{
          frames[i] = preRenderFrame(i, cssW, cssH);
        }}
        const idx = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.round(currentProgress * (TOTAL_FRAMES - 1))));
        paintFrameIndex(idx);
      }}

      function updateStoryOverlays(p) {{
        const fadeBand = (val, start, peakStart, peakEnd, end) => {{
          if (val < start || val > end) return 0;
          if (val >= peakStart && val <= peakEnd) return 1;
          if (val < peakStart) return (val - start) / (peakStart - start);
          return (end - val) / (end - peakEnd);
        }};

        // Strictly separated bands so #overlay-30 & #overlay-60 never overlap
        const a0 = fadeBand(p, -0.05, 0.0, 0.13, 0.21);
        const a30 = fadeBand(p, 0.22, 0.27, 0.37, 0.43);
        const a60 = fadeBand(p, 0.48, 0.54, 0.67, 0.74);
        const a90 = fadeBand(p, 0.78, 0.85, 1.0, 1.05);

        ov0.style.opacity = a0.toFixed(3);
        ov0.style.transform = `translateY(${{(1 - a0) * 14}}px)`;

        ov30.style.opacity = a30.toFixed(3);
        ov60.style.opacity = a60.toFixed(3);

        ov90.style.opacity = a90.toFixed(3);
        ov90.style.pointerEvents = a90 > 0.35 ? "auto" : "none";
      }}

      function renderLoop() {{
        if (!isReady) return;
        currentProgress += (targetProgress - currentProgress) * 0.18;
        const idx = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.round(currentProgress * (TOTAL_FRAMES - 1))));
        paintFrameIndex(idx);
        readout.textContent = "FRAME " + String(idx + 1).padStart(2, "0") + " / " + TOTAL_FRAMES;
        manualScrub.value = idx;
        updateStoryOverlays(currentProgress);
        requestAnimationFrame(renderLoop);
      }}

      function onScrollUpdate() {{
        if (manualMode) return;
        const rect = stage.getBoundingClientRect();
        const scrollable = stage.offsetHeight - window.innerHeight;
        if (scrollable <= 0) return;
        const scrolled = -rect.top;
        targetProgress = Math.max(0, Math.min(1, scrolled / scrollable));
      }}

      manualScrub.addEventListener("input", (e) => {{
        manualMode = true;
        targetProgress = Number(e.target.value) / (TOTAL_FRAMES - 1);
      }});

      window.addEventListener("scroll", () => {{
        manualMode = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        onScrollUpdate();
      }}, {{ passive: true }});

      let resizeTimer = null;
      window.addEventListener("resize", () => {{
        if (!isReady) return;
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(resizeAndRebuildFrames, 100);
      }});

      async function boot() {{
        loaderPct.textContent = "25%";
        const [sImg, eImg] = await Promise.all([
          loadImage(CONFIG.startImgUrl),
          loadImage(CONFIG.explodedImgUrl),
        ]);
        loadedImages.start = sImg;
        loadedImages.exploded = eImg;
        loaderPct.textContent = "75%";

        onScrollUpdate();
        currentProgress = targetProgress;
        resizeAndRebuildFrames();
        updateStoryOverlays(currentProgress);
        loaderPct.textContent = "100%";
        isReady = true;

        loader.style.opacity = "0";
        setTimeout(() => loader.remove(), 420);
        requestAnimationFrame(renderLoop);
      }}

      boot();
    }})();

    function openBookingModal(serviceName) {{
      const m = document.getElementById("booking-modal");
      const inp = document.getElementById("modal-service-input");
      if (inp && serviceName) inp.value = serviceName;
      m.classList.remove("hidden");
      m.classList.add("flex");
      document.body.style.overflow = "hidden";
    }}
    function closeBookingModal() {{
      const m = document.getElementById("booking-modal");
      if (!m || m.classList.contains("hidden")) return;
      m.classList.add("hidden");
      m.classList.remove("flex");
      document.body.style.overflow = "";
    }}
    document.addEventListener("keydown", (e) => {{
      if (e.key === "Escape") closeBookingModal();
    }});
    function submitPreviewForm(e) {{
      e.preventDefault();
      closeBookingModal();
      const t = document.createElement("div");
      t.className = "fixed top-20 right-5 z-50 bg-slate-950 text-white px-5 py-4 rounded-xl shadow-2xl max-w-sm text-xs leading-relaxed border border-white/15";
      t.innerHTML = "<div class='font-bold mb-1'>Interactive Preview Confirmed</div><div class='text-slate-300'>When live on {bname_js}&rsquo;s domain, every inquiry lands directly in your inbox &amp; phone.</div>";
      document.body.appendChild(t);
      setTimeout(() => t.remove(), 5000);
    }}
  </script>
</body>
</html>
"""
