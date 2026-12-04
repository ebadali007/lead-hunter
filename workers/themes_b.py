import html as html_lib
from typing import Any, Dict

from workers.themes_common import ICONS, render_brand_logo, render_shared_tail


# =============================================================================
# 6. ROOFING CONTRACTORS — Deep Slate Navy (#1e2e4f) + Amber Gold (#f19e1f) + Sora/Oswald
# Signature: Pill Nav (#f4f8ff), Rounded Full-Bleed Hero + 3 Trust Cards,
#            Dark Navy Flex-Expanding Interactive Service Accordion Cards
# =============================================================================
def render_roofing(ctx: Dict[str, Any]) -> str:
    ap = ctx["asset_prefix"]
    logo_hdr = render_brand_logo("roofing", ctx["bname_raw"], "#1e2e4f", "#f19e1f", "#1e2e4f")
    logo_ftr = render_brand_logo("roofing", ctx["bname_raw"], "#293a5b", "#f19e1f", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#f19e1f]">{ICONS["star"] * 5}</span>'

    services = [
        ("Roof Replacement", "Complete architectural shingle & standing-seam metal roof replacements built for decades of storm protection.", f"{ap}/roofing_hero.jpg"),
        ("Leak & Storm Repair", "Rapid emergency leak tracing, flashing repair, and wind-damage restoration across " + ctx["city_raw"] + ".", f"{ap}/roofing_about.jpg"),
        ("Commercial Flat Roofing", "TPO, EPDM, and high-durability commercial flat-roof coatings backed by full manufacturer warranties.", f"{ap}/roofing_hero.jpg"),
        ("Gutter & Inspection Care", "Seamless gutter installation, soffit ventilation upgrades, and 25-point seasonal roof inspections.", f"{ap}/roofing_about.jpg"),
    ]
    accordion_cards = ""
    for idx, (title, desc, img) in enumerate(services):
        accordion_cards += f"""
        <div class="roof-card group relative rounded-[30px] overflow-hidden cursor-pointer flex-1 min-h-[420px] lg:h-[520px]"
             onclick="openBookingModal('{html_lib.escape(title)}')">
          <img src="{img}" alt="{html_lib.escape(title)}" class="absolute inset-0 w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
          <div class="absolute inset-0 bg-gradient-to-t from-[#1e2e4f]/95 via-[#1e2e4f]/35 to-transparent"></div>
          <div class="absolute top-6 right-6 w-12 h-12 rounded-full bg-[#f19e1f] text-[#1e2e4f] flex items-center justify-center font-bold transition-all duration-500 group-hover:bg-[#1e2e4f] group-hover:text-white shadow-lg">
            0{idx + 1}
          </div>
          <!-- Center Hover Pop CTA -->
          <div class="roof-pop-btn absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 z-10">
            <span class="pill-btn-amber inline-flex items-center gap-3 pl-6 pr-2 py-2 rounded-full bg-[#f19e1f] text-[#1e2e4f] font-semibold text-sm shadow-xl whitespace-nowrap">
              <span>Request Estimate</span>
              <span class="w-9 h-9 rounded-full bg-[#1e2e4f] text-white flex items-center justify-center">{ICONS["arrow_ne"]}</span>
            </span>
          </div>
          <!-- Frosted Bottom Caption -->
          <div class="absolute inset-x-4 bottom-4 p-5 rounded-2xl bg-[#1e2e4f]/75 backdrop-blur-md border border-white/15 text-white transition-all duration-500">
            <h3 class="text-xl font-bold mb-1">{html_lib.escape(title)}</h3>
            <p class="text-xs sm:text-sm text-[#cfd8e8] leading-relaxed">{html_lib.escape(desc)}</p>
          </div>
        </div>
        """

    faqs = [
        ("How quickly can you inspect my roof?", f"Our {ctx['city_raw']} inspection team typically schedules same-week visits and emergency storm checks within 24 hours."),
        ("Are your roof replacements insured & warrantied?", "Yes — every project is fully insured and covered by both our workmanship guarantee and manufacturer material warranties."),
        ("Do you provide written estimates upfront?", "Always. You receive a clear, itemized quote with photos of your roof before any work begins — zero hidden charges."),
    ]
    faq_html = "".join(
        f"""
        <details class="group bg-[#f4f8ff] border border-[#e6ebf6] rounded-2xl p-5 open:bg-white open:shadow-md transition-all">
          <summary class="flex items-center justify-between cursor-pointer font-semibold text-[#1e2e4f] text-base list-none">
            <span>{html_lib.escape(q)}</span>
            <span class="w-8 h-8 rounded-full bg-[#1e2e4f] text-white flex items-center justify-center text-sm shrink-0 group-open:bg-[#f19e1f] group-open:rotate-45 transition-all">+</span>
          </summary>
          <p class="mt-3 text-sm text-[#616a7e] leading-relaxed">{html_lib.escape(a)}</p>
        </details>
        """
        for q, a in faqs
    )

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Licensed Roofing Specialists in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Sora:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Sora', sans-serif; color: #616a7e; background: #ffffff; }}
    .font-oswald {{ font-family: 'Oswald', sans-serif; }}
    .nav-link {{ color: #1e2e4f; transition: all 0.5s ease-in-out; }}
    .nav-link:hover {{ color: #f19e1f; }}
    .roof-btn-amber {{
      background: #f19e1f; color: #1e2e4f; border-radius: 32px; height: 56px;
      transition: all 0.5s ease-in-out;
    }}
    .roof-btn-amber:hover {{ background: #1e2e4f; color: #ffffff; }}
    .roof-btn-amber:hover .btn-circle {{ background: #f19e1f; color: #1e2e4f; transform: rotate(45deg); }}
    .roof-btn-white {{
      background: #ffffff; color: #1e2e4f; border-radius: 32px; height: 56px;
      transition: all 0.5s ease-in-out;
    }}
    .roof-btn-white:hover {{ background: #f19e1f; color: #ffffff; }}
    .btn-circle {{ transition: all 0.5s ease-in-out; }}
    .roof-card {{ transition: flex-grow 0.6s cubic-bezier(0.22, 1, 0.36, 1), transform 0.5s ease; flex: 1 1 0%; }}
    @media (min-width: 1024px) {{
      .roof-accordion:hover .roof-card {{ flex-grow: 0.85; }}
      .roof-accordion .roof-card:hover {{ flex-grow: 1.85; }}
    }}
    .roof-pop-btn {{ transform: translate(-50%, -50%) scale(0); opacity: 0; transition: transform 0.5s ease, opacity 0.5s ease; }}
    .roof-card:hover .roof-pop-btn {{ transform: translate(-50%, -50%) scale(1); opacity: 1; }}
    .navy-pattern {{
      background-color: #1e2e4f;
      background-image: radial-gradient(rgba(255,255,255,0.06) 1px, transparent 1px);
      background-size: 24px 24px;
    }}
    .reveal {{ opacity: 0; transform: translateY(28px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- FRAMED HEADER SHELL -->
  <header class="sticky top-0 z-40 bg-white/95 backdrop-blur-md">
    <div class="max-w-[1440px] mx-auto px-4 sm:px-10 py-4 flex items-center justify-between gap-4">
      <a href="#" class="text-lg">{logo_hdr}</a>

      <!-- Centered Sky-Blue Pill Navigation -->
      <nav class="hidden lg:flex items-center gap-1 bg-[#f4f8ff] p-1.5 rounded-full border border-[#e6ebf6]">
        <a href="#" class="px-5 py-2 rounded-full bg-[#1e2e4f] text-white text-sm font-medium">Home</a>
        <a href="#about" class="nav-link px-5 py-2 text-sm font-medium">About</a>
        <a href="#services" class="nav-link px-5 py-2 text-sm font-medium">Services</a>
        <a href="#reviews" class="nav-link px-5 py-2 text-sm font-medium">Reviews</a>
        <a href="#faq" class="nav-link px-5 py-2 text-sm font-medium">FAQs</a>
      </nav>

      <button onclick="openBookingModal('Free Roof Inspection')" class="roof-btn-amber inline-flex items-center gap-3 pl-6 pr-2 font-semibold text-sm shadow-sm">
        <span>Get Free Quote</span>
        <span class="btn-circle w-10 h-10 rounded-full bg-[#1e2e4f] text-white flex items-center justify-center">{ICONS["arrow_ne"]}</span>
      </button>
    </div>
  </header>

  <!-- ROUNDED FULL-BLEED PHOTO HERO -->
  <section class="max-w-[1440px] mx-auto px-4 sm:px-10 pb-12">
    <div class="relative rounded-[32px] overflow-hidden min-h-[620px] lg:min-h-[680px] flex items-end">
      <img src="{ap}/roofing_hero.jpg" alt="{ctx['bname']}" class="absolute inset-0 w-full h-full object-cover" />
      <div class="absolute inset-0 bg-gradient-to-tr from-[#1e2e4f]/95 via-[#1e2e4f]/55 to-transparent"></div>

      <!-- 3 Floating Crisp White Trust Cards -->
      <div class="hidden md:flex flex-col gap-3 absolute top-8 right-8 z-10">
        <div class="bg-white/95 backdrop-blur-md px-4 py-3 rounded-2xl shadow-xl flex items-center gap-3 text-[#1e2e4f]">
          <span class="w-9 h-9 rounded-xl bg-[#fff4e3] text-[#f19e1f] flex items-center justify-center">{ICONS["shield"]}</span>
          <div><div class="text-xs font-bold">Fully Insured</div><div class="text-[11px] text-[#616a7e]">Licensed Local Crew</div></div>
        </div>
        <div class="bg-white/95 backdrop-blur-md px-4 py-3 rounded-2xl shadow-xl flex items-center gap-3 text-[#1e2e4f]">
          <span class="w-9 h-9 rounded-xl bg-[#f4f8ff] text-[#1e2e4f] flex items-center justify-center">{ICONS["clock"]}</span>
          <div><div class="text-xs font-bold">Same-Week Service</div><div class="text-[11px] text-[#616a7e]">Fast Storm Response</div></div>
        </div>
        <div class="bg-white/95 backdrop-blur-md px-4 py-3 rounded-2xl shadow-xl flex items-center gap-3 text-[#1e2e4f]">
          <span class="w-9 h-9 rounded-xl bg-[#ecfdf5] text-[#3bad20] flex items-center justify-center">{ICONS["check"]}</span>
          <div><div class="text-xs font-bold">Clean Jobsite Promise</div><div class="text-[11px] text-[#616a7e]">Magnet Nail Sweep</div></div>
        </div>
      </div>

      <!-- Left Copy Stack -->
      <div class="relative z-10 p-7 sm:p-14 max-w-3xl text-white">
        <div class="inline-flex items-center gap-3 px-4 py-2 rounded-full bg-white/10 backdrop-blur-md border border-white/20 mb-6">
          <span class="font-bold text-sm text-white">{ctx['rating_str']}/5</span>
          {stars}
          <span class="text-xs text-[#cfd8e8]">{ctx['reviews_count']}+ Verified Reviews in {ctx['city']}</span>
        </div>

        <h1 class="text-4xl sm:text-6xl lg:text-[74px] font-extrabold leading-[1.03] tracking-tight text-white">
          Built to Weather Every Storm.
        </h1>

        <p class="mt-5 text-base sm:text-lg text-[#cfd8e8] max-w-xl leading-relaxed">
          {ctx['bname']} delivers precision roof replacements, leak repairs, and honest inspections for {ctx['city']} homeowners and businesses.
        </p>

        <div class="mt-8 flex flex-wrap items-center gap-4">
          <button onclick="openBookingModal('Roof Estimate')" class="roof-btn-amber inline-flex items-center gap-3 pl-7 pr-2 font-semibold text-sm shadow-lg">
            <span>Get a Free Quote</span>
            <span class="btn-circle w-10 h-10 rounded-full bg-[#1e2e4f] text-white flex items-center justify-center">{ICONS["arrow_ne"]}</span>
          </button>
          <a href="{ctx['phone_href']}" class="roof-btn-white inline-flex items-center gap-3 pl-7 pr-6 font-semibold text-sm shadow-lg">
            {ICONS["phone"]} <span>{ctx['phone']}</span>
          </a>
        </div>
      </div>
    </div>
  </section>

  <!-- SPLIT ABOUT + 4 KPI COUNTERS -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-10 py-20 reveal">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
      <div class="lg:col-span-5 relative">
        <img src="{ap}/roofing_about.jpg" alt="Lead Roofer at {ctx['bname']}" class="w-full rounded-[30px] object-cover aspect-[4/4.3] shadow-xl" />
        <div class="absolute -bottom-5 left-5 right-5 bg-[#1e2e4f] text-white p-5 rounded-2xl border-l-4 border-[#f19e1f] shadow-xl">
          <div class="text-xs uppercase tracking-wider text-[#f19e1f] font-bold">Direct Craftsmanship</div>
          <div class="text-sm font-medium mt-1">“We inspect every shingle ourselves and stand behind every nail we drive.”</div>
        </div>
      </div>

      <div class="lg:col-span-7 pt-6 lg:pt-0">
        <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#f19e1f] mb-3">ABOUT {ctx['bname']}</div>
        <h2 class="text-3xl sm:text-5xl font-bold text-[#1e2e4f] leading-tight">
          Trusted Local Roofers Serving {ctx['city']} Homes
        </h2>
        <p class="mt-5 text-base leading-relaxed text-[#616a7e]">
          Whether you are dealing with an urgent roof leak, aging shingles, or planning a complete architectural upgrade, {ctx['bname']} combines durable materials, clear pricing, and spotless jobsite cleanup.
        </p>

        <div class="mt-9 grid grid-cols-2 sm:grid-cols-4 gap-5 pt-8 border-t border-[#e6ebf6]">
          <div>
            <div class="font-oswald text-4xl font-bold text-[#1e2e4f]">500<span class="text-[#f19e1f]">+</span></div>
            <div class="text-xs font-medium text-[#616a7e] mt-1">Roofs Completed</div>
          </div>
          <div>
            <div class="font-oswald text-4xl font-bold text-[#1e2e4f]">{ctx['rating_str']}<span class="text-[#f19e1f]">★</span></div>
            <div class="text-xs font-medium text-[#616a7e] mt-1">Google Rating</div>
          </div>
          <div>
            <div class="font-oswald text-4xl font-bold text-[#1e2e4f]">100<span class="text-[#f19e1f]">%</span></div>
            <div class="text-xs font-medium text-[#616a7e] mt-1">Insured &amp; Licensed</div>
          </div>
          <div>
            <div class="font-oswald text-4xl font-bold text-[#1e2e4f]">18<span class="text-[#f19e1f]">+</span></div>
            <div class="text-xs font-medium text-[#616a7e] mt-1">Years Experience</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- DARK NAVY INTERACTIVE FLEX-EXPANDING SERVICES ACCORDION -->
  <section id="services" class="navy-pattern py-24 text-white reveal">
    <div class="max-w-7xl mx-auto px-5 sm:px-10">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-end mb-14">
        <div class="lg:col-span-6">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#f19e1f] mb-3">OUR SERVICES</div>
          <h2 class="text-3xl sm:text-5xl font-bold leading-tight">Built Strong. Installed Right.</h2>
        </div>
        <div class="lg:col-span-6 border-l-2 border-[#f19e1f] pl-6 text-[#b7c1d5] text-sm sm:text-base leading-relaxed">
          Hover any service below to explore our specialized residential &amp; commercial roofing systems across {ctx['city']}.
        </div>
      </div>

      <div class="roof-accordion flex flex-col lg:flex-row gap-5">
        {accordion_cards}
      </div>
    </div>
  </section>

  <!-- TRANSPARENT QUOTE BANNER -->
  <section class="max-w-7xl mx-auto px-5 sm:px-10 py-20 reveal">
    <div class="rounded-[32px] bg-[#fff4e3] border border-[#f19e1f]/30 p-8 sm:p-14 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-8">
      <div class="max-w-2xl">
        <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#e09017] mb-2">QUOTE REQUEST</div>
        <h2 class="text-3xl sm:text-4xl font-bold text-[#1e2e4f]">Honest Inspections &amp; Transparent Estimates</h2>
        <p class="mt-3 text-sm sm:text-base text-[#616a7e]">Get a detailed photo inspection report and upfront written quote with zero pressure — starting from transparent per-square rates.</p>
      </div>
      <button onclick="openBookingModal('Free Inspection & Quote')" class="roof-btn-amber inline-flex items-center gap-3 pl-7 pr-2 font-semibold text-sm shrink-0 shadow-md">
        <span>Schedule Inspection</span>
        <span class="btn-circle w-10 h-10 rounded-full bg-[#1e2e4f] text-white flex items-center justify-center">{ICONS["arrow_ne"]}</span>
      </button>
    </div>
  </section>

  <!-- TESTIMONIAL & FAQ -->
  <section id="reviews" class="max-w-7xl mx-auto px-5 sm:px-10 pb-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-start reveal">
    <div class="lg:col-span-5 bg-[#1e2e4f] text-white rounded-[30px] p-8 sm:p-10">
      <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#f19e1f] mb-4">CLIENT REVIEW</div>
      <div class="mb-5">{stars}</div>
      <blockquote class="text-xl sm:text-2xl font-semibold leading-snug">“{ctx['review_quote']}”</blockquote>
      <div class="mt-6 pt-5 border-t border-white/15 text-xs text-[#b7c1d5]">
        Verified {ctx['city']} Homeowner · {ctx['rating_str']}★ Average ({ctx['reviews_count']}+ Reviews)
      </div>
    </div>

    <div id="faq" class="lg:col-span-7 space-y-4">
      <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#f19e1f]">COMMON QUESTIONS</div>
      <h2 class="text-3xl font-bold text-[#1e2e4f] mb-4">Frequently Asked Questions</h2>
      {faq_html}
    </div>
  </section>

  <!-- DARK NAVY FOOTER -->
  <footer class="navy-pattern text-white pt-16 pb-10">
    <div class="max-w-7xl mx-auto px-5 sm:px-10">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8 pb-12 border-b border-white/15">
        <div>
          <div class="text-lg mb-4">{logo_ftr}</div>
          <p class="text-sm text-[#b7c1d5] leading-relaxed">Reliable residential &amp; commercial roofing specialists protecting properties across {ctx['city']}.</p>
        </div>
        <div class="space-y-2.5 text-sm text-[#b7c1d5]">
          <div class="font-bold text-white mb-2">Contact Us</div>
          <p class="flex items-start gap-2.5">{ICONS["pin"]} <span>{ctx['addr']}</span></p>
          <p class="flex items-center gap-2.5">{ICONS["phone"]} <a href="{ctx['phone_href']}" class="hover:text-[#f19e1f] transition">{ctx['phone']}</a></p>
          <p class="flex items-center gap-2.5">{ICONS["mail"]} <span>{ctx['email']}</span></p>
        </div>
        <div class="flex flex-col md:items-end justify-between">
          <div class="flex flex-wrap gap-3 text-sm text-[#b7c1d5]">
            <a href="#" class="hover:text-[#f19e1f]">Home</a> /
            <a href="#about" class="hover:text-[#f19e1f]">About</a> /
            <a href="#services" class="hover:text-[#f19e1f]">Services</a> /
            <a href="#faq" class="hover:text-[#f19e1f]">FAQs</a>
          </div>
          <div class="text-xs text-[#8f9cb5] mt-6">© 2026 {ctx['bname']}. All rights reserved.</div>
        </div>
      </div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Request Your Free Roof Quote", f"Our {ctx['city_raw']} crew will confirm your inspection slot shortly.", "#f19e1f", "#1e2e4f")}
</body>
</html>"""


# =============================================================================
# 7. BOUTIQUE HOTELS — Champagne Taupe (#b99c87) + Obsidian Midnight (#191628) + Playfair Display
# Signature: Dual-Tone Angled Topbar, Flush Taupe Logo Tab, Curtain-Sweep .thm-btn,
#            Pulsing Ripple Play Button, Overlapping Check-Availability Bar, Shine Room Cards
# =============================================================================
def render_hotel(ctx: Dict[str, Any]) -> str:
    ap = ctx["asset_prefix"]
    logo_tab = render_brand_logo("hotel", ctx["bname_raw"], "#191628", "#b99c87", "#ffffff")
    logo_ftr = render_brand_logo("hotel", ctx["bname_raw"], "#231f38", "#b99c87", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#b99c87]">{ICONS["star"] * 5}</span>'

    rooms = [
        ("Signature King Suite", "$245", "48 m² · 2 Guests · Balcony View", f"{ap}/hotel_room.jpg"),
        ("Executive Terrace Room", "$310", "62 m² · 3 Guests · Lounge Access", f"{ap}/hotel_hero.jpg"),
        ("Grand Heritage Suite", "$420", "85 m² · 4 Guests · Private Concierge", f"{ap}/hotel_room.jpg"),
    ]
    room_cards = ""
    for title, rate, meta, img in rooms:
        room_cards += f"""
        <article class="room-card group bg-white border border-black/5 overflow-hidden shadow-sm hover:shadow-xl transition-all duration-500">
          <div class="room-img-wrap relative overflow-hidden aspect-[4/3]">
            <img src="{img}" alt="{html_lib.escape(title)}" class="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
            <span class="absolute top-4 left-4 px-4 py-1.5 bg-[#191628] text-white text-xs font-medium tracking-wider">
              <strong class="text-[#b99c87] text-sm">{rate}</strong> / night
            </span>
          </div>
          <div class="p-7">
            <div class="text-xs uppercase tracking-widest text-[#b99c87] font-medium mb-2">{html_lib.escape(meta)}</div>
            <h3 class="font-playfair text-2xl font-semibold text-[#191628] group-hover:text-[#b99c87] transition-colors">{html_lib.escape(title)}</h3>
            <p class="mt-2.5 text-sm text-[#585b6b] leading-relaxed">Bespoke Italian linens, rainfall marble shower, curated mini-bar, and complimentary morning breakfast.</p>
            <button onclick="openBookingModal('{html_lib.escape(title)}')" class="mt-5 inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#191628] hover:text-[#b99c87] transition">
              Reserve Suite {ICONS["arrow_r"]}
            </button>
          </div>
        </article>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Luxury Boutique Stay in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Roboto', sans-serif; color: #585b6b; background: #ffffff; }}
    .font-playfair {{ font-family: 'Playfair Display', serif; }}
    /* Curtain Fill Hover (.thm-btn) */
    .thm-btn {{
      position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: #b99c87; color: #ffffff; border-radius: 0; overflow: hidden; z-index: 1;
      transition: color 0.5s ease;
    }}
    .thm-btn::before {{
      content: ""; position: absolute; inset: 0; background: #191628; z-index: -1;
      transform: scaleX(0); transform-origin: right; transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .thm-btn:hover::before {{ transform: scaleX(1); transform-origin: left; }}
    /* Pulsing Ripple Play Keyframes */
    @keyframes ripple {{
      0% {{ box-shadow: 0 0 0 0 rgba(255,255,255,0.45), 0 0 0 14px rgba(255,255,255,0.2); }}
      100% {{ box-shadow: 0 0 0 18px rgba(255,255,255,0.2), 0 0 0 42px rgba(255,255,255,0); }}
    }}
    .ripple-play {{ animation: ripple 2s linear infinite; }}
    /* Diagonal Shine Sweep on Room Cards */
    .room-img-wrap::after {{
      content: ""; position: absolute; top: 0; left: -85%; width: 55%; height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255,255,255,0.32), transparent);
      transform: skewX(-25deg); transition: left 0.75s ease;
    }}
    .room-card:hover .room-img-wrap::after {{ left: 135%; }}
    /* Infinite Room Marquee */
    @keyframes marquee {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-50%); }} }}
    .hotel-marquee {{ display: flex; width: max-content; animation: marquee 24s linear infinite; }}
    .reveal {{ opacity: 0; transform: translateY(28px); transition: all 0.75s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- DUAL-TONE ANGLED TOPBAR -->
  <div class="hidden md:grid grid-cols-12 text-xs text-white overflow-hidden">
    <div class="col-span-7 bg-[#191628] py-2.5 pl-8 pr-6 flex items-center gap-6">
      <span class="inline-flex items-center gap-2 text-white/85">{ICONS["phone"]} {ctx['phone']}</span>
      <span class="inline-flex items-center gap-2 text-white/85 truncate">{ICONS["pin"]} {ctx['addr']}</span>
    </div>
    <div class="col-span-5 bg-[#b99c87] py-2.5 px-8 flex items-center justify-end gap-5 -ml-6" style="clip-path: polygon(22px 0, 100% 0, 100% 100%, 0 100%);">
      <span class="font-medium">Welcome to {ctx['bname']}</span>
      <span class="opacity-85">24/7 Concierge</span>
    </div>
  </div>

  <!-- STICKY WHITE NAVBAR WITH FLUSH TAUPE LOGO TAB -->
  <header class="sticky top-0 z-40 bg-white shadow-sm">
    <div class="flex items-center justify-between pr-4 sm:pr-10 h-20">
      <a href="#" class="bg-[#b99c87] h-full px-6 sm:px-9 flex items-center rounded-r-full text-base sm:text-lg max-w-[280px] sm:max-w-none">
        {logo_tab}
      </a>

      <nav class="hidden lg:flex items-center gap-8 font-playfair text-[17px] font-medium text-[#191628]">
        <a href="#" class="border-b-2 border-[#b99c87] pb-0.5 text-[#b99c87]">Home</a>
        <a href="#about" class="hover:text-[#b99c87] transition-colors duration-300">About</a>
        <a href="#rooms" class="hover:text-[#b99c87] transition-colors duration-300">Suites</a>
        <a href="#amenities" class="hover:text-[#b99c87] transition-colors duration-300">Facilities</a>
        <a href="#reviews" class="hover:text-[#b99c87] transition-colors duration-300">Guests</a>
      </nav>

      <div class="flex items-center gap-4">
        <a href="{ctx['phone_href']}" class="hidden xl:flex items-center gap-2.5">
          <span class="w-10 h-10 rounded-full bg-[#b99c87] text-white flex items-center justify-center">{ICONS["phone"]}</span>
          <span class="text-xs leading-tight"><span class="block text-[#585b6b]">Call Anytime</span><strong class="text-[#191628]">{ctx['phone']}</strong></span>
        </a>
        <button onclick="openBookingModal('Direct Room Reservation')" class="thm-btn px-6 py-3.5 text-sm font-medium">
          Booking Online
        </button>
      </div>
    </div>
  </header>

  <!-- FULL-BLEED RESORT HERO -->
  <section class="relative min-h-[640px] flex items-center bg-[#191628] text-white overflow-hidden">
    <img src="{ap}/hotel_hero.jpg" alt="{ctx['bname']}" class="absolute inset-0 w-full h-full object-cover opacity-55" />
    <div class="absolute inset-0 bg-gradient-to-r from-[#191628]/90 via-[#191628]/55 to-transparent"></div>

    <div class="relative z-10 max-w-7xl mx-auto px-5 sm:px-10 py-24 w-full grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-8">
        <div class="font-playfair italic text-[#b99c87] text-lg mb-3">Welcome To {ctx['city']}'s Finest Sanctuary</div>
        <h1 class="font-playfair text-4xl sm:text-6xl lg:text-[66px] font-semibold leading-[1.15]">
          Timeless Comfort &amp; <span class="text-[#b99c87]">Boutique Elegance</span>
        </h1>
        <p class="mt-5 text-white/75 text-base max-w-xl leading-relaxed">
          Experience curated suites, serene hospitality, and effortless direct reservations at {ctx['bname']} — right in the heart of {ctx['city']}.
        </p>

        <div class="mt-9 flex flex-wrap items-center gap-6">
          <button onclick="openBookingModal('Discover & Book Suite')" class="thm-btn px-8 py-4 text-sm font-medium">
            Discover More
          </button>
          <div class="flex items-center gap-3">
            {stars}
            <span class="text-sm text-white/90 font-medium">{ctx['rating_str']}★ ({ctx['reviews_count']}+ Guest Reviews)</span>
          </div>
        </div>
      </div>

      <!-- Pulsing Ripple Play Trigger -->
      <div class="lg:col-span-4 flex lg:justify-center">
        <button onclick="openBookingModal('Private Suite Tour')" class="ripple-play w-20 h-20 rounded-full bg-white text-[#191628] hover:bg-[#b99c87] hover:text-white transition flex items-center justify-center shadow-2xl" aria-label="Tour">
          {ICONS["play"]}
        </button>
      </div>
    </div>
  </section>

  <!-- OVERLAPPING HORIZONTAL CHECK-AVAILABILITY BAR -->
  <section class="relative z-20 max-w-6xl mx-auto px-5 -mt-12">
    <form onsubmit="submitPreviewForm(event)" class="bg-white shadow-2xl border-t-4 border-[#b99c87] p-6 sm:p-8 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
      <div>
        <label class="block text-[11px] uppercase tracking-wider font-semibold text-[#585b6b] mb-1.5">Check In</label>
        <input type="date" required class="w-full px-3.5 py-3 text-sm bg-[#f7f7f7] border border-black/10" />
      </div>
      <div>
        <label class="block text-[11px] uppercase tracking-wider font-semibold text-[#585b6b] mb-1.5">Check Out</label>
        <input type="date" required class="w-full px-3.5 py-3 text-sm bg-[#f7f7f7] border border-black/10" />
      </div>
      <div>
        <label class="block text-[11px] uppercase tracking-wider font-semibold text-[#585b6b] mb-1.5">Suite Type</label>
        <select class="w-full px-3.5 py-3 text-sm bg-[#f7f7f7] border border-black/10">
          <option>Signature King Suite</option>
          <option>Executive Terrace Room</option>
          <option>Grand Heritage Suite</option>
        </select>
      </div>
      <div>
        <label class="block text-[11px] uppercase tracking-wider font-semibold text-[#585b6b] mb-1.5">Guests</label>
        <select class="w-full px-3.5 py-3 text-sm bg-[#f7f7f7] border border-black/10">
          <option>2 Adults</option>
          <option>1 Adult</option>
          <option>2 Adults, 1 Child</option>
        </select>
      </div>
      <button type="submit" class="thm-btn h-[46px] text-sm font-medium w-full">Check Availability</button>
    </form>
  </section>

  <!-- ROOMS & SUITES CAROUSEL GRID -->
  <section id="rooms" class="max-w-7xl mx-auto px-5 sm:px-10 py-24 reveal">
    <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-12">
      <div>
        <div class="text-xs uppercase tracking-[0.2em] text-[#b99c87] font-semibold mb-2">OUR FAVORITE ROOMS</div>
        <h2 class="font-playfair text-3xl sm:text-5xl font-semibold text-[#191628]">Curated Suites &amp; Stays</h2>
      </div>
      <button onclick="openBookingModal('Direct Best-Rate Stay')" class="thm-btn px-7 py-3.5 text-sm font-medium self-start">
        Book Best Direct Rate
      </button>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
      {room_cards}
    </div>
  </section>

  <!-- SCROLLING ROOM-TYPE MARQUEE STRIP -->
  <div id="amenities" class="bg-[#191628] text-white py-5 overflow-hidden border-y border-[#b99c87]/30">
    <div class="hotel-marquee font-playfair text-2xl sm:text-3xl tracking-wide text-white/90 gap-10">
      <span>King Suite</span><span class="text-[#b99c87]">✦</span>
      <span>Private Concierge</span><span class="text-[#b99c87]">✦</span>
      <span>Fine Dining &amp; Terrace</span><span class="text-[#b99c87]">✦</span>
      <span>Airport Transfers</span><span class="text-[#b99c87]">✦</span>
      <span>Wellness &amp; Spa</span><span class="text-[#b99c87]">✦</span>
      <span>King Suite</span><span class="text-[#b99c87]">✦</span>
      <span>Private Concierge</span><span class="text-[#b99c87]">✦</span>
      <span>Fine Dining &amp; Terrace</span><span class="text-[#b99c87]">✦</span>
      <span>Airport Transfers</span><span class="text-[#b99c87]">✦</span>
      <span>Wellness &amp; Spa</span><span class="text-[#b99c87]">✦</span>
    </div>
  </div>

  <!-- ABOUT & GUEST TESTIMONIAL -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-10 py-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center reveal">
    <div class="lg:col-span-6">
      <img src="{ap}/hotel_room.jpg" alt="Suite at {ctx['bname']}" class="w-full object-cover aspect-[4/3] shadow-xl" />
    </div>
    <div id="reviews" class="lg:col-span-6">
      <div class="text-xs uppercase tracking-[0.2em] text-[#b99c87] font-semibold mb-2">GUEST EXPERIENCES</div>
      <h2 class="font-playfair text-3xl sm:text-4xl font-semibold text-[#191628] mb-5">Thoughtful Details at Every Turn</h2>
      <div class="mb-4">{stars}</div>
      <blockquote class="font-playfair italic text-xl sm:text-2xl text-[#191628] leading-relaxed">
        “{ctx['review_quote']}”
      </blockquote>
      <div class="mt-6 text-xs uppercase tracking-widest text-[#585b6b]">
        Verified Guest · {ctx['bname']} ({ctx['city']})
      </div>
    </div>
  </section>

  <!-- DARK OBSIDIAN FOOTER -->
  <footer class="bg-[#191628] text-white/75 py-14">
    <div class="max-w-7xl mx-auto px-5 sm:px-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="text-lg mb-2">{logo_ftr}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs text-white/60">© 2026 {ctx['bname']}. Direct Booking Guarantee.</div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Direct Suite Reservation", f"Book directly with {ctx['bname_raw']} for best available rates.", "#b99c87", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 8. MEDICAL SPAS — Coral Blush (#efa697) + Porcelain Ivory (#fefdfc) + Lustria / Alex Brush
# Signature: High-Key Airy Sand Studio Hero (#e6e1dc), Oversized 96px Cursive Watermark (.tra-header),
#            2-Column Spa Menu Pricing, Scale(1.1) Image Cards, Crisp 2px Ghost-Invert Buttons
# =============================================================================
def render_medspa(ctx: Dict[str, Any]) -> str:
    ap = ctx["asset_prefix"]
    logo_hdr = render_brand_logo("medspa", ctx["bname_raw"], "#efa697", "#b7948e", "#465777")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#efa697]">{ICONS["star"] * 5}</span>'

    menu_left = [
        ("Signature Hydra-Glow Facial", "60 min · Deep cleansing, botanical infusion & LED renewal", "$145"),
        ("Clinical Skin Rejuvenation", "45 min · Tailored resurfacing for luminous, even tone", "$185"),
        ("Lymphatic Sculpting Therapy", "60 min · Restorative facial contour & tension release", "$130"),
    ]
    menu_right = [
        ("Aesthetic Consultation & Plan", "30 min · 1-on-1 clinical evaluation with our specialists", "Complimentary"),
        ("Botanical Barrier Ritual", "75 min · Deep cellular hydration & calming stone mask", "$165"),
        ("Executive De-Stress Package", "90 min · Full facial renewal + aromatherapy recovery", "$225"),
    ]

    def render_menu_col(items):
        return "".join(
            f"""
            <div class="py-5 border-b border-[#e6e1dc] flex items-start justify-between gap-4 group cursor-pointer" onclick="openBookingModal('{html_lib.escape(t)}')">
              <div>
                <h4 class="font-lustria text-lg text-[#465777] group-hover:text-[#efa697] transition-colors">{html_lib.escape(t)}</h4>
                <p class="text-xs text-[#727475] font-light mt-1">{html_lib.escape(d)}</p>
              </div>
              <span class="font-lustria text-lg text-[#efa697] shrink-0">{html_lib.escape(p)}</span>
            </div>
            """
            for t, d, p in items
        )

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Aesthetic &amp; Wellness Sanctuary in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Alex+Brush&family=Lustria&family=Roboto:wght@300;400;500&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Roboto', sans-serif; font-weight: 300; color: #283034; background: #fefdfc; }}
    .font-lustria {{ font-family: 'Lustria', serif; }}
    .tra-header {{
      font-family: 'Alex Brush', cursive; font-size: clamp(54px, 7vw, 96px);
      color: #b7948e; opacity: 0.17; line-height: 1; margin-bottom: -36px; pointer-events: none; user-select: none;
    }}
    .spa-btn {{
      background: #efa697; color: #ffffff; border: 1px solid #efa697; border-radius: 2px;
      padding: 13px 32px; font-size: 14px; font-weight: 500; letter-spacing: 0.5px;
      transition: all 400ms ease-in-out;
    }}
    .spa-btn:hover {{ background: transparent; color: #465777; border-color: #727475; }}
    .spa-img-card img {{ transition: transform 450ms ease; }}
    .spa-img-card:hover img {{ transform: scale(1.1); }}
    .reveal {{ opacity: 0; transform: translateY(24px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- MINIMAL STICKY WHITE SPA HEADER -->
  <header class="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-[#e6e1dc]/70 h-[72px]">
    <div class="max-w-7xl mx-auto px-5 sm:px-10 h-full flex items-center justify-between gap-4">
      <a href="#" class="text-base">{logo_hdr}</a>

      <nav class="hidden md:flex items-center gap-7 text-[13px] font-medium tracking-[0.06em] uppercase text-[#465777]">
        <a href="#" class="text-[#efa697]">Our Spa</a>
        <a href="#treatments" class="hover:text-[#efa697] transition-colors duration-300">Treatments</a>
        <a href="#menu" class="hover:text-[#efa697] transition-colors duration-300">Pricing Menu</a>
        <a href="#reviews" class="hover:text-[#efa697] transition-colors duration-300">Testimonials</a>
        <a href="#contact" class="hover:text-[#efa697] transition-colors duration-300">Contact</a>
      </nav>

      <a href="{ctx['phone_href']}" class="inline-flex items-center gap-2.5 text-[#465777] hover:text-[#efa697] transition">
        <span class="w-9 h-9 rounded-full bg-[#efa697] text-white flex items-center justify-center">{ICONS["phone"]}</span>
        <span class="hidden sm:inline text-sm font-medium">{ctx['phone']}</span>
      </a>
    </div>
  </header>

  <!-- HIGH-KEY AIRY CENTERED STUDIO HERO (#e6e1dc) -->
  <section class="relative bg-[#e6e1dc] overflow-hidden">
    <div class="max-w-4xl mx-auto px-5 pt-16 sm:pt-24 pb-8 text-center relative z-10">
      <h1 class="font-lustria text-4xl sm:text-6xl lg:text-[66px] text-[#727475] tracking-[1.5px] leading-[1.18]">
        Natural Radiance, Clinical Calm.
      </h1>
      <p class="mt-5 text-base text-[#5a6065] max-w-xl mx-auto leading-relaxed">
        Welcome to {ctx['bname']} in {ctx['city']} — bespoke aesthetic skincare, restorative facials, and modern wellness tailored exclusively to you.
      </p>
      <div class="mt-8 flex flex-wrap items-center justify-center gap-4">
        <button onclick="openBookingModal('Med-Spa Appointment')" class="spa-btn">Book an Appointment</button>
        <a href="#menu" class="text-xs font-medium uppercase tracking-[0.14em] text-[#465777] underline underline-offset-8 hover:text-[#efa697] transition">
          Explore Treatment Menu
        </a>
      </div>
    </div>
    <div class="max-w-6xl mx-auto px-5 pb-12">
      <div class="overflow-hidden rounded-t-[6px] shadow-lg aspect-[16/8.2]">
        <img src="{ap}/medspa_hero.jpg" alt="{ctx['bname']} Sanctuary" class="w-full h-full object-cover" />
      </div>
    </div>
  </section>

  <!-- WELCOME SECTION WITH ALEX BRUSH WATERMARK -->
  <section id="treatments" class="max-w-7xl mx-auto px-5 sm:px-10 py-24 reveal">
    <div class="text-center max-w-2xl mx-auto mb-16">
      <div class="tra-header">Welcome To</div>
      <h2 class="font-lustria text-3xl sm:text-4xl text-[#727475] tracking-[1px]">Aesthetic &amp; Wellness Care</h2>
      <p class="mt-3 text-sm text-[#727475]">Rated {ctx['rating_str']}★ across {ctx['reviews_count']}+ verified visits in {ctx['city']}.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
      <article class="spa-img-card bg-white border border-[#e6e1dc] rounded-[4px] overflow-hidden cursor-pointer" onclick="openBookingModal('Clinical Facials')">
        <div class="overflow-hidden aspect-[4/3]"><img src="{ap}/medspa_treatment.jpg" alt="Clinical Facials" class="w-full h-full object-cover" /></div>
        <div class="p-7 text-center">
          <h3 class="font-lustria text-xl text-[#465777]">Clinical Facials</h3>
          <p class="mt-2 text-sm text-[#727475] leading-relaxed">Targeted hydration, resurfacing, and medical-grade serums designed for luminous, calm skin.</p>
          <span class="inline-block mt-4 text-xs uppercase tracking-widest text-[#efa697] font-medium">Find Out More →</span>
        </div>
      </article>
      <article class="spa-img-card bg-white border border-[#e6e1dc] rounded-[4px] overflow-hidden cursor-pointer" onclick="openBookingModal('Aesthetic Rejuvenation')">
        <div class="overflow-hidden aspect-[4/3]"><img src="{ap}/medspa_hero.jpg" alt="Aesthetic Rejuvenation" class="w-full h-full object-cover" /></div>
        <div class="p-7 text-center">
          <h3 class="font-lustria text-xl text-[#465777]">Aesthetic Renewal</h3>
          <p class="mt-2 text-sm text-[#727475] leading-relaxed">Subtle, natural-looking treatments administered gently by experienced clinical specialists.</p>
          <span class="inline-block mt-4 text-xs uppercase tracking-widest text-[#efa697] font-medium">Find Out More →</span>
        </div>
      </article>
      <article class="spa-img-card bg-white border border-[#e6e1dc] rounded-[4px] overflow-hidden cursor-pointer" onclick="openBookingModal('Holistic Recovery')">
        <div class="overflow-hidden aspect-[4/3]"><img src="{ap}/medspa_treatment.jpg" alt="Holistic Recovery" class="w-full h-full object-cover" /></div>
        <div class="p-7 text-center">
          <h3 class="font-lustria text-xl text-[#465777]">Restorative Rituals</h3>
          <p class="mt-2 text-sm text-[#727475] leading-relaxed">Unhurried aromatherapy, basalt stone therapy, and lymphatic treatments to reset body and mind.</p>
          <span class="inline-block mt-4 text-xs uppercase tracking-widest text-[#efa697] font-medium">Find Out More →</span>
        </div>
      </article>
    </div>
  </section>

  <!-- 2-COLUMN EDITORIAL SPA MENU & PRICING -->
  <section id="menu" class="bg-white border-y border-[#e6e1dc] py-24 reveal">
    <div class="max-w-6xl mx-auto px-5 sm:px-10">
      <div class="text-center mb-14">
        <div class="tra-header">Treatment Menu</div>
        <h2 class="font-lustria text-3xl sm:text-4xl text-[#727475]">Curated Treatments &amp; Rates</h2>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-x-14 gap-y-2">
        <div>{render_menu_col(menu_left)}</div>
        <div>{render_menu_col(menu_right)}</div>
      </div>
      <div class="text-center mt-12">
        <button onclick="openBookingModal('First Visit 20% Offer')" class="spa-btn">Claim 20% Off Your First Visit</button>
      </div>
    </div>
  </section>

  <!-- TESTIMONIAL WITH WATERMARK -->
  <section id="reviews" class="max-w-4xl mx-auto px-5 py-24 text-center reveal">
    <div class="tra-header">Testimonials</div>
    <h2 class="font-lustria text-3xl text-[#727475] mb-6">What Our Guests Say</h2>
    <div class="mb-5">{stars}</div>
    <blockquote class="font-lustria text-2xl sm:text-3xl text-[#465777] leading-relaxed">“{ctx['review_quote']}”</blockquote>
    <div class="mt-5 text-xs uppercase tracking-[0.16em] text-[#b7948e] font-medium">
      Verified Client · {ctx['bname']} ({ctx['city']})
    </div>
  </section>

  <!-- WARM IVORY FOOTER -->
  <footer id="contact" class="bg-[#fefdfc] border-t border-[#e6e1dc] pt-16 pb-10">
    <div class="max-w-7xl mx-auto px-5 sm:px-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 text-sm text-[#727475]">
      <div>
        <div class="mb-2">{logo_hdr}</div>
        <p class="text-xs">{ctx['addr']} · {ctx['phone']}</p>
      </div>
      <div class="text-xs">© 2026 {ctx['bname']}. All Rights Reserved.</div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Reserve Your Treatment", f"Our {ctx['city_raw']} front desk will confirm your appointment shortly.", "#efa697", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 9. GYMS & FITNESS CENTERS — Crimson Red (#F41E1E) + Jet Charcoal (#1C1C1C/#0B0C10) + Kanit/Kumbh Sans
# Signature: Slanted Multi-Zone Header, Skewed Red Parallelogram Buttons, Hollow Stroke Hero Text,
#            Interactive Mission/Vision/Goal Tabs, 3-Tier Membership Plans
# =============================================================================
def render_gym(ctx: Dict[str, Any]) -> str:
    ap = ctx["asset_prefix"]
    logo_hdr = render_brand_logo("gym", ctx["bname_raw"], "#F41E1E", "#ffffff", "#1C1C1C")
    logo_ftr = render_brand_logo("gym", ctx["bname_raw"], "#F41E1E", "#ffffff", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#FFB539]">{ICONS["star"] * 5}</span>'

    plans = [
        ("Starter Pass", "$39", "Full Floor Access", ["Unlimited gym & cardio zone", "Locker room & recovery lounge", "1 free intro coaching session"]),
        ("Pro Performance", "$69", "Most Popular", ["All group HIIT & strength classes", "Bi-weekly body composition scan", "Unlimited guest weekend pass"]),
        ("Elite Coaching", "$129", "1-on-1 Results", ["Dedicated personal trainer sessions", "Custom nutrition & recovery roadmap", "24/7 priority studio access"]),
    ]
    plan_cards = ""
    for idx, (name, price, tag, perks) in enumerate(plans):
        featured = idx == 1
        card_cls = "bg-[#1C1C1C] text-white border-[#F41E1E] scale-[1.02]" if featured else "bg-[#F3F3F3] text-[#1C1C1C] border-[#E3E3E3]"
        perks_html = "".join(f'<li class="flex items-center gap-2.5 text-sm"><span class="text-[#F41E1E]">{ICONS["check"]}</span><span>{html_lib.escape(p)}</span></li>' for p in perks)
        plan_cards += f"""
        <div class="p-8 border-2 {card_cls} flex flex-col justify-between transition-all duration-300 hover:-translate-y-1.5 shadow-sm hover:shadow-xl">
          <div>
            <div class="text-xs font-kanit uppercase tracking-widest text-[#F41E1E] font-semibold mb-2">{html_lib.escape(tag)}</div>
            <h3 class="font-kanit text-2xl font-bold">{html_lib.escape(name)}</h3>
            <div class="mt-4 pb-6 border-b {'border-white/15' if featured else 'border-black/10'} flex items-baseline gap-1">
              <span class="font-kanit text-5xl font-extrabold">{price}</span>
              <span class="text-xs opacity-70">/ month</span>
            </div>
            <ul class="mt-6 space-y-3">{perks_html}</ul>
          </div>
          <button onclick="openBookingModal('{html_lib.escape(name)} Membership')" class="mt-8 skew-btn w-full py-3.5 text-sm font-kanit font-semibold uppercase tracking-wider">
            <span>Choose This Plan</span>
          </button>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Strength &amp; Conditioning in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Kanit:ital,wght@0,500;0,600;0,700;0,800;1,700&family=Kumbh+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Kumbh Sans', sans-serif; color: #7B7E86; background: #ffffff; }}
    .font-kanit {{ font-family: 'Kanit', sans-serif; }}
    .stroke-text {{ -webkit-text-stroke: 1.6px #ffffff; color: transparent; }}
    /* Skewed Red Parallelogram Button (.btn) */
    .skew-btn {{
      position: relative; display: inline-flex; align-items: center; justify-content: center;
      color: #ffffff; z-index: 1; transition: color 0.4s ease;
    }}
    .skew-btn::before {{
      content: ""; position: absolute; inset: 0; background: #F41E1E;
      transform: skewX(-14deg); border-radius: 4px; z-index: -1; transition: background 0.4s ease;
    }}
    .skew-btn:hover::before {{ background: #1C1C1C; }}
    .skew-btn-dark:hover::before {{ background: #ffffff; }}
    .skew-btn-dark:hover {{ color: #1C1C1C; }}
    .gym-tab.active {{ background: #F41E1E; color: #ffffff; }}
    .reveal {{ opacity: 0; transform: translateY(28px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- SLANTED MULTI-ZONE WHITE HEADER -->
  <header class="sticky top-0 z-40 bg-white shadow-sm">
    <div class="max-w-[1440px] mx-auto flex items-stretch justify-between">
      <a href="#" class="px-5 sm:px-8 py-4 flex items-center text-lg font-kanit border-r border-[#E3E3E3]">
        {logo_hdr}
      </a>

      <div class="hidden lg:flex flex-col flex-1">
        <div class="px-8 py-2 border-b border-[#E3E3E3] text-xs flex items-center justify-between text-[#7B7E86]">
          <span class="inline-flex items-center gap-4">
            <span class="inline-flex items-center gap-1.5">{ICONS["clock"]} Mon – Sat: 5:30 AM – 10:00 PM</span>
            <span class="inline-flex items-center gap-1.5">{ICONS["pin"]} {ctx['city']}</span>
          </span>
          <span class="font-semibold text-[#1C1C1C]">{ctx['rating_str']}★ ({ctx['reviews_count']}+ Members Rated)</span>
        </div>
        <div class="px-8 py-3.5 flex items-center justify-between">
          <nav class="flex items-center gap-7 font-kanit text-sm font-semibold uppercase tracking-wider text-[#1C1C1C]">
            <a href="#" class="text-[#F41E1E]">Home</a>
            <a href="#about" class="hover:text-[#F41E1E] transition">About</a>
            <a href="#programs" class="hover:text-[#F41E1E] transition">Programs</a>
            <a href="#pricing" class="hover:text-[#F41E1E] transition">Pricing</a>
            <a href="#reviews" class="hover:text-[#F41E1E] transition">Reviews</a>
          </nav>
          <a href="{ctx['phone_href']}" class="inline-flex items-center gap-2 text-sm font-kanit font-bold text-[#1C1C1C]">
            <span class="text-[#F41E1E]">{ICONS["phone"]}</span> {ctx['phone']}
          </a>
        </div>
      </div>

      <div class="px-5 sm:px-8 flex items-center border-l border-[#E3E3E3]">
        <button onclick="openBookingModal('Free 7-Day Trial Pass')" class="skew-btn px-6 py-3 text-xs sm:text-sm font-kanit font-semibold uppercase tracking-wider">
          <span>Free Trial</span>
        </button>
      </div>
    </div>
  </header>

  <!-- DARK ATHLETIC HERO WITH HOLLOW STROKE HEADLINE -->
  <section class="relative bg-[#0B0C10] text-white min-h-[620px] flex items-center overflow-hidden">
    <img src="{ap}/gym_hero.jpg" alt="{ctx['bname']}" class="absolute inset-0 w-full h-full object-cover opacity-80" />
    <div class="absolute inset-0 bg-gradient-to-r from-[#0B0C10] via-[#0B0C10]/70 to-transparent"></div>

    <div class="relative z-10 max-w-7xl mx-auto px-5 sm:px-10 py-24 w-full">
      <div class="max-w-2xl">
        <div class="inline-flex items-center gap-2.5 text-xs font-kanit uppercase tracking-[0.2em] font-semibold text-white mb-5">
          <span class="w-2.5 h-2.5 bg-[#F41E1E] inline-block"></span>
          <span>WELCOME TO {ctx['bname']} · {ctx['city']}</span>
        </div>

        <h1 class="font-kanit text-5xl sm:text-7xl lg:text-[80px] font-extrabold leading-[1.03] uppercase tracking-tight">
          Redefine Your <span class="stroke-text block">Strength</span> Every Day.
        </h1>

        <p class="mt-6 text-base text-[#b5b8c2] max-w-lg leading-relaxed">
          Elite strength racks, high-energy coaching, and a supportive {ctx['city']} training community built for real measurable progress.
        </p>

        <div class="mt-9 flex flex-wrap items-center gap-5">
          <button onclick="openBookingModal('Free Trial Session')" class="skew-btn skew-btn-dark px-9 py-4 font-kanit text-sm font-semibold uppercase tracking-wider">
            <span>Book Free Session</span>
          </button>
          <a href="#pricing" class="font-kanit text-sm uppercase tracking-widest text-white hover:text-[#F41E1E] underline underline-offset-8 transition">
            View Memberships
          </a>
        </div>
      </div>
    </div>
  </section>

  <!-- 3-COLUMN FEATURE CARDS -->
  <section id="programs" class="max-w-7xl mx-auto px-5 sm:px-10 py-20 reveal">
    <div class="grid grid-cols-1 md:grid-cols-3 gap-7">
      <div class="p-8 bg-[#F3F3F3] border-b-4 border-transparent hover:border-[#F41E1E] transition-all duration-300">
        <div class="w-12 h-12 bg-[#F41E1E] text-white flex items-center justify-center font-kanit font-bold text-lg mb-5" style="transform:skewX(-10deg);">01</div>
        <h3 class="font-kanit text-2xl font-bold text-[#1C1C1C]">Power &amp; Strength</h3>
        <p class="mt-2.5 text-sm leading-relaxed">Competition-grade squat racks, Olympic platforms, and progressive strength programming.</p>
      </div>
      <div class="p-8 bg-[#F3F3F3] border-b-4 border-transparent hover:border-[#F41E1E] transition-all duration-300">
        <div class="w-12 h-12 bg-[#F41E1E] text-white flex items-center justify-center font-kanit font-bold text-lg mb-5" style="transform:skewX(-10deg);">02</div>
        <h3 class="font-kanit text-2xl font-bold text-[#1C1C1C]">HIIT &amp; Conditioning</h3>
        <p class="mt-2.5 text-sm leading-relaxed">Coach-led metabolic sessions engineered to torch calories and build explosive stamina.</p>
      </div>
      <div class="p-8 bg-[#F3F3F3] border-b-4 border-transparent hover:border-[#F41E1E] transition-all duration-300">
        <div class="w-12 h-12 bg-[#F41E1E] text-white flex items-center justify-center font-kanit font-bold text-lg mb-5" style="transform:skewX(-10deg);">03</div>
        <h3 class="font-kanit text-2xl font-bold text-[#1C1C1C]">1-on-1 Personal Coaching</h3>
        <p class="mt-2.5 text-sm leading-relaxed">Certified trainers designing custom training and nutrition plans around your schedule.</p>
      </div>
    </div>
  </section>

  <!-- SPLIT ABOUT + INTERACTIVE MISSION / VISION / GOAL TABS -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-10 py-14 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center reveal">
    <div class="lg:col-span-6 relative">
      <img src="{ap}/gym_training.jpg" alt="Training at {ctx['bname']}" class="w-full aspect-[4/3] object-cover shadow-xl" />
      <div class="absolute bottom-5 left-5 bg-[#F41E1E] text-white px-5 py-3 font-kanit font-bold uppercase tracking-wider text-sm shadow-lg">
        {ctx['rating_str']}★ Rated · {ctx['reviews_count']}+ Reviews
      </div>
    </div>
    <div class="lg:col-span-6">
      <div class="text-xs font-kanit uppercase tracking-[0.2em] text-[#F41E1E] font-semibold mb-2">MORE ABOUT US</div>
      <h2 class="font-kanit text-3xl sm:text-5xl font-bold text-[#1C1C1C] uppercase leading-tight">Train Harder. Recover Smarter.</h2>
      <div class="mt-6 flex gap-2">
        <button onclick="switchGymTab(0, this)" class="gym-tab active px-5 py-2.5 text-xs font-kanit uppercase font-semibold bg-[#F3F3F3] text-[#1C1C1C] transition">Our Mission</button>
        <button onclick="switchGymTab(1, this)" class="gym-tab px-5 py-2.5 text-xs font-kanit uppercase font-semibold bg-[#F3F3F3] text-[#1C1C1C] transition">Our Coaching</button>
        <button onclick="switchGymTab(2, this)" class="gym-tab px-5 py-2.5 text-xs font-kanit uppercase font-semibold bg-[#F3F3F3] text-[#1C1C1C] transition">Our Community</button>
      </div>
      <p id="gym-tab-copy" class="mt-5 text-sm sm:text-base leading-relaxed text-[#7B7E86]">
        At {ctx['bname']}, our mission is to make elite coaching, clean modern equipment, and real accountability accessible to every member in {ctx['city']}.
      </p>
      <div class="mt-7">
        <button onclick="openBookingModal('Free Gym Tour')" class="skew-btn px-7 py-3.5 font-kanit text-sm uppercase font-semibold tracking-wider">
          <span>Book Your Tour</span>
        </button>
      </div>
    </div>
  </section>

  <!-- 3-TIER MEMBERSHIP PRICING -->
  <section id="pricing" class="max-w-7xl mx-auto px-5 sm:px-10 py-24 reveal">
    <div class="text-center max-w-xl mx-auto mb-14">
      <div class="text-xs font-kanit uppercase tracking-[0.2em] text-[#F41E1E] font-semibold mb-2">MEMBERSHIP PLANS</div>
      <h2 class="font-kanit text-3xl sm:text-5xl font-bold text-[#1C1C1C] uppercase">Flexible Monthly Plans</h2>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-8 items-stretch">
      {plan_cards}
    </div>
  </section>

  <!-- TESTIMONIAL -->
  <section id="reviews" class="bg-[#1C1C1C] text-white py-20 reveal">
    <div class="max-w-4xl mx-auto px-5 text-center">
      <div class="mb-4">{stars}</div>
      <blockquote class="font-kanit text-2xl sm:text-3xl font-medium leading-snug">“{ctx['review_quote']}”</blockquote>
      <div class="mt-5 text-xs uppercase tracking-widest text-[#9fa2ad]">Verified Member · {ctx['bname']}</div>
    </div>
  </section>

  <!-- DARK FOOTER -->
  <footer class="bg-[#202020] text-[#9fa2ad] py-12 border-t border-white/10">
    <div class="max-w-7xl mx-auto px-5 sm:px-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="text-lg font-kanit mb-2">{logo_ftr}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs">© 2026 {ctx['bname']}. All Rights Reserved.</div>
    </div>
  </footer>

  <script>
    const gymCopies = [
      "At {ctx['bname_js']}, our mission is to make elite coaching, clean modern equipment, and real accountability accessible to every member in {ctx['city']}.",
      "Every trainer on our floor is certified in strength, mobility, and injury-safe progression so you hit personal bests without burnout.",
      "No egos, no overcrowding — just a high-energy {ctx['city']} training floor where beginners and athletes push forward together."
    ];
    function switchGymTab(i, btn) {{
      document.querySelectorAll('.gym-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('gym-tab-copy').textContent = gymCopies[i];
    }}
  </script>
  {render_shared_tail(ctx, "Claim Your Free Trial Pass", f"Step onto the {ctx['bname_raw']} floor and experience a complimentary session.", "#F41E1E", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 10. AUTO REPAIR — Electric Cobalt Blue (#0046e2) + Motorsport Crimson (#ee0f39) + Ice Blue (#e8f3fe)
# Fonts: Rajdhani + Roboto
# Signature: Floating Rounded Cobalt Navbar -> Full-Width Sticky Snap, Cubic-Bezier 0.5s,
#            Crimson Button Flip with 2px Bottom Lip, Staggered Ice-Blue Cards with 4px Crimson Hover Border
# =============================================================================
def render_auto(ctx: Dict[str, Any]) -> str:
    ap = ctx["asset_prefix"]
    logo_nav = render_brand_logo("auto", ctx["bname_raw"], "#0046e2", "#ee0f39", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#ffba00]">{ICONS["star"] * 5}</span>'

    services = [
        ("Brake & Clutch Service", "OEM discs, pads, hydraulic fluid flush, and full safety calibration for confident stopping power."),
        ("Engine Diagnostics", "Dealer-grade OBD-II fault scanning, timing belts, cooling systems, and full engine repair."),
        ("Oil & Full Servicing", "Manufacturer-spec synthetic oil, filter replacements, and 40-point preventative servicing."),
        ("Tyres & Wheel Alignment", "Precision laser alignment, balancing, puncture repair, and major-brand tyre fitting."),
        ("Battery & Auto Electrical", "Alternator testing, starter motors, ECU diagnostics, and instant battery replacement."),
        ("MOT & Pre-Inspection", "Comprehensive roadworthiness checks, emissions testing, and same-day repair sign-off."),
    ]
    srv_cards = ""
    for idx, (t, d) in enumerate(services):
        offset = "md:translate-y-6" if idx % 3 == 1 else ""
        srv_cards += f"""
        <article onclick="openBookingModal('{html_lib.escape(t)}')" class="car-card {offset} cursor-pointer bg-[#e8f3fe] rounded-[10px] p-7 border-b-4 border-transparent relative overflow-hidden">
          <div class="w-10 h-1 bg-[#ee0f39] mb-4"></div>
          <h3 class="font-rajdhani text-2xl font-bold text-[#222222] mb-2.5">{html_lib.escape(t)}</h3>
          <p class="text-sm text-[#4a5568] leading-relaxed mb-5">{html_lib.escape(d)}</p>
          <span class="car-link inline-flex items-center gap-1.5 font-rajdhani font-bold text-base text-[#0046e2]">
            Book Service {ICONS["arrow_r"]}
          </span>
        </article>
        """

    steps = [
        ("01", "Book Appointment", "Pick a convenient slot online or call our workshop desk directly."),
        ("02", "Bring Your Vehicle", "Drop off your car for a transparent, upfront diagnostic inspection."),
        ("03", "Expert Repair", "Certified technicians complete repairs using OEM-grade parts."),
        ("04", "Ready to Drive", "Final road-safety check and spotless handover — back on the road."),
    ]
    steps_html = "".join(
        f"""
        <div class="p-6 rounded-[10px] bg-white border border-[#cde9ff] text-center hover:shadow-lg transition-all duration-500">
          <div class="font-rajdhani text-5xl font-bold text-[#0046e2]/20 leading-none mb-3">{n}</div>
          <h3 class="font-rajdhani text-xl font-bold text-[#222222] mb-1.5">{html_lib.escape(t)}</h3>
          <p class="text-xs sm:text-sm text-[#555555] leading-relaxed">{html_lib.escape(d)}</p>
        </div>
        """
        for n, t, d in steps
    )

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Automotive Servicing &amp; Diagnostics in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    * {{ transition-timing-function: cubic-bezier(0.645, 0.045, 0.355, 1); }}
    body {{ font-family: 'Roboto', sans-serif; color: #222222; background: #ffffff; }}
    .font-rajdhani {{ font-family: 'Rajdhani', sans-serif; }}
    /* Carserv Signature Button Flip with 2px Crimson Lip */
    .car-btn {{
      background: #ee0f39; color: #ffffff; border-radius: 8px; height: 50px; padding: 0 28px;
      font-family: 'Rajdhani', sans-serif; font-size: 18px; font-weight: 600;
      border: 1px solid #ee0f39; border-bottom: 2px solid #ee0f39;
      display: inline-flex; align-items: center; gap: 8px; transition: all 0.5s cubic-bezier(0.645, 0.045, 0.355, 1);
    }}
    .car-btn:hover {{ background: #0046e2; border-color: #0046e2; border-bottom: 2px solid #ee0f39; color: #ffffff; }}
    /* Service Card Hover: Floating Shadow + 4px Crimson Bottom Border + Link Shift */
    .car-card {{ transition: all 0.5s cubic-bezier(0.645, 0.045, 0.355, 1); }}
    .car-card:hover {{ background: #ffffff; border-bottom-color: #ee0f39; box-shadow: 0 18px 40px rgba(0,70,226,0.12); transform: translateY(-4px); }}
    .car-card:hover .car-link {{ color: #ee0f39; }}
    #car-nav-shell {{ transition: all 0.35s ease; }}
    #car-nav-shell.is-stuck {{ max-width: 100%; padding-left: 0; padding-right: 0; }}
    #car-nav-shell.is-stuck #car-nav-bar {{ border-radius: 0; }}
    .reveal {{ opacity: 0; transform: translateY(28px); transition: all 0.75s cubic-bezier(0.645, 0.045, 0.355, 1); }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- TOP INFO STRIP -->
  <div class="bg-[#e8f3fe] text-xs text-[#333333]">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 py-2.5 flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-3">
        <span>{ctx['addr']}</span>
        <span class="text-[#0046e2] font-bold">||</span>
        <span>Call us: <a href="{ctx['phone_href']}" class="font-bold text-[#ee0f39] hover:underline">{ctx['phone']}</a></span>
      </div>
      <div class="flex items-center gap-2 font-medium">
        {stars} <span>{ctx['rating_str']}★ ({ctx['reviews_count']}+ Verified Drivers)</span>
      </div>
    </div>
  </div>

  <!-- FLOATING ROUNDED COBALT NAVBAR -> FULL-WIDTH STICKY SNAP -->
  <div id="car-nav-shell" class="sticky top-0 z-40 max-w-7xl mx-auto px-4 sm:px-8 bg-transparent">
    <header id="car-nav-bar" class="bg-[#0046e2] text-white rounded-[10px] px-5 sm:px-8 h-[70px] flex items-center justify-between shadow-lg shadow-[#0046e2]/20 transition-all">
      <a href="#" class="font-rajdhani text-xl sm:text-2xl font-bold">{logo_nav}</a>

      <nav class="hidden lg:flex items-center gap-7 font-rajdhani text-[18px] font-semibold">
        <a href="#" class="border-b-2 border-white pb-0.5">Home</a>
        <a href="#about" class="hover:text-[#cde9ff] transition">About</a>
        <a href="#services" class="hover:text-[#cde9ff] transition">Services</a>
        <a href="#process" class="hover:text-[#cde9ff] transition">Process</a>
        <a href="#reviews" class="hover:text-[#cde9ff] transition">Reviews</a>
      </nav>

      <button onclick="openBookingModal('Car Service Appointment')" class="px-5 py-2.5 rounded-lg bg-[#ee0f39] hover:bg-white hover:text-[#0046e2] text-white font-rajdhani font-bold text-base transition">
        Book Now
      </button>
    </header>
  </div>

  <!-- AIRY SPLIT ICE-BLUE HERO -->
  <section class="bg-gradient-to-b from-[#d6e6f5] via-[#e8f3fe] to-white pt-10 pb-20 -mt-[35px]">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 pt-16 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-6">
        <div class="inline-flex items-center gap-2 text-xs font-rajdhani font-bold uppercase tracking-[0.2em] text-[#222222] mb-4">
          <span class="text-[#ee0f39] text-base font-extrabold">|</span>
          <span>A GARAGE FOR ALL MAKES &amp; MODELS</span>
        </div>

        <h1 class="font-rajdhani text-5xl sm:text-6xl lg:text-[74px] font-bold text-[#0046e2] leading-[1.02]">
          Need to Service or Repair Your Car?
        </h1>

        <p class="mt-5 text-base text-[#333333] leading-relaxed max-w-lg">
          {ctx['bname']} keeps {ctx['city']} drivers safely on the road with accurate diagnostics, upfront quotes, and certified mechanical care.
        </p>

        <div class="mt-8 flex flex-wrap items-center gap-4">
          <button onclick="openBookingModal('Diagnostic & Service')" class="car-btn">
            <span>Book Service</span> {ICONS["arrow_r"]}
          </button>
          <a href="{ctx['phone_href']}" class="inline-flex items-center gap-2 font-rajdhani font-bold text-lg text-[#0046e2] hover:text-[#ee0f39] px-4 py-2 transition">
            {ICONS["phone"]} {ctx['phone']}
          </a>
        </div>
      </div>

      <div class="lg:col-span-6">
        <img src="{ap}/auto_hero.jpg" alt="{ctx['bname']} Service Bay" class="w-full rounded-2xl shadow-xl border-4 border-white object-cover aspect-[16/10]" />
      </div>
    </div>
  </section>

  <!-- STAGGERED 3x2 ICE-BLUE SERVICES GRID -->
  <section id="services" class="max-w-7xl mx-auto px-5 sm:px-8 py-20 reveal">
    <div class="text-center max-w-2xl mx-auto mb-14">
      <div class="inline-flex items-center gap-2 text-xs font-rajdhani font-bold uppercase tracking-[0.2em] text-[#333333] mb-2">
        <span class="text-[#ee0f39] font-extrabold">|</span> WHAT WE DO
      </div>
      <h2 class="font-rajdhani text-4xl sm:text-5xl font-bold text-[#0046e2]">Our Services That We Provide</h2>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-7 pb-8">
      {srv_cards}
    </div>
  </section>

  <!-- ROUNDED 50/50 EMERGENCY 24/7 SPLIT BANNER -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-8 py-12 reveal">
    <div class="rounded-2xl overflow-hidden grid grid-cols-1 lg:grid-cols-2 shadow-xl">
      <div class="bg-[#0046e2] text-white p-9 sm:p-14 flex flex-col justify-center">
        <div class="inline-flex items-center gap-2 text-xs font-rajdhani font-bold uppercase tracking-[0.2em] text-[#cde9ff] mb-3">
          <span class="text-[#ee0f39] font-extrabold">|</span> FAST TURNAROUND &amp; SUPPORT
        </div>
        <h2 class="font-rajdhani text-3xl sm:text-4xl font-bold leading-tight">Urgent Breakdown or Warning Light?</h2>
        <a href="{ctx['phone_href']}" class="mt-4 font-rajdhani text-3xl sm:text-5xl font-bold text-white hover:text-[#ffba00] transition">
          {ctx['phone']}
        </a>
        <p class="mt-3 text-sm text-white/80 max-w-md">Same-day diagnostic bays open across {ctx['city']} with transparent pricing before we start.</p>
        <div class="mt-7">
          <button onclick="openBookingModal('Urgent Diagnostic Quote')" class="car-btn">Get A Free Quote</button>
        </div>
      </div>
      <div class="min-h-[300px]">
        <img src="{ap}/auto_bay.jpg" alt="Mechanic inspecting vehicle at {ctx['bname']}" class="w-full h-full object-cover" />
      </div>
    </div>
  </section>

  <!-- 4-STEP WORKING PROCESS -->
  <section id="process" class="max-w-7xl mx-auto px-5 sm:px-8 py-20 reveal">
    <div class="text-center max-w-xl mx-auto mb-12">
      <div class="inline-flex items-center gap-2 text-xs font-rajdhani font-bold uppercase tracking-[0.2em] text-[#333333] mb-2">
        <span class="text-[#ee0f39] font-extrabold">|</span> WORKING PROCESS
      </div>
      <h2 class="font-rajdhani text-4xl font-bold text-[#0046e2]">How We Work</h2>
    </div>
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      {steps_html}
    </div>
  </section>

  <!-- TESTIMONIAL -->
  <section id="reviews" class="bg-[#e8f3fe] py-20 reveal">
    <div class="max-w-4xl mx-auto px-5 text-center">
      <div class="mb-4">{stars}</div>
      <blockquote class="font-rajdhani text-2xl sm:text-3xl font-bold text-[#222222] leading-snug">“{ctx['review_quote']}”</blockquote>
      <div class="mt-4 text-xs uppercase tracking-widest text-[#0046e2] font-bold">
        Verified {ctx['city']} Driver · {ctx['rating_str']}★ ({ctx['reviews_count']}+ Reviews)
      </div>
    </div>
  </section>

  <!-- COBALT FOOTER + DEEP BLUE COPYRIGHT BAR -->
  <footer class="bg-[#0046e2] text-white">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 py-14 grid grid-cols-1 md:grid-cols-3 gap-8">
      <div>
        <div class="font-rajdhani text-2xl font-bold mb-3">{logo_nav}</div>
        <p class="text-sm text-white/80 leading-relaxed">Dependable diagnostics, servicing, and repairs for all makes &amp; models in {ctx['city']}.</p>
      </div>
      <div class="text-sm space-y-2 text-white/85">
        <div class="font-rajdhani text-lg font-bold text-white mb-2">Workshop Contact</div>
        <p>{ctx['addr']}</p>
        <p><a href="{ctx['phone_href']}" class="font-bold hover:text-[#ffba00]">{ctx['phone']}</a></p>
      </div>
      <div class="text-sm space-y-1.5 text-white/85">
        <div class="font-rajdhani text-lg font-bold text-white mb-2">Opening Hours</div>
        <p>Mon – Fri: 8:00 AM – 6:00 PM</p>
        <p>Saturday: 8:30 AM – 4:00 PM</p>
      </div>
    </div>
    <div class="bg-[#0039bd] py-4 text-center text-xs text-white/80">
      © 2026 {ctx['bname']}. All Rights Reserved.
    </div>
  </footer>

  <script>
    window.addEventListener('scroll', () => {{
      const s = document.getElementById('car-nav-shell');
      if (s) s.classList.toggle('is-stuck', window.scrollY > 45);
    }});
  </script>
  {render_shared_tail(ctx, "Book Your Service Bay", f"Share your vehicle model and preferred day — {ctx['bname_raw']} will confirm promptly.", "#ee0f39", "#ffffff")}
</body>
</html>"""
