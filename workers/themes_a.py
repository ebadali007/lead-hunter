import html as html_lib
from typing import Any, Dict

from workers.themes_common import ICONS, render_brand_logo, render_shared_tail


# =============================================================================
# 1. DENTISTS & DENTAL CLINICS — ClinicMaster
# Palette: #F9669D Rose Pink + #30266D Deep Royal Indigo + #F9E31A Highlight + #FFF1F6 Blush
# Font: Poppins | Signature: Floating #30266D Pill Nav, Blush Grid Hero + Doctor Radio Widget,
# Notched 4-Col Hover-Flip Service Cards, Interactive Before/After Whitening Slider
# =============================================================================
def render_dentist(ctx: Dict[str, Any]) -> str:
    logo_nav = render_brand_logo("dentist", ctx["bname_raw"], "#F9669D", "#F9E31A", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#FFC107]">{ICONS["star"] * 5}</span>'

    hero_img = "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1000&q=85"
    clinic_img = "https://images.unsplash.com/photo-1629909615184-74f495363b67?auto=format&fit=crop&w=1000&q=85"
    smile_after = "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1100&q=85"
    smile_before = "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?auto=format&fit=crop&w=1100&q=85"

    services = [
        ("Cosmetic Whitening", "In-office LED enamel brightening lifting years of stains safely in a single comfortable visit."),
        ("Clear Aligners", "Virtually invisible orthodontic trays mapped with 3D digital scans — zero metal brackets."),
        ("Dental Implants", "Biocompatible titanium restorations engineered to look, feel, and function like natural teeth."),
        ("Preventive Hygiene", "Gentle ultrasonic cleanings, digital low-radiation X-rays, and personalized gum wellness plans."),
    ]
    service_cards = ""
    for idx, (t, d) in enumerate(services):
        service_cards += f"""
        <article onclick="openBookingModal('{html_lib.escape(t)}')" class="dent-card group cursor-pointer relative bg-white rounded-[20px] p-7 border border-[#F9669D]/15 shadow-sm overflow-hidden">
          <div class="dent-notch absolute top-0 right-0 w-16 h-16 rounded-bl-[22px] bg-[#FFF1F6] flex items-center justify-center transition-all duration-500">
            <span class="dent-icon-box w-11 h-11 rounded-[12px] bg-white text-[#30266D] shadow-sm flex items-center justify-center font-bold text-sm transition-all duration-500">
              0{idx + 1}
            </span>
          </div>
          <div class="pr-14 pt-2">
            <h3 class="dent-title text-xl font-semibold text-[#30266D] mb-3 transition-colors duration-500">{html_lib.escape(t)}</h3>
            <p class="dent-desc text-sm text-[#4A4A68] leading-relaxed mb-6 transition-colors duration-500">{html_lib.escape(d)}</p>
            <span class="dent-link inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#F9669D] transition-colors duration-500">
              Book Consultation {ICONS["arrow_ne"]}
            </span>
          </div>
        </article>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Modern Dental Care in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Poppins:ital,wght@0,400;0,500;0,600;0,700;0,800;1,500&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Poppins', sans-serif; color: #4A4A68; background: #ffffff; }}
    .dent-hero-bg {{
      background: radial-gradient(circle at 20% 20%, #FFF4F8 0%, #FFE4EE 100%);
      background-image:
        linear-gradient(to right, rgba(48,38,109,0.04) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(48,38,109,0.04) 1px, transparent 1px),
        radial-gradient(circle at 20% 20%, #FFF4F8 0%, #FFE4EE 100%);
      background-size: 36px 36px, 36px 36px, 100% 100%;
    }}
    .dent-hex-bg {{
      background-color: #30266D;
      background-image: radial-gradient(rgba(249,102,157,0.16) 1px, transparent 1px);
      background-size: 22px 22px;
    }}
    /* ClinicMaster 500ms Notched Service Card Flip */
    .dent-card {{ transition: all 0.5s ease; }}
    .dent-card:hover {{ background: #30266D; transform: translateY(-6px); box-shadow: 0 22px 44px rgba(48,38,109,0.22); }}
    .dent-card:hover .dent-notch {{ background: rgba(255,255,255,0.08); }}
    .dent-card:hover .dent-icon-box {{ background: #F9669D; color: #ffffff; }}
    .dent-card:hover .dent-title {{ color: #ffffff; }}
    .dent-card:hover .dent-desc {{ color: rgba(255,255,255,0.8); }}
    .dent-card:hover .dent-link {{ color: #F9E31A; }}
    .dent-btn-pink {{
      background: #F9669D; color: #ffffff; border-radius: 15px; transition: all 0.5s ease;
    }}
    .dent-btn-pink:hover {{ background: #D84E82; transform: translateY(-2px); box-shadow: 0 12px 26px rgba(249,102,157,0.35); }}
    .dent-btn-indigo {{
      background: #30266D; color: #ffffff; border-radius: 15px; transition: all 0.5s ease;
    }}
    .dent-btn-indigo:hover {{ background: #101542; }}
    .reveal {{ opacity: 0; transform: translateY(26px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- CRISP WHITE UTILITY TOPBAR -->
  <div class="bg-white border-b border-[#FFF1F6] text-xs text-[#4A4A68]">
    <div class="max-w-7xl mx-auto px-5 py-2.5 flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-5">
        <a href="{ctx['phone_href']}" class="inline-flex items-center gap-1.5 font-medium hover:text-[#F9669D] transition">
          <span class="text-[#F9669D]">{ICONS["phone"]}</span> {ctx['phone']}
        </a>
        <span class="inline-flex items-center gap-1.5">
          <span class="text-[#F9669D]">{ICONS["pin"]}</span> {ctx['addr']}
        </span>
      </div>
      <div class="inline-flex items-center gap-2 font-medium text-[#30266D]">
        {stars} <span>({ctx['rating_str']}) {ctx['reviews_count']}+ Google Reviews</span>
      </div>
    </div>
  </div>

  <!-- STICKY FLOATING ROUNDED #30266D PILL NAV -->
  <div class="sticky top-2 z-40 max-w-7xl mx-auto px-4 sm:px-6 mt-2">
    <header class="bg-[#30266D] text-white rounded-[18px] px-5 sm:px-7 h-[74px] flex items-center justify-between shadow-xl shadow-[#30266D]/20">
      <a href="#" class="text-base sm:text-lg">{logo_nav}</a>

      <nav class="hidden lg:flex items-center gap-7 text-sm font-medium">
        <a href="#" class="text-[#F9669D]">Home</a>
        <a href="#about" class="hover:text-[#F9669D] transition-colors duration-300">About</a>
        <a href="#services" class="hover:text-[#F9669D] transition-colors duration-300">Services</a>
        <a href="#smile-compare" class="hover:text-[#F9669D] transition-colors duration-300">Results</a>
        <a href="#pricing" class="hover:text-[#F9669D] transition-colors duration-300">Plans</a>
      </nav>

      <button onclick="openBookingModal('Dental Appointment')" class="dent-btn-pink px-6 py-3 text-sm font-semibold">
        Appointment
      </button>
    </header>
  </div>

  <!-- BLUSH GRID ASYMMETRIC SPLIT HERO + FLOATING DOCTOR SELECTOR -->
  <section class="dent-hero-bg relative pt-10 pb-24 -mt-10 overflow-hidden">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 pt-16 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-6">
        <h1 class="text-4xl sm:text-6xl lg:text-[66px] font-bold text-[#30266D] leading-[1.12] tracking-tight">
          Get Beautiful Straight
          <span class="relative inline-block">
            Smile
            <svg class="absolute -bottom-2 left-0 w-full" height="12" viewBox="0 0 180 12" fill="none"><path d="M4 9C55 2 125 2 176 9" stroke="#F9669D" stroke-width="4" stroke-linecap="round"/></svg>
          </span>
          Quickly.
        </h1>

        <p class="mt-6 pl-4 border-l-4 border-[#30266D] text-base text-[#4A4A68] max-w-lg leading-relaxed">
          At {ctx['bname']} in {ctx['city']}, gentle digital dentistry meets calm, transparent care for the whole family.
        </p>

        <!-- White Pill Doctor Card + Detached Pink Arrow Button -->
        <div class="mt-7 flex flex-wrap items-center gap-3">
          <div class="bg-white rounded-full px-5 py-3 shadow-md border border-[#F9669D]/15 inline-flex items-center gap-3">
            <span class="w-9 h-9 rounded-full bg-[#FFF1F6] text-[#F9669D] font-bold text-xs flex items-center justify-center">MD</span>
            <div class="text-xs leading-tight">
              <div class="font-bold text-[#30266D]">New Patients Welcome</div>
              <div class="text-[#6C6B80]">Same-week checkups &amp; emergency slots</div>
            </div>
          </div>
          <button onclick="openBookingModal('New Patient Checkup')" class="w-12 h-12 rounded-full bg-[#F9669D] hover:bg-[#30266D] text-white flex items-center justify-center shadow-lg transition-all duration-500">
            {ICONS["arrow_ne"]}
          </button>
        </div>

        <div class="mt-6 flex items-center gap-3 text-sm font-medium text-[#30266D]">
          {stars}
          <span>({ctx['rating_str']}) <strong>{ctx['reviews_count']}+</strong> verified ratings on Google</span>
        </div>
      </div>

      <!-- Right Hero Visual + Floating White Available Care Selector Card -->
      <div class="lg:col-span-6 relative">
        <div class="relative rounded-[28px] overflow-hidden shadow-2xl border-4 border-white aspect-[4/3.6]">
          <img src="{hero_img}" alt="{ctx['bname']} Dental Care" class="w-full h-full object-cover" />
        </div>

        <!-- Floating Available Visit Selector Widget -->
        <div class="sm:absolute sm:-bottom-6 sm:-left-6 mt-5 sm:mt-0 bg-white rounded-[20px] p-5 shadow-2xl border border-[#F9669D]/15 max-w-xs w-full">
          <div class="text-xs font-bold uppercase tracking-wider text-[#F9669D] mb-3">Quick Booking · {ctx['city']}</div>
          <div class="space-y-2 text-xs font-medium text-[#30266D] mb-4">
            <label class="flex items-center justify-between p-2.5 rounded-xl bg-[#FFF1F6] cursor-pointer">
              <span class="inline-flex items-center gap-2"><input type="radio" name="dent_v" checked class="accent-[#F9669D]" /> New Patient Exam</span>
              <span class="text-[#F9669D] font-bold">Open</span>
            </label>
            <label class="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 cursor-pointer">
              <span class="inline-flex items-center gap-2"><input type="radio" name="dent_v" class="accent-[#F9669D]" /> Cosmetic Whitening</span>
              <span class="text-[#30266D] font-bold">Today</span>
            </label>
          </div>
          <button onclick="openBookingModal('Selected Dental Visit')" class="dent-btn-indigo w-full py-3 text-xs font-semibold">
            Book Appointment
          </button>
        </div>
      </div>
    </div>
    <!-- Signature Sweeping Pink Wave Divider -->
    <svg class="absolute bottom-0 left-0 w-full text-white" viewBox="0 0 1440 56" fill="none" preserveAspectRatio="none" style="height:46px;">
      <path d="M0,20 C420,64 1020,-12 1440,34 L1440,56 L0,56 Z" fill="currentColor"/>
      <path d="M0,20 C420,64 1020,-12 1440,34" stroke="#F9669D" stroke-width="3" fill="none"/>
    </svg>
  </section>

  <!-- ABOUT + 3 STAT COUNTERS -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-8 py-20 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center reveal">
    <div class="lg:col-span-5">
      <img src="{clinic_img}" alt="Modern suite at {ctx['bname']}" class="w-full rounded-[24px] shadow-xl aspect-[4/3.5] object-cover" />
    </div>
    <div class="lg:col-span-7">
      <div class="text-xs font-bold uppercase tracking-[0.18em] text-[#F9669D] mb-2">ABOUT {ctx['bname']}</div>
      <h2 class="text-3xl sm:text-5xl font-bold text-[#30266D] leading-tight">We Care About Your Dental Health</h2>
      <p class="mt-4 text-sm sm:text-base leading-relaxed">
        From routine cleanings to complete smile transformations, our team in {ctx['city']} combines painless modern equipment with clear, unhurried communication.
      </p>
      <div class="mt-7 grid grid-cols-3 gap-5 pt-6 border-t border-[#FFF1F6]">
        <div><div class="text-3xl sm:text-4xl font-bold text-[#30266D]">{ctx['reviews_count']}<span class="text-[#F9669D]">+</span></div><div class="text-xs text-[#6C6B80]">Happy Smiles</div></div>
        <div><div class="text-3xl sm:text-4xl font-bold text-[#30266D]">{ctx['rating_str']}<span class="text-[#F9669D]">★</span></div><div class="text-xs text-[#6C6B80]">Google Score</div></div>
        <div><div class="text-3xl sm:text-4xl font-bold text-[#30266D]">100<span class="text-[#F9669D]">%</span></div><div class="text-xs text-[#6C6B80]">Digital Scans</div></div>
      </div>
    </div>
  </section>

  <!-- 4 NOTCHED HOVER-FLIP SERVICE CARDS -->
  <section id="services" class="bg-[#FFF1F6] py-24 reveal">
    <div class="max-w-7xl mx-auto px-5 sm:px-8">
      <div class="text-center max-w-2xl mx-auto mb-14">
        <div class="text-xs font-bold uppercase tracking-[0.18em] text-[#F9669D] mb-2">OUR SERVICES</div>
        <h2 class="text-3xl sm:text-5xl font-bold text-[#30266D]">The Best Quality Service You Can Get</h2>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {service_cards}
      </div>
    </div>
  </section>

  <!-- INTERACTIVE BEFORE / AFTER SMILE DRAG SLIDER -->
  <section id="smile-compare" class="max-w-5xl mx-auto px-5 sm:px-8 py-24 reveal">
    <div class="text-center max-w-xl mx-auto mb-10">
      <div class="text-xs font-bold uppercase tracking-[0.18em] text-[#F9669D] mb-2">REAL TRANSFORMATIONS</div>
      <h2 class="text-3xl sm:text-4xl font-bold text-[#30266D]">Drag to Compare Care Results</h2>
    </div>
    <div class="relative rounded-[24px] overflow-hidden shadow-2xl border-4 border-[#FFF1F6] aspect-[16/9] select-none">
      <img src="{smile_after}" alt="After Treatment" class="absolute inset-0 w-full h-full object-cover" />
      <div id="ba-overlay" class="absolute inset-0 overflow-hidden" style="width:50%;">
        <img src="{smile_before}" alt="Before Treatment" class="w-full h-full object-cover max-w-none" style="width:100vw;max-width:960px;filter:sepia(0.18) brightness(0.95);" />
      </div>
      <span class="absolute top-4 left-4 px-3 py-1 rounded-full bg-[#30266D]/85 text-white text-xs font-semibold">Before</span>
      <span class="absolute top-4 right-4 px-3 py-1 rounded-full bg-[#F9669D] text-white text-xs font-semibold">After Care</span>
      <input type="range" min="10" max="90" value="50" aria-label="Before and after slider"
             oninput="document.getElementById('ba-overlay').style.width = this.value + '%'"
             class="absolute inset-0 w-full h-full opacity-0 cursor-ew-resize z-20" />
    </div>
  </section>

  <!-- DARK #30266D INLINE APPOINTMENT BANNER WITH #F9E31A HIGHLIGHT -->
  <section id="pricing" class="dent-hex-bg text-white py-20 reveal">
    <div class="max-w-6xl mx-auto px-5 sm:px-8 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-6">
        <div class="text-xs font-bold uppercase tracking-[0.2em] text-[#F9669D] mb-3">BOOK ONLINE 24/7</div>
        <h2 class="text-3xl sm:text-5xl font-bold leading-tight">
          Make An <span class="text-[#F9E31A]">Appointment</span> Today
        </h2>
        <p class="mt-4 text-sm text-white/75 leading-relaxed">
          “{ctx['review_quote']}” — Verified {ctx['city']} Patient ({ctx['rating_str']}★)
        </p>
      </div>
      <div class="lg:col-span-6 bg-white/10 backdrop-blur-md p-7 rounded-[20px] border border-white/15">
        <form onsubmit="submitPreviewForm(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <input type="text" required placeholder="Patient Name" class="px-4 py-3 rounded-[12px] bg-white text-[#30266D] text-sm" />
          <input type="tel" required placeholder="Phone Number" class="px-4 py-3 rounded-[12px] bg-white text-[#30266D] text-sm" />
          <select class="px-4 py-3 rounded-[12px] bg-white text-[#30266D] text-sm">
            <option>Routine Checkup &amp; Cleaning</option>
            <option>Teeth Whitening</option>
            <option>Clear Aligners / Orthodontics</option>
            <option>Urgent Dental Pain</option>
          </select>
          <input type="date" class="px-4 py-3 rounded-[12px] bg-white text-[#30266D] text-sm" />
          <button type="submit" class="dent-btn-pink sm:col-span-2 py-3.5 text-sm font-semibold">Confirm Appointment</button>
        </form>
      </div>
    </div>
  </section>

  <!-- DARK INDIGO FOOTER -->
  <footer class="bg-[#231B54] text-white/75 py-12">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="mb-2">{logo_nav}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs">© 2026 {ctx['bname']}. Gentle Modern Dentistry.</div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Book Your Dental Visit", f"Our {ctx['city_raw']} clinic coordinator will confirm your time shortly.", "#F9669D", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 2. PLUMBERS — PipePro (index2.php)
# Palette: #7144F2 Electric Violet + #D9FC50 Acid Lime + #46F8A3 Mint + #F7F5ED Cream + #18181B 1px Borders
# Font: Archivo | Signature: Contained 1px Bordered White Nav, Neo-Brutalist 4px Purple Shadow Buttons,
# Interactive Bordered Horizontal Service Strips with Photo Reveal
# =============================================================================
def render_plumber(ctx: Dict[str, Any]) -> str:
    logo_hdr = render_brand_logo("plumber", ctx["bname_raw"], "#7144F2", "#D9FC50", "#18181B")
    logo_ftr = render_brand_logo("plumber", ctx["bname_raw"], "#7144F2", "#46F8A3", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#7144F2]">{ICONS["star"] * 5}</span>'

    hero_img = "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1000&q=85"
    about_img = "https://images.unsplash.com/photo-1585704032915-c3400ca199e7?auto=format&fit=crop&w=1000&q=85"
    banner_img = "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?auto=format&fit=crop&w=1400&q=80"

    services = [
        ("Emergency Leak & Burst Pipe Repair", "Rapid 24/7 response locating hidden leaks, repairing copper/PEX lines, and stopping water damage fast."),
        ("Blocked Drains & Sewer Jetting", "High-pressure hydro-jet clearing and CCTV drain camera inspections across " + ctx["city_raw"] + "."),
        ("Hot Water Systems & Boilers", "Same-day tankless and cylinder hot water installations, thermostat repairs, and annual safety checks."),
    ]
    service_rows = ""
    for idx, (t, d) in enumerate(services):
        service_rows += f"""
        <div onclick="openBookingModal('{html_lib.escape(t)}')" class="pipe-row group cursor-pointer bg-white border border-[#18181B] rounded-[10px] p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 transition-all duration-300 hover:bg-[#F7F5ED]">
          <div class="flex items-start gap-5 max-w-2xl">
            <span class="pipe-circle w-14 h-14 rounded-full border border-[#18181B] text-[#7144F2] flex items-center justify-center font-bold text-lg shrink-0 transition-all duration-300">
              0{idx + 1}
            </span>
            <div>
              <h3 class="text-2xl font-semibold text-[#18181B]">{html_lib.escape(t)}</h3>
              <p class="mt-2 text-sm sm:text-base text-[#6E777D] font-light leading-relaxed">{html_lib.escape(d)}</p>
            </div>
          </div>
          <span class="inline-flex items-center gap-2 text-sm font-semibold text-[#18181B] group-hover:text-[#7144F2] shrink-0 transition">
            Book Plumber {ICONS["arrow_r"]}
          </span>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Licensed Plumbers in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Archivo', sans-serif; color: #18181B; background: #ffffff; }}
    .pipe-hero-bg {{
      background-color: #F7F5ED;
      background-image: repeating-linear-gradient(-45deg, transparent, transparent 28px, rgba(255,255,255,0.55) 28px, rgba(255,255,255,0.55) 36px);
    }}
    /* PipePro Neo-Brutalist Button System */
    .pipe-btn-lime {{
      background: #D9FC50; color: #18181B; border-radius: 10px;
      border: 1px solid #18181B; border-right: 4px solid #7144F2; border-bottom: 4px solid #7144F2;
      padding: 15px 34px; font-weight: 600; font-size: 15px; transition: all 0.4s ease;
      display: inline-flex; align-items: center; gap: 8px;
    }}
    .pipe-btn-lime:hover {{ background: #46F8A3; transform: translate(-2px, -2px); }}
    .pipe-btn-dark {{
      background: #18181B; color: #ffffff; border-radius: 10px;
      border: 1px solid #18181B; border-right: 4px solid #7144F2; border-bottom: 4px solid #7144F2;
      padding: 14px 30px; font-weight: 600; font-size: 15px; transition: all 0.4s ease;
    }}
    .pipe-btn-dark:hover {{ background: #FFED88; color: #18181B; }}
    .pipe-row:hover .pipe-circle {{ background: #7144F2; border-color: #7144F2; color: #ffffff; }}
    .reveal {{ opacity: 0; transform: translateY(26px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- CONTAINED BORDERED WHITE HEADER OVER CREAM HERO -->
  <div class="pipe-hero-bg pt-5 pb-20">
    <div class="max-w-7xl mx-auto px-4 sm:px-8">
      <header class="sticky top-4 z-40 bg-white border border-[#18181B] rounded-[8px] px-5 sm:px-7 h-[72px] flex items-center justify-between shadow-sm">
        <a href="#" class="text-lg">{logo_hdr}</a>

        <nav class="hidden md:flex items-center gap-8 text-sm font-medium text-[#18181B]">
          <a href="#" class="text-[#7144F2] font-semibold">Home</a>
          <a href="#why" class="hover:text-[#7144F2] transition">Why Us</a>
          <a href="#services" class="hover:text-[#7144F2] transition">Services</a>
          <a href="#reviews" class="hover:text-[#7144F2] transition">Reviews</a>
        </nav>

        <a href="{ctx['phone_href']}" class="px-4 py-2 rounded-[8px] bg-[#F7F5ED] border border-[#18181B] text-xs sm:text-sm font-semibold hover:bg-[#D9FC50] transition inline-flex items-center gap-2">
          <span class="text-[#7144F2]">{ICONS["phone"]}</span> {ctx['phone']}
        </a>
      </header>

      <!-- NEO-BRUTALIST SPLIT HERO -->
      <div class="pt-14 sm:pt-20 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
        <div class="lg:col-span-6">
          <div class="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#18181B] text-xs font-semibold mb-6">
            {stars} <span>{ctx['rating_str']}★ Rated · {ctx['reviews_count']}+ Local Jobs in {ctx['city']}</span>
          </div>

          <h1 class="text-4xl sm:text-6xl lg:text-[72px] font-semibold leading-[1.08] tracking-tight text-[#18181B]">
            Plumbing Pros Delivering Best Quality <span class="text-[#7144F2]">Work.</span>
          </h1>

          <p class="mt-5 text-base sm:text-lg text-[#6E777D] font-light leading-relaxed max-w-lg">
            Fast same-day dispatch, licensed technicians, and honest upfront quotes across {ctx['city']} — backed by {ctx['bname']}.
          </p>

          <div class="mt-9 flex flex-wrap items-center gap-5">
            <button onclick="openBookingModal('Fast Plumbing Dispatch')" class="pipe-btn-lime">
              <span>Request Plumber</span> {ICONS["arrow_r"]}
            </button>
            <a href="{ctx['phone_href']}" class="inline-flex items-center gap-3 font-semibold text-sm text-[#18181B] hover:text-[#7144F2] transition">
              <span class="w-12 h-12 rounded-full bg-[#7144F2] text-white flex items-center justify-center shadow-md">{ICONS["phone"]}</span>
              <span>24/7 Emergency Call</span>
            </a>
          </div>
        </div>

        <div class="lg:col-span-6">
          <div class="relative rounded-[14px] overflow-hidden border-2 border-[#18181B] shadow-[10px_10px_0px_#7144F2] aspect-[4/3.3] bg-white">
            <img src="{hero_img}" alt="{ctx['bname']} Plumbing Specialist" class="w-full h-full object-cover" />
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 1PX BORDERED 50/50 WHY CHOOSE US CARD -->
  <section id="why" class="max-w-7xl mx-auto px-4 sm:px-8 py-20 reveal">
    <div class="border border-[#18181B] rounded-[12px] overflow-hidden grid grid-cols-1 lg:grid-cols-2">
      <div class="min-h-[320px]">
        <img src="{about_img}" alt="Clean plumbing installation" class="w-full h-full object-cover" />
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 divide-y sm:divide-y-0 sm:divide-x divide-[#18181B] bg-white">
        <div class="p-8 border-b border-[#18181B]">
          <span class="inline-block px-2.5 py-1 rounded bg-[#D9FC50] text-xs font-bold mb-3">01 · FAST</span>
          <h3 class="text-xl font-semibold">Same-Day Arrival</h3>
          <p class="mt-2 text-sm text-[#6E777D] font-light">Stocked local vans across {ctx['city']} mean most leaks and clogs are fixed on the very first visit.</p>
        </div>
        <div class="p-8 border-b border-[#18181B]">
          <span class="inline-block px-2.5 py-1 rounded bg-[#46F8A3] text-xs font-bold mb-3">02 · HONEST</span>
          <h3 class="text-xl font-semibold">Upfront Flat Quotes</h3>
          <p class="mt-2 text-sm text-[#6E777D] font-light">Zero hidden hourly surprises — approve your exact written quote before we begin.</p>
        </div>
        <div class="p-8">
          <span class="inline-block px-2.5 py-1 rounded bg-[#FFED88] text-xs font-bold mb-3">03 · LICENSED</span>
          <h3 class="text-xl font-semibold">Certified Plumbers</h3>
          <p class="mt-2 text-sm text-[#6E777D] font-light">Fully insured master technicians protecting your home and leaving workspaces spotless.</p>
        </div>
        <div class="p-8">
          <span class="inline-block px-2.5 py-1 rounded bg-[#FEC0DE] text-xs font-bold mb-3">04 · WARRANTIED</span>
          <h3 class="text-xl font-semibold">Workmanship Guarantee</h3>
          <p class="mt-2 text-sm text-[#6E777D] font-light">Every valve, drain, and hot water install is backed by our ironclad local warranty.</p>
        </div>
      </div>
    </div>
  </section>

  <!-- STACKED BORDERED HORIZONTAL SERVICE STRIPS -->
  <section id="services" class="max-w-7xl mx-auto px-4 sm:px-8 pb-24 reveal">
    <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-10">
      <div>
        <div class="text-xs font-bold uppercase tracking-widest text-[#7144F2] mb-2">COMPREHENSIVE SERVICES</div>
        <h2 class="text-3xl sm:text-5xl font-semibold text-[#18181B]">Plumbing &amp; Drain Solutions</h2>
      </div>
      <button onclick="openBookingModal('Plumbing Quote')" class="pipe-btn-dark self-start">Get Fast Quote</button>
    </div>
    <div class="space-y-4">
      {service_rows}
    </div>
  </section>

  <!-- FULL-BLEED GRAYSCALE WORKSHOP CTA BANNER WITH #46F8A3 MINT BUTTON -->
  <section id="reviews" class="relative bg-[#18181B] text-white py-20 overflow-hidden reveal">
    <img src="{banner_img}" alt="Workshop" class="absolute inset-0 w-full h-full object-cover opacity-20 grayscale" />
    <div class="relative z-10 max-w-5xl mx-auto px-5 text-center">
      <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-white/10 text-[#46F8A3] text-xs font-semibold mb-5">
        Verified {ctx['city']} Review · {ctx['rating_str']}★ ({ctx['reviews_count']}+ Reviews)
      </div>
      <blockquote class="text-2xl sm:text-4xl font-medium leading-snug">“{ctx['review_quote']}”</blockquote>
      <div class="mt-9">
        <button onclick="openBookingModal('Schedule Plumber Now')" class="px-8 py-4 rounded-[10px] bg-[#46F8A3] hover:bg-[#D9FC50] text-[#18181B] font-bold text-sm border-r-4 border-b-4 border-[#7144F2] transition">
          Book Your Service Now →
        </button>
      </div>
    </div>
  </section>

  <!-- DEEP #18181B CHARCOAL FOOTER -->
  <footer class="bg-[#18181B] text-[#A3A3A3] border-t border-[#323437] py-12">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="text-lg mb-2">{logo_ftr}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs">© 2026 {ctx['bname']}. Licensed &amp; Insured Plumbing.</div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Dispatch a Licensed Plumber", f"Need help in {ctx['city_raw']}? Share your issue and we'll call back fast.", "#7144F2", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 3. RESTAURANTS, CAFES, COFFEE SHOPS & BAKERIES — TasteBud
# Palette: #BF9457 Artisanal Gold + #000000 Pitch Black + #F4F1EA Warm Linen Cream
# Fonts: Chakra Petch + Bricolage Grotesque | Signature: Gold Topbar, Diagonal Black/White Nav,
# Split-Pill Sweeping CTA, Dark Culinary Hero + Overlapping Value Strip, 2-Col Gold-Divided Menu
# =============================================================================
def render_restaurant(ctx: Dict[str, Any]) -> str:
    logo_hdr = render_brand_logo("restaurant", ctx["bname_raw"], "#000000", "#BF9457", "#ffffff")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#BF9457]">{ICONS["star"] * 5}</span>'

    is_cafe = any(k in f"{ctx['cat_raw']} {ctx['bname_raw']}".lower() for k in ("cafe", "café", "coffee", "bakery", "roaster", "pastry", "tea"))
    hero_img = (
        "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=1400&q=85"
        if is_cafe
        else "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1400&q=85"
    )
    chef_img = (
        "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=1000&q=85"
        if is_cafe
        else "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=85"
    )

    if is_cafe:
        menu_items = [
            ("Single-Origin Velvet Flat White", "Small-batch seasonal roast poured over silky microfoam.", "$5.25"),
            ("Warm Butter Croissant & Jam", "Hand-laminated flaky pastry baked fresh before sunrise.", "$6.50"),
            ("Artisan Sourdough Tartine", "Heirloom tomato, whipped ricotta, basil oil & flaky sea salt.", "$14.50"),
            ("Cold Brew Tonic & Citrus", "18-hour slow-steeped house blend served crisp over ice.", "$5.75"),
            ("House Cardamom Morning Bun", "Spiced brown-sugar brioche dusted with citrus zest.", "$6.00"),
            ("All-Day Harvest Bowl", "Warm grains, roasted squash, greens & tahini dressing.", "$16.50"),
        ]
    else:
        menu_items = [
            ("Char-Grilled Signature Ribeye", "Prime dry-aged cut seared with rosemary butter & blistered shallots.", "$36"),
            ("Truffle Wild Mushroom Flatbread", "Wood-fired crust topped with thyme, aged parmesan & garlic oil.", "$19"),
            ("Pan-Seared Herb Sea Bass", "Crisp skin fillet served over saffron puree & charred greens.", "$32"),
            ("Slow-Braised House Short Rib", "12-hour red reduction glaze with creamy whipped potatoes.", "$34"),
            ("Artisan Burrata & Heirloom Salad", "Creamy burrata, balsamic pearls, toasted pine nuts & sourdough.", "$17"),
            ("Warm Dark Chocolate Fondant", "Molten center cake paired with vanilla bean gelato.", "$12"),
        ]

    menu_html = ""
    for title, desc, price in menu_items:
        menu_html += f"""
        <div onclick="openBookingModal('Order / Reserve: {html_lib.escape(title)}')" class="group cursor-pointer bg-white rounded-[10px] p-6 border border-black/5 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-500 flex items-center justify-between gap-4">
          <div>
            <div class="mb-1.5">{stars}</div>
            <h3 class="font-chakra text-xl font-bold text-[#BF9457] group-hover:text-black transition-colors">{html_lib.escape(title)}</h3>
            <p class="mt-1 text-sm text-[#666666] leading-relaxed">{html_lib.escape(desc)}</p>
          </div>
          <div class="text-right shrink-0">
            <div class="font-chakra text-2xl font-bold text-black">{price}</div>
            <span class="text-[11px] uppercase tracking-wider text-[#BF9457] font-semibold">Order →</span>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Craft Dining &amp; Kitchen in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600;700&family=Chakra+Petch:wght@500;600;700&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Bricolage Grotesque', sans-serif; color: #333333; background: #F4F1EA; }}
    .font-chakra {{ font-family: 'Chakra Petch', sans-serif; letter-spacing: -0.01em; }}
    /* TasteBud Signature Split-Pill CTA (.thm-btn) */
    .tb-split-btn {{ display: inline-flex; align-items: center; gap: 6px; }}
    .tb-pill {{
      background: #BF9457; color: #ffffff; border-radius: 9999px; padding: 13px 26px;
      font-family: 'Chakra Petch', sans-serif; font-weight: 700; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase;
      transition: all 500ms ease;
    }}
    .tb-orb {{
      width: 46px; height: 46px; border-radius: 9999px; background: #BF9457; color: #ffffff;
      display: inline-flex; align-items: center; justify-content: center; transition: all 500ms ease;
    }}
    .tb-split-btn:hover .tb-pill, .tb-split-btn:hover .tb-orb {{ background: #000000; color: #ffffff; }}
    .tb-split-btn-dark:hover .tb-pill, .tb-split-btn-dark:hover .tb-orb {{ background: #ffffff; color: #000000; }}
    .tb-split-btn:hover .tb-orb {{ transform: rotate(45deg); }}
    .reveal {{ opacity: 0; transform: translateY(26px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- GOLD UTILITY TOPBAR -->
  <div class="bg-[#BF9457] text-white text-xs">
    <div class="max-w-7xl mx-auto px-5 py-2 flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-5">
        <span class="inline-flex items-center gap-1.5">{ICONS["pin"]} {ctx['addr']}</span>
        <span class="inline-flex items-center gap-1.5">{ICONS["phone"]} {ctx['phone']}</span>
      </div>
      <span class="font-medium">Freshly Crafted Every Day in {ctx['city']}</span>
    </div>
  </div>

  <!-- STICKY DIAGONAL BLACK / WHITE SPLIT HEADER -->
  <header class="sticky top-0 z-40 bg-white shadow-sm">
    <div class="flex items-center justify-between pr-4 sm:pr-10 h-20">
      <a href="#" class="bg-black h-full pl-5 sm:pl-10 pr-10 sm:pr-14 flex items-center text-base sm:text-lg font-chakra" style="clip-path: polygon(0 0, 100% 0, calc(100% - 26px) 100%, 0 100%);">
        {logo_hdr}
      </a>

      <nav class="hidden lg:flex items-center gap-8 font-chakra text-sm font-bold uppercase tracking-wider text-black">
        <a href="#" class="text-[#BF9457] border-b-2 border-[#BF9457] pb-0.5">Home</a>
        <a href="#about" class="hover:text-[#BF9457] transition">Story</a>
        <a href="#menu" class="hover:text-[#BF9457] transition">Menu</a>
        <a href="#reviews" class="hover:text-[#BF9457] transition">Reviews</a>
      </nav>

      <button onclick="openBookingModal('Table Reservation')" class="tb-split-btn">
        <span class="tb-pill">Reserve Table</span>
        <span class="tb-orb hidden sm:inline-flex">{ICONS["arrow_ne"]}</span>
      </button>
    </div>
  </header>

  <!-- DARK CULINARY HERO -->
  <section class="relative bg-black text-white min-h-[620px] flex items-center overflow-hidden">
    <img src="{hero_img}" alt="{ctx['bname']} Signature Plate" class="absolute inset-0 w-full h-full object-cover opacity-50" />
    <div class="absolute inset-0 bg-gradient-to-r from-black via-black/75 to-black/25"></div>

    <div class="relative z-10 max-w-7xl mx-auto px-5 sm:px-10 py-24 w-full grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
      <div class="lg:col-span-7">
        <span class="inline-block px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-[#BF9457]/40 font-chakra text-xs font-bold uppercase tracking-[0.2em] text-[#BF9457] mb-5">
          {ctx['city']} CULINARY FAVORITE
        </span>

        <h1 class="font-chakra text-4xl sm:text-6xl lg:text-[66px] font-bold leading-[1.08] uppercase">
          Fresh Ingredients <span class="text-[#BF9457]">Perfectly Crafted</span> For You.
        </h1>

        <p class="mt-5 text-base text-[#cfcbc4] max-w-lg leading-relaxed">
          Experience bold flavours, scratch-made plates, and effortless direct ordering &amp; table reservations at {ctx['bname']}.
        </p>

        <div class="mt-9 flex flex-wrap items-center gap-6">
          <button onclick="openBookingModal('Direct Order / Reservation')" class="tb-split-btn tb-split-btn-dark">
            <span class="tb-pill">Order Direct</span>
            <span class="tb-orb">{ICONS["arrow_ne"]}</span>
          </button>
          <div class="pl-6 border-l border-white/20">
            <div class="font-chakra text-2xl font-bold text-[#BF9457]">{ctx['rating_str']}★</div>
            <div class="text-xs text-white/75">{ctx['reviews_count']}+ Positive Reviews</div>
          </div>
        </div>
      </div>

      <div class="lg:col-span-5 hidden lg:flex justify-end">
        <div class="relative w-[360px] h-[360px] rounded-full overflow-hidden border-4 border-[#BF9457]/60 shadow-2xl">
          <img src="{hero_img}" alt="Chef Special" class="w-full h-full object-cover" />
        </div>
      </div>
    </div>
  </section>

  <!-- OVERLAPPING 3-COLUMN WHITE VALUE STRIP -->
  <section class="relative z-20 max-w-6xl mx-auto px-5 -mt-12">
    <div class="bg-white rounded-[12px] shadow-xl grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-[#F4F1EA]">
      <div class="p-7 flex items-start gap-4">
        <span class="w-12 h-12 rounded-full bg-[#F4F1EA] text-[#BF9457] flex items-center justify-center shrink-0">{ICONS["clock"]}</span>
        <div><h3 class="font-chakra text-lg font-bold text-black">Instant Direct Service</h3><p class="text-xs text-[#666] mt-1">Order pickup or book tables directly with zero delivery app markups.</p></div>
      </div>
      <div class="p-7 flex items-start gap-4">
        <span class="w-12 h-12 rounded-full bg-[#F4F1EA] text-[#BF9457] flex items-center justify-center shrink-0">{ICONS["star"]}</span>
        <div><h3 class="font-chakra text-lg font-bold text-black">Locally Sourced Quality</h3><p class="text-xs text-[#666] mt-1">Seasonal produce and fresh scratch recipes prepared daily in our kitchen.</p></div>
      </div>
      <div class="p-7 flex items-start gap-4">
        <span class="w-12 h-12 rounded-full bg-[#F4F1EA] text-[#BF9457] flex items-center justify-center shrink-0">{ICONS["shield"]}</span>
        <div><h3 class="font-chakra text-lg font-bold text-black">Warm Hospitality</h3><p class="text-xs text-[#666] mt-1">Loved by {ctx['reviews_count']}+ guests across {ctx['city']} for memorable visits.</p></div>
      </div>
    </div>
  </section>

  <!-- ABOUT OUR COOKING -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-10 py-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center reveal">
    <div class="lg:col-span-5 relative">
      <div class="border-l-4 border-[#BF9457] pl-4">
        <img src="{chef_img}" alt="Kitchen at {ctx['bname']}" class="w-full rounded-[10px] shadow-xl aspect-[4/3.6] object-cover" />
      </div>
      <div class="absolute -bottom-5 right-5 bg-black text-white px-5 py-4 rounded-[10px] border-2 border-[#BF9457] shadow-xl text-center">
        <div class="font-chakra text-2xl font-bold text-[#BF9457]">{ctx['rating_str']}★</div>
        <div class="text-[11px] uppercase tracking-wider">Top Rated</div>
      </div>
    </div>
    <div class="lg:col-span-7">
      <div class="font-chakra text-xs font-bold uppercase tracking-[0.2em] text-[#BF9457] mb-2">ABOUT OUR KITCHEN</div>
      <h2 class="font-chakra text-3xl sm:text-5xl font-bold text-black uppercase leading-tight">
        Flavor &amp; Service in <span class="text-[#BF9457]">Perfect Harmony</span>
      </h2>
      <p class="mt-5 text-base text-[#555555] leading-relaxed">
        Every plate leaving {ctx['bname']} reflects honest ingredients, vibrant flavours, and genuine pride in welcoming {ctx['city']} neighbours and visitors alike.
      </p>
      <div class="mt-8">
        <button onclick="openBookingModal('Table Reservation')" class="tb-split-btn">
          <span class="tb-pill">Book Your Table</span>
          <span class="tb-orb">{ICONS["arrow_ne"]}</span>
        </button>
      </div>
    </div>
  </section>

  <!-- 2-COLUMN SIGNATURE MENU DIVIDED BY VERTICAL GOLD HAIRLINE -->
  <section id="menu" class="max-w-7xl mx-auto px-5 sm:px-10 pb-24 reveal">
    <div class="text-center max-w-2xl mx-auto mb-14">
      <div class="font-chakra text-xs font-bold uppercase tracking-[0.2em] text-[#BF9457] mb-2">OUR MENU</div>
      <h2 class="font-chakra text-3xl sm:text-5xl font-bold text-black uppercase">Select Your Favorite Flavor</h2>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 relative">
      {menu_html}
    </div>
  </section>

  <!-- GUEST REVIEW & DARK FOOTER -->
  <section id="reviews" class="bg-black text-white py-20 reveal">
    <div class="max-w-4xl mx-auto px-5 text-center">
      <div class="mb-4">{stars}</div>
      <blockquote class="font-chakra text-2xl sm:text-3xl font-semibold leading-snug">“{ctx['review_quote']}”</blockquote>
      <div class="mt-5 text-xs uppercase tracking-[0.2em] text-[#BF9457]">Verified Diner · {ctx['bname']} ({ctx['city']})</div>
    </div>
  </section>

  <footer class="bg-[#0B0B0B] text-white/70 py-10 border-t border-white/10">
    <div class="max-w-7xl mx-auto px-5 sm:px-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
      <div class="text-base font-chakra">{logo_hdr}</div>
      <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      <div class="text-xs">© 2026 {ctx['bname']}. All Rights Reserved.</div>
    </div>
  </footer>
  {render_shared_tail(ctx, "Reserve a Table or Order Direct", f"Direct reservations & pickup orders go straight to {ctx['bname_raw']}.", "#BF9457", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 4. HAIR SALONS & HAIRDRESSERS — HairCare
# Palette: #ABC502 Botanical Olive-Lime + #B3FF66 Mint-Lime + #2D3630 Forest Slate + #111111 Charcoal
# Font: Open Sans | Signature: Transparent-to-Sticky White Nav w/ Lime Pill, Watermark Hero,
# Sharp 0px Rectangular Buttons (#ABC502 -> #2D3630), Circular Concentric Ring Hover Services
# =============================================================================
def render_salon(ctx: Dict[str, Any]) -> str:
    logo_dark = render_brand_logo("salon", ctx["bname_raw"], "#ABC502", "#B3FF66", "#ffffff")
    logo_light = render_brand_logo("salon", ctx["bname_raw"], "#2D3630", "#ABC502", "#222222")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#ABC502]">{ICONS["star"] * 5}</span>'

    hero_img = "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1400&q=85"
    g1 = "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=700&q=80"
    g2 = "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=700&q=80"
    g3 = "https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=700&q=80"
    g4 = "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=700&q=80"

    packages = [
        ("Signature Cut & Style", "$75", "Consultation, relaxing wash, precision cut & blowout.", g1),
        ("Balayage & Gloss", "$165", "Dimensional hand-painted colour with bond-protecting gloss.", g2),
        ("Keratin & Smooth Ritual", "$120", "Frizz-free shine restoration & deep botanical hydration.", g3),
        ("Event & Bridal Styling", "$95", "Editorial waves, sleek updos & camera-ready finish.", g4),
    ]
    pkg_cards = ""
    for title, price, desc, img in packages:
        pkg_cards += f"""
        <article class="bg-white border border-black/10 p-6 text-center flex flex-col justify-between hover:shadow-xl transition-all duration-300">
          <div>
            <div class="w-24 h-24 mx-auto rounded-full overflow-hidden border-4 border-[#ABC502]/30 mb-4">
              <img src="{img}" alt="{html_lib.escape(title)}" class="w-full h-full object-cover" />
            </div>
            <h3 class="text-lg font-bold text-[#222222] uppercase">{html_lib.escape(title)}</h3>
            <div class="text-3xl font-extrabold text-[#ABC502] my-2">{price}</div>
            <p class="text-xs text-[#666666] leading-relaxed mb-6">{html_lib.escape(desc)}</p>
          </div>
          <button onclick="openBookingModal('{html_lib.escape(title)}')" class="hc-btn-lime w-full py-3 text-xs font-bold uppercase tracking-widest">
            Book This Package
          </button>
        </article>
        """

    salon_services = [
        ("Precision Cutting", "Tailored shapes built around your natural texture."),
        ("Dimensional Colour", "Ammonia-free glosses, highlights & lived-in blondes."),
        ("Scalp & Spa Care", "Botanical masks & restorative bond therapy."),
        ("Blow-Dry Lounge", "Bouncy volume & sleek finishes for any occasion."),
    ]
    svc_icons = "".join(
        f"""
        <div onclick="openBookingModal('{html_lib.escape(t)}')" class="hc-svc group cursor-pointer text-center p-5">
          <div class="hc-ring relative w-20 h-20 mx-auto rounded-full bg-[#ABC502] text-white flex items-center justify-center font-bold text-xl mb-5 transition-all duration-300">
            0{i + 1}
          </div>
          <h3 class="text-base font-bold uppercase text-[#222222] group-hover:text-[#ABC502] transition">{html_lib.escape(t)}</h3>
          <p class="mt-2 text-xs text-[#666666] leading-relaxed">{html_lib.escape(d)}</p>
        </div>
        """
        for i, (t, d) in enumerate(salon_services)
    )

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Hair &amp; Styling Salon in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@300;400;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Open Sans', sans-serif; color: #555555; background: #ffffff; }}
    .hc-btn-lime {{ background: #ABC502; color: #ffffff; border-radius: 0; transition: all 0.3s ease; }}
    .hc-btn-lime:hover {{ background: #2D3630; color: #ffffff; }}
    .hc-btn-mint {{ background: #B3FF66; color: #111111; border-radius: 0; transition: all 0.3s ease; }}
    .hc-btn-mint:hover {{ background: #ffffff; color: #111111; }}
    /* Concentric Ring Hover Halo on Circular #ABC502 Service Icons */
    .hc-ring::after {{
      content: ""; position: absolute; inset: -7px; border-radius: 9999px;
      border: 2px solid #ABC502; opacity: 0; transform: scale(0.85); transition: all 0.35s ease;
    }}
    .hc-svc:hover .hc-ring {{ background: #2D3630; }}
    .hc-svc:hover .hc-ring::after {{ opacity: 1; transform: scale(1); }}
    #hc-header {{ transition: all 0.35s ease; }}
    #hc-header.scrolled {{ background: #ffffff; color: #222222; box-shadow: 0 8px 24px rgba(0,0,0,0.08); }}
    #hc-header.scrolled .hc-logo-w {{ display: none; }}
    #hc-header.scrolled .hc-logo-d {{ display: inline-flex; }}
    #hc-header:not(.scrolled) .hc-logo-d {{ display: none; }}
    .reveal {{ opacity: 0; transform: translateY(24px); transition: all 0.7s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- TRANSPARENT-TO-STICKY WHITE HEADER -->
  <header id="hc-header" class="fixed top-0 inset-x-0 z-40 text-white bg-black/25 backdrop-blur-sm">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 h-20 flex items-center justify-between gap-4">
      <a href="#" class="text-base sm:text-lg">
        <span class="hc-logo-w inline-flex">{logo_dark}</span>
        <span class="hc-logo-d">{logo_light}</span>
      </a>

      <nav class="hidden md:flex items-center gap-6 text-xs font-bold uppercase tracking-wider">
        <a href="#" class="px-4 py-1.5 rounded-full bg-[#ABC502] text-white">Home</a>
        <a href="#pricing" class="hover:text-[#ABC502] transition">Pricing</a>
        <a href="#services" class="hover:text-[#ABC502] transition">Services</a>
        <a href="#gallery" class="hover:text-[#ABC502] transition">Gallery</a>
        <a href="#reserve" class="hover:text-[#ABC502] transition">Book</a>
      </nav>

      <button onclick="openBookingModal('Salon Chair Booking')" class="hc-btn-lime px-5 py-2.5 text-xs font-bold uppercase tracking-wider">
        Reserve Now
      </button>
    </div>
  </header>

  <!-- FULL-BLEED EDITORIAL CHARCOAL HERO WITH WATERMARK -->
  <section class="relative bg-[#111111] text-white min-h-[650px] flex items-center overflow-hidden">
    <img src="{hero_img}" alt="{ctx['bname']} Salon" class="absolute inset-0 w-full h-full object-cover opacity-55" />
    <div class="absolute inset-0 bg-gradient-to-r from-[#111111]/90 via-[#111111]/60 to-transparent"></div>
    <div class="hidden lg:block absolute left-8 top-28 text-[140px] font-extrabold uppercase tracking-widest text-white/[0.07] select-none pointer-events-none">SALON</div>

    <div class="relative z-10 max-w-7xl mx-auto px-5 sm:px-8 pt-24 pb-16 w-full">
      <div class="max-w-2xl">
        <div class="text-xs font-bold uppercase tracking-[0.24em] text-[#B3FF66] mb-3">Welcome to {ctx['bname']} · {ctx['city']}</div>
        <h1 class="text-4xl sm:text-6xl lg:text-[66px] font-extrabold uppercase leading-[1.08] tracking-tight">
          Get Your Dream <span class="text-[#B3FF66]">Style</span> &amp; Hair.
        </h1>
        <p class="mt-5 text-sm sm:text-base text-white/80 max-w-lg leading-relaxed">
          Precision cuts, lived-in colour, and tailored hair artistry rated {ctx['rating_str']}★ by {ctx['reviews_count']}+ loyal guests in {ctx['city']}.
        </p>
        <div class="mt-8 flex flex-wrap items-center gap-4">
          <button onclick="openBookingModal('Hair Appointment')" class="hc-btn-lime px-8 py-4 text-xs font-bold uppercase tracking-widest">
            Book Appointment
          </button>
          <a href="#pricing" class="hc-btn-mint px-8 py-4 text-xs font-bold uppercase tracking-widest">
            View Pricing
          </a>
        </div>
      </div>
    </div>
  </section>

  <!-- OPENING HOURS + COUNTERS STRIP -->
  <section class="bg-[#F7F7F7] border-b border-black/5 py-12">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 grid grid-cols-2 lg:grid-cols-4 gap-6 text-center">
      <div><div class="text-3xl font-extrabold text-[#222222]">{ctx['reviews_count']}<span class="text-[#ABC502]">+</span></div><div class="text-xs uppercase tracking-wider mt-1">Happy Clients</div></div>
      <div><div class="text-3xl font-extrabold text-[#222222]">{ctx['rating_str']}<span class="text-[#ABC502]">★</span></div><div class="text-xs uppercase tracking-wider mt-1">Google Rating</div></div>
      <div><div class="text-3xl font-extrabold text-[#222222]">Tue–Sun</div><div class="text-xs uppercase tracking-wider mt-1">9:30 AM – 7:00 PM</div></div>
      <div><div class="text-3xl font-extrabold text-[#222222]">100<span class="text-[#ABC502]">%</span></div><div class="text-xs uppercase tracking-wider mt-1">Senior Stylists</div></div>
    </div>
  </section>

  <!-- OUR PRICING PACKAGES -->
  <section id="pricing" class="max-w-7xl mx-auto px-5 sm:px-8 py-24 reveal">
    <div class="text-center mb-14">
      <h2 class="text-3xl sm:text-4xl uppercase tracking-wide text-[#222222]">
        <strong class="font-extrabold text-[#ABC502]">OUR</strong> <span class="font-light">PRICING</span>
      </h2>
      <p class="mt-2 text-xs uppercase tracking-[0.2em] text-[#888888]">Transparent Salon Packages in {ctx['city']}</p>
    </div>
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      {pkg_cards}
    </div>
  </section>

  <!-- OUR SERVICES WITH CONCENTRIC RING HOVER -->
  <section id="services" class="bg-[#F7F7F7] py-20 reveal">
    <div class="max-w-7xl mx-auto px-5 sm:px-8">
      <div class="text-center mb-12">
        <h2 class="text-3xl sm:text-4xl uppercase tracking-wide text-[#222222]">
          <strong class="font-extrabold text-[#ABC502]">OUR</strong> <span class="font-light">SERVICES</span>
        </h2>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {svc_icons}
      </div>
    </div>
  </section>

  <!-- EDGE-TO-EDGE 4-PHOTO GALLERY STRIP -->
  <section id="gallery" class="grid grid-cols-2 lg:grid-cols-4">
    <div class="group relative aspect-square overflow-hidden"><img src="{g1}" alt="Style 1" class="w-full h-full object-cover transition duration-500 group-hover:scale-110" /><div class="absolute inset-0 bg-[#ABC502]/75 opacity-0 group-hover:opacity-100 transition flex items-center justify-center text-white text-xs font-bold uppercase tracking-widest">Cut &amp; Style</div></div>
    <div class="group relative aspect-square overflow-hidden"><img src="{g2}" alt="Style 2" class="w-full h-full object-cover transition duration-500 group-hover:scale-110" /><div class="absolute inset-0 bg-[#ABC502]/75 opacity-0 group-hover:opacity-100 transition flex items-center justify-center text-white text-xs font-bold uppercase tracking-widest">Balayage</div></div>
    <div class="group relative aspect-square overflow-hidden"><img src="{g3}" alt="Style 3" class="w-full h-full object-cover transition duration-500 group-hover:scale-110" /><div class="absolute inset-0 bg-[#ABC502]/75 opacity-0 group-hover:opacity-100 transition flex items-center justify-center text-white text-xs font-bold uppercase tracking-widest">Treatment</div></div>
    <div class="group relative aspect-square overflow-hidden"><img src="{g4}" alt="Style 4" class="w-full h-full object-cover transition duration-500 group-hover:scale-110" /><div class="absolute inset-0 bg-[#ABC502]/75 opacity-0 group-hover:opacity-100 transition flex items-center justify-center text-white text-xs font-bold uppercase tracking-widest">Blowout</div></div>
  </section>

  <!-- INLINE RESERVATION FORM -->
  <section id="reserve" class="max-w-5xl mx-auto px-5 py-24 reveal">
    <div class="text-center mb-10">
      <h2 class="text-3xl sm:text-4xl uppercase text-[#222222]"><strong class="font-extrabold text-[#ABC502]">RESERVATION</strong> <span class="font-light">HERE</span></h2>
      <p class="mt-3 text-sm text-[#666666] max-w-xl mx-auto">“{ctx['review_quote']}” — {ctx['rating_str']}★ Google Review</p>
    </div>
    <form onsubmit="submitPreviewForm(event)" class="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-[#F7F7F7] p-8 border border-black/10">
      <input type="text" required placeholder="Your Name" class="px-4 py-3 text-sm bg-white border border-black/10" />
      <input type="tel" required placeholder="Phone Number" class="px-4 py-3 text-sm bg-white border border-black/10" />
      <select class="px-4 py-3 text-sm bg-white border border-black/10">
        <option>Signature Cut &amp; Style</option>
        <option>Balayage &amp; Colour</option>
        <option>Keratin &amp; Gloss Treatment</option>
      </select>
      <input type="date" class="px-4 py-3 text-sm bg-white border border-black/10" />
      <button type="submit" class="hc-btn-lime sm:col-span-2 py-4 text-xs font-bold uppercase tracking-widest">Confirm Reservation</button>
    </form>
  </section>

  <!-- DARK SALON FOOTER -->
  <footer class="bg-[#161616] text-white/75 py-12">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="mb-2">{logo_dark}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs text-white/50">© 2026 {ctx['bname']}. All Rights Reserved.</div>
    </div>
  </footer>

  <script>
    window.addEventListener('scroll', () => {{
      const h = document.getElementById('hc-header');
      if (h) h.classList.toggle('scrolled', window.scrollY > 50);
    }});
  </script>
  {render_shared_tail(ctx, "Reserve Your Chair", f"Book directly with {ctx['bname_raw']} — our salon desk will confirm shortly.", "#ABC502", "#ffffff")}
</body>
</html>"""


# =============================================================================
# 5. LAW FIRMS & ATTORNEYS — Lawsy
# Palette: #FF7D00 Burnt Tangerine + #070812 Midnight Obsidian + #FFF8F2 / #F7F5F0 Cream/Stone
# Fonts: Playfair Display + Outfit | Signature: Centered Serif Hero w/ Inline Play Pill + Rotating Globe,
# 5-Circle Photo Medallions, Dark Inversion Hover Process Cards, Solid #FF7D00 CTA Banner
# =============================================================================
def render_law(ctx: Dict[str, Any]) -> str:
    logo_hdr = render_brand_logo("law", ctx["bname_raw"], "#070812", "#FF7D00", "#070812")
    stars = f'<span class="inline-flex items-center gap-0.5 text-[#FF7D00]">{ICONS["star"] * 5}</span>'

    p1 = "https://images.unsplash.com/photo-1589829545856-d10d557cf95f?auto=format&fit=crop&w=900&q=85"
    p2 = "https://images.unsplash.com/photo-1505664194779-8beaceb93744?auto=format&fit=crop&w=700&q=80"
    p3 = "https://images.unsplash.com/photo-1521791055366-0d553872125f?auto=format&fit=crop&w=700&q=80"

    process = [
        ("01", "Confidential Case Evaluation", "Speak directly with a senior advisor to review facts, deadlines, and strategic options."),
        ("02", "Tailored Legal Strategy", "We prepare airtight documentation, evidence, and transparent fee milestones."),
        ("03", "Decisive Representation", "Relentless advocacy inside negotiations and the courtroom until resolution."),
    ]
    proc_cards = ""
    for num, t, d in process:
        proc_cards += f"""
        <div onclick="openBookingModal('{html_lib.escape(t)}')" class="law-proc group cursor-pointer relative bg-[#F7F5F0] rounded-lg p-8 pt-10 text-center transition-all duration-400">
          <div class="w-14 h-14 mx-auto -mt-16 mb-5 rounded-full bg-[#FF7D00] text-white font-outfit font-bold text-lg flex items-center justify-center shadow-lg border-4 border-white">
            {num}
          </div>
          <h3 class="law-proc-t font-playfair text-2xl font-semibold text-[#070812] mb-3 transition-colors">{html_lib.escape(t)}</h3>
          <p class="law-proc-d text-sm text-[#5A5B6A] leading-relaxed transition-colors">{html_lib.escape(d)}</p>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ctx['bname']} — Legal Counsel &amp; Advisory in {ctx['city']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ font-family: 'Outfit', sans-serif; color: #5A5B6A; background: #ffffff; }}
    .font-playfair {{ font-family: 'Playfair Display', serif; }}
    .font-outfit {{ font-family: 'Outfit', sans-serif; }}
    .law-hero-bg {{ background: radial-gradient(circle at 50% 18%, #FFF1E5 0%, #FFF8F2 48%, #FBF7F2 100%); }}
    /* Lawsy Signature Lift Button (.casebtn1) */
    .law-btn {{
      background: #FF7D00; color: #ffffff; border-radius: 4px; padding: 14px 28px;
      font-weight: 600; font-size: 15px; display: inline-flex; align-items: center; gap: 8px;
      transition: all 0.4s ease-in-out;
    }}
    .law-btn:hover {{ transform: translateY(-5px); background: #070812; color: #ffffff; box-shadow: 0 14px 28px rgba(7,8,18,0.18); }}
    .law-btn-out {{
      border: 1px solid #070812; color: #070812; border-radius: 4px; padding: 14px 26px;
      font-weight: 600; font-size: 15px; display: inline-flex; align-items: center; gap: 8px;
      transition: all 0.4s ease-in-out;
    }}
    .law-btn-out:hover {{ transform: translateY(-5px); background: #070812; color: #ffffff; }}
    /* Lawsy Dark Inversion Process Card Hover */
    .law-proc:hover {{ background: #070812; transform: translateY(-6px); box-shadow: 0 20px 40px rgba(7,8,18,0.16); }}
    .law-proc:hover .law-proc-t {{ color: #ffffff; }}
    .law-proc:hover .law-proc-d {{ color: rgba(255,255,255,0.75); }}
    @keyframes spinSlow {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    .globe-spin {{ animation: spinSlow 45s linear infinite; }}
    .law-tab.active {{ background: #FF7D00; color: #ffffff; border-color: #FF7D00; }}
    .reveal {{ opacity: 0; transform: translateY(26px); transition: all 0.75s ease; }}
    .reveal.is-visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body class="antialiased">

  <!-- MINIMALIST STICKY HEADER -->
  <header class="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-black/5">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 h-20 flex items-center justify-between gap-4">
      <a href="#" class="text-base sm:text-lg">{logo_hdr}</a>

      <nav class="hidden md:flex items-center gap-8 text-sm font-medium text-[#070812]">
        <a href="#" class="text-[#FF7D00]">Home</a>
        <a href="#about" class="hover:text-[#FF7D00] transition">About Us</a>
        <a href="#practice" class="hover:text-[#FF7D00] transition">Practice Areas</a>
        <a href="#process" class="hover:text-[#FF7D00] transition">Process</a>
        <a href="#contact" class="hover:text-[#FF7D00] transition">Consultation</a>
      </nav>

      <button onclick="openBookingModal('Confidential Case Evaluation')" class="law-btn !py-2.5 !px-5 !text-sm">
        Case Evaluation
      </button>
    </div>
  </header>

  <!-- CENTERED EDITORIAL SERIF HERO WITH FLANKING METRICS & 5-CIRCLE MEDALLIONS -->
  <section class="law-hero-bg relative pt-16 pb-28 overflow-hidden">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
      <!-- Left Flank: Rotating Wireframe Globe -->
      <div class="hidden lg:flex lg:col-span-2 flex-col items-start gap-6">
        <svg class="globe-spin w-16 h-16 text-[#FF7D00]/75" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="1.4">
          <circle cx="32" cy="32" r="28"/><ellipse cx="32" cy="32" rx="13" ry="28"/><line x1="4" y1="32" x2="60" y2="32"/><path d="M9 18h46M9 46h46"/>
        </svg>
        <div class="text-xs font-medium text-[#070812]">
          <div class="font-bold text-[#FF7D00]">{ctx['city']}</div>
          <div>Senior Legal Counsel</div>
        </div>
      </div>

      <!-- Center Editorial Hero -->
      <div class="lg:col-span-8 text-center">
        <span class="inline-block px-4 py-1.5 rounded-full bg-[#FFF1E5] text-[#FF7D00] text-xs font-semibold uppercase tracking-widest mb-5">
          {ctx['bname']} · {ctx['city']}
        </span>
        <h1 class="font-playfair text-4xl sm:text-6xl lg:text-[62px] font-medium text-[#070812] leading-[1.16]">
          Dedicated Representation, Strongest
          <button onclick="openBookingModal('Case Consultation')" class="inline-flex items-center gap-2 align-middle mx-1 px-4 py-1.5 rounded-full bg-[#FFF1E5] border border-[#FF7D00]/30 text-[#FF7D00] font-outfit text-xs font-bold uppercase tracking-wider hover:bg-[#FF7D00] hover:text-white transition">
            {ICONS["play"]} Consult
          </button>
          Advocates.
        </h1>
        <p class="mt-5 text-base text-[#5A5B6A] max-w-xl mx-auto leading-relaxed">
          Clear counsel, discreet handling, and vigorous advocacy protecting your rights, family, and business interests across {ctx['city']}.
        </p>
        <div class="mt-9 flex flex-wrap items-center justify-center gap-4">
          <button onclick="openBookingModal('Request Case Evaluation')" class="law-btn">
            <span>Request Case Evaluation</span> {ICONS["arrow_r"]}
          </button>
          <a href="{ctx['phone_href']}" class="law-btn-out">
            {ICONS["phone"]} <span>{ctx['phone']}</span>
          </a>
        </div>
      </div>

      <!-- Right Flank: Vertical Serif KPI Stats -->
      <div class="lg:col-span-2 flex lg:flex-col justify-center gap-6 text-center lg:text-right border-t lg:border-t-0 lg:border-l border-black/10 pt-6 lg:pt-0 lg:pl-6">
        <div><div class="font-playfair text-3xl font-bold text-[#070812]">98%</div><div class="text-[11px] uppercase tracking-wider">Client Satisfaction</div></div>
        <div><div class="font-playfair text-3xl font-bold text-[#070812]">{ctx['rating_str']}★</div><div class="text-[11px] uppercase tracking-wider">{ctx['reviews_count']}+ Reviews</div></div>
        <div><div class="font-playfair text-3xl font-bold text-[#FF7D00]">24/7</div><div class="text-[11px] uppercase tracking-wider">Confidential Desk</div></div>
      </div>
    </div>

    <!-- 5 Overlapping Circular Legal Medallions Straddling Hero Boundary -->
    <div class="max-w-4xl mx-auto px-5 mt-14 flex items-center justify-center -space-x-4 sm:-space-x-3">
      <img src="{p2}" alt="Law Library" class="w-20 h-20 sm:w-28 sm:h-28 rounded-full object-cover border-4 border-white shadow-lg grayscale hover:grayscale-0 transition" />
      <img src="{p3}" alt="Strategy" class="w-24 h-24 sm:w-32 sm:h-32 rounded-full object-cover border-4 border-white shadow-lg" />
      <img src="{p1}" alt="Advocacy" class="w-28 h-28 sm:w-36 sm:h-36 rounded-full object-cover border-4 border-[#FF7D00] shadow-xl z-10" />
      <img src="{p2}" alt="Counsel" class="w-24 h-24 sm:w-32 sm:h-32 rounded-full object-cover border-4 border-white shadow-lg" />
      <img src="{p3}" alt="Courthouse" class="w-20 h-20 sm:w-28 sm:h-28 rounded-full object-cover border-4 border-white shadow-lg grayscale hover:grayscale-0 transition" />
    </div>
  </section>

  <!-- ABOUT & PRACTICE AREAS SPLIT -->
  <section id="about" class="max-w-7xl mx-auto px-5 sm:px-8 py-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center reveal">
    <div class="lg:col-span-5">
      <img src="{p1}" alt="Counsel at {ctx['bname']}" class="w-full rounded-lg shadow-xl object-cover aspect-[4/3.6]" />
    </div>
    <div id="practice" class="lg:col-span-7">
      <span class="inline-block px-3.5 py-1 rounded bg-[#FFF1E5] text-[#FF7D00] text-xs font-bold uppercase tracking-wider mb-3">PRACTICE FOCUS</span>
      <h2 class="font-playfair text-3xl sm:text-5xl font-medium text-[#070812] leading-tight">Navigating Complex Legal Decisions With Clarity</h2>
      <div class="mt-6 flex flex-wrap gap-2">
        <button onclick="switchLawTab(0, this)" class="law-tab active px-4 py-2 text-xs font-semibold rounded border border-black/15 transition">Advisory &amp; Defense</button>
        <button onclick="switchLawTab(1, this)" class="law-tab px-4 py-2 text-xs font-semibold rounded border border-black/15 transition">Business &amp; Contracts</button>
        <button onclick="switchLawTab(2, this)" class="law-tab px-4 py-2 text-xs font-semibold rounded border border-black/15 transition">Family &amp; Estate</button>
      </div>
      <p id="law-tab-text" class="mt-5 text-base leading-relaxed">
        Every case at {ctx['bname']} receives thorough preparation, direct partner communication, and strategic courtroom representation across {ctx['city']}.
      </p>
      <div class="mt-7">
        <button onclick="openBookingModal('Private Legal Consultation')" class="law-btn">Book Private Consultation {ICONS["arrow_r"]}</button>
      </div>
    </div>
  </section>

  <!-- 3-STEP WORK PROCESS (DARK INVERSION HOVER CARDS) -->
  <section id="process" class="bg-white py-20 reveal">
    <div class="max-w-7xl mx-auto px-5 sm:px-8">
      <div class="text-center max-w-xl mx-auto mb-20">
        <span class="inline-block px-3.5 py-1 rounded bg-[#FFF1E5] text-[#FF7D00] text-xs font-bold uppercase tracking-wider mb-2">OUR WORK PROCESS</span>
        <h2 class="font-playfair text-3xl sm:text-5xl font-medium text-[#070812]">How We Protect Your Interests</h2>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
        {proc_cards}
      </div>
    </div>
  </section>

  <!-- SOLID #FF7D00 FULL-BLEED CTA BANNER -->
  <section id="contact" class="bg-[#FF7D00] text-white py-20 reveal">
    <div class="max-w-5xl mx-auto px-5 text-center">
      <div class="mb-4">{stars}</div>
      <h2 class="font-playfair text-3xl sm:text-5xl font-semibold">Ready to Protect Your Future?</h2>
      <p class="mt-4 text-sm sm:text-base text-white/90 max-w-2xl mx-auto">“{ctx['review_quote']}” — Verified {ctx['city']} Client</p>
      <div class="mt-8 flex flex-wrap items-center justify-center gap-4">
        <button onclick="openBookingModal('Free Initial Evaluation')" class="px-7 py-3.5 rounded bg-white text-[#070812] font-bold text-sm hover:bg-[#070812] hover:text-white transition">
          Request Consultation
        </button>
        <a href="{ctx['phone_href']}" class="px-7 py-3.5 rounded bg-[#070812] text-white font-bold text-sm hover:bg-white hover:text-[#070812] transition">
          Call {ctx['phone']}
        </a>
      </div>
    </div>
  </section>

  <!-- CLEAN EDITORIAL WHITE FOOTER -->
  <footer class="bg-white border-t border-black/10 py-12 text-[#5A5B6A]">
    <div class="max-w-7xl mx-auto px-5 sm:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
      <div>
        <div class="mb-2">{logo_hdr}</div>
        <div class="text-xs">{ctx['addr']} · {ctx['phone']}</div>
      </div>
      <div class="text-xs">© 2026 {ctx['bname']}. Confidential Client Counsel.</div>
    </div>
  </footer>

  <script>
    const lawCopy = [
      "Every case at {ctx['bname_js']} receives thorough preparation, direct partner communication, and strategic courtroom representation across {ctx['city']}.",
      "From commercial agreements and corporate structuring to dispute resolution, we safeguard growing {ctx['city']} businesses with decisive legal clarity.",
      "Discreet, compassionate counsel guiding families through complex transitions, wills, trusts, and asset protection with dignity."
    ];
    function switchLawTab(i, btn) {{
      document.querySelectorAll('.law-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('law-tab-text').textContent = lawCopy[i];
    }}
  </script>
  {render_shared_tail(ctx, "Request Confidential Consultation", f"All enquiries to {ctx['bname_raw']} are handled in strict confidence.", "#FF7D00", "#ffffff")}
</body>
</html>"""
