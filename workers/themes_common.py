import html as html_lib
import re
from typing import Any, Dict
from urllib.parse import quote

from config import settings


# Crisp minimalist SVG icons (1.6px stroke) — zero generic Unicode emojis
ICONS = {
    "phone": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    "pin": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "clock": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "mail": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>',
    "arrow_ne": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>',
    "arrow_r": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>',
    "check": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "star": '<svg class="w-3.5 h-3.5 fill-current shrink-0" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>',
    "play": '<svg class="w-4 h-4 fill-current shrink-0" viewBox="0 0 24 24"><polygon points="6 4 20 12 6 20 6 4"/></svg>',
    "shield": '<svg class="w-5 h-5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    "calendar": '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "menu": '<svg class="w-5 h-5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>',
}


def render_brand_logo(niche: str, bname: str, primary: str, accent: str, text_color: str = "#111827") -> str:
    """Generate a clean, bespoke geometric SVG emblem + wordmark for the client's brand (zero copied logos)."""
    marks = {
        "dentist": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="11" fill="{primary}"/><path d="M14 13c0-2.5 2-4 4-3.5 1.3.3 2 .8 2 .8s.7-.5 2-.8c2-.5 4 1 4 3.5 0 4-1.5 7-2 11-.3 2.5-1.5 3.5-2.5 3.5-.8 0-1.2-1.5-1.5-3.5-.3 2-.7 3.5-1.5 3.5-1 0-2.2-1-2.5-3.5-.5-4-2-7-2-11z" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><circle cx="29" cy="11" r="3" fill="{accent}"/></svg>',
        "plumber": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="10" fill="{primary}"/><path d="M20 9c-4.5 5.5-7 9.2-7 13a7 7 0 1 0 14 0c0-3.8-2.5-7.5-7-13z" fill="{accent}"/><path d="M17.5 23.5a2.8 2.8 0 0 0 2.5 2" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>',
        "restaurant": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="19" stroke="{accent}" stroke-width="1.5" fill="{primary}"/><path d="M11 23h18M13 23a7 7 0 0 1 14 0M20 14v2M17 12h6" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/></svg>',
        "salon": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="20" fill="{primary}"/><circle cx="14" cy="25" r="3" stroke="{accent}" stroke-width="1.8"/><circle cx="26" cy="25" r="3" stroke="{accent}" stroke-width="1.8"/><path d="M16 22.5L26 11M24 22.5L14 11" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>',
        "law": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="6" fill="{primary}"/><path d="M20 10v20M12 15h16M13 30h14M10 22l2-7 2 7a2.5 2.5 0 0 1-4 0zM26 22l2-7 2 7a2.5 2.5 0 0 1-4 0z" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "roofing": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="10" fill="{primary}"/><path d="M8 22L20 11l12 11" stroke="{accent}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M13 21v9h14v-9" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "hotel": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><rect x="1" y="1" width="38" height="38" stroke="{accent}" stroke-width="1.5" fill="{primary}"/><path d="M12 28V15l8-5 8 5v13M17 28v-6h6v6" stroke="{accent}" stroke-width="1.8" stroke-linejoin="round"/></svg>',
        "medspa": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="19" fill="{primary}18" stroke="{primary}" stroke-width="1.2"/><path d="M20 11c2.5 4 4 7.5 4 11a4 4 0 1 1-8 0c0-3.5 1.5-7 4-11z" stroke="{primary}" stroke-width="1.6"/><path d="M20 26c-5 0-9-3-10-8 4 0 7.5 2 10 8zm0 0c5 0 9-3 10-8-4 0-7.5 2-10 8z" stroke="{accent}" stroke-width="1.4" stroke-linejoin="round"/></svg>',
        "gym": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><polygon points="6,4 38,4 34,36 2,36" fill="{primary}"/><path d="M22 10l-7 11h6l-3 9 9-12h-6l1-8z" fill="#fff"/></svg>',
        "auto": f'<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="19" fill="#fff"/><path d="M10 23l2.5-6.5A3 3 0 0 1 15.3 14.5h9.4a3 3 0 0 1 2.8 2L30 23v4h-2.5v-2h-15v2H10v-4z" fill="{primary}"/><circle cx="14.5" cy="22" r="1.8" fill="{accent}"/><circle cx="25.5" cy="22" r="1.8" fill="{accent}"/></svg>',
    }
    svg = marks.get(niche, marks["law"])
    return (
        f'<span class="inline-flex items-center gap-2.5 min-w-0">'
        f'{svg}'
        f'<span class="font-bold tracking-tight truncate leading-none" style="color:{text_color};">{html_lib.escape(bname)}</span>'
        f'</span>'
    )


def prepare_lead_context(lead: Dict[str, Any], asset_prefix: str = "../assets/themes") -> Dict[str, Any]:
    bname_raw = (lead.get("business_name") or "Local Business").strip()
    cat_raw = (lead.get("category") or "Local Business").strip()
    loc_raw = (lead.get("location") or "Your Area").strip()
    addr_raw = (lead.get("address") or loc_raw).strip()
    phone_raw = (lead.get("phone") or "").strip()
    email_raw = (lead.get("email") or "").strip()
    rating = float(lead.get("rating") or 4.9)
    reviews_count = int(lead.get("reviews_count") or 128)
    snippet_raw = (lead.get("reviews_snippet") or "").strip()
    short_city_raw = loc_raw.split(",")[0].strip() or "Your Area"

    phone_digits = re.sub(r"\D", "", phone_raw)
    phone_display = phone_raw if phone_raw else "Book Online Anytime"
    phone_href = f"tel:{phone_digits}" if phone_digits else "#booking-modal"

    owner_wa_digits = re.sub(r"\D", "", settings.AGENCY_OWNER_WHATSAPP or "+923293246454")
    claim_msg = quote(
        f"Hi Zai! I just viewed the custom website preview you designed for {bname_raw} and would love to discuss launching it on our domain."
    )
    owner_wa_url = f"https://wa.me/{owner_wa_digits}?text={claim_msg}"
    owner_email_url = (
        f"mailto:{html_lib.escape(settings.GMAIL_ADDRESS)}"
        f"?subject={quote(f'Custom Website Preview for {bname_raw}')}"
    )

    review_quote = (
        snippet_raw
        if len(snippet_raw) > 28
        else f"Outstanding experience from the very first call. Clear communication, attention to every detail, and genuinely dependable service right here in {short_city_raw}."
    )

    return {
        "id": int(lead.get("id") or 0),
        "bname_raw": bname_raw,
        "bname": html_lib.escape(bname_raw),
        "bname_js": bname_raw.replace("\\", "\\\\").replace("'", "\\'"),
        "cat_raw": cat_raw,
        "cat": html_lib.escape(cat_raw),
        "city_raw": short_city_raw,
        "city": html_lib.escape(short_city_raw),
        "loc": html_lib.escape(loc_raw),
        "addr": html_lib.escape(addr_raw),
        "phone": html_lib.escape(phone_display),
        "phone_href": phone_href,
        "email": html_lib.escape(email_raw or f"hello@{re.sub(r'[^a-z0-9]', '', bname_raw.lower())[:18] or 'business'}.com"),
        "rating": rating,
        "rating_str": f"{rating:.1f}",
        "reviews_count": reviews_count,
        "review_quote": html_lib.escape(review_quote),
        "asset_prefix": asset_prefix.rstrip("/"),
        "owner_wa_url": owner_wa_url,
        "owner_email_url": owner_email_url,
    }


def render_shared_tail(ctx: Dict[str, Any], modal_title: str, modal_sub: str, accent: str, btn_text: str = "#ffffff") -> str:
    """Shared interactive booking modal, scroll-reveal observer, toast confirmation & subtle dismissible creator pill."""
    return f"""
  <!-- INTERACTIVE BOOKING / QUOTE MODAL -->
  <div id="booking-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-4">
    <div onclick="closeBookingModal()" class="absolute inset-0 bg-slate-950/60 backdrop-blur-sm"></div>
    <div class="relative bg-white text-slate-900 rounded-2xl max-w-md w-full p-7 sm:p-8 shadow-2xl border border-slate-200">
      <button onclick="closeBookingModal()" aria-label="Close" class="absolute top-4 right-4 w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-sm transition">×</button>
      <div class="text-[11px] font-bold uppercase tracking-widest mb-1" style="color:{accent};">{ctx['bname']}</div>
      <h3 class="text-2xl font-bold tracking-tight mb-1 text-slate-900">{html_lib.escape(modal_title)}</h3>
      <p class="text-xs text-slate-500 mb-6">{html_lib.escape(modal_sub)}</p>
      <form onsubmit="submitPreviewForm(event)" class="space-y-3.5">
        <input id="modal-service-input" type="text" placeholder="Service or Request" class="w-full px-3.5 py-2.5 text-sm bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2" />
        <input type="text" required placeholder="Full Name" class="w-full px-3.5 py-2.5 text-sm bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2" />
        <input type="tel" required placeholder="Phone Number" class="w-full px-3.5 py-2.5 text-sm bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2" />
        <input type="date" class="w-full px-3.5 py-2.5 text-sm bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2" />
        <button type="submit" class="w-full py-3 rounded-lg text-sm font-bold shadow-md transition hover:opacity-90" style="background:{accent};color:{btn_text};">
          Confirm Request
        </button>
      </form>
    </div>
  </div>

  <!-- SUBTLE DISMISSIBLE STUDIO PREVIEW BADGE -->
  <div id="studio-preview-badge" class="fixed bottom-4 right-4 z-40 max-w-sm bg-slate-950/95 backdrop-blur-md text-white px-4 py-3 rounded-xl shadow-2xl border border-white/15 flex items-center gap-3 text-xs">
    <div class="leading-snug min-w-0">
      <div class="font-semibold text-white truncate">Preview for {ctx['bname']}</div>
      <div class="text-slate-400 text-[11px]">Crafted by Zai Ebad · Ready for your domain</div>
    </div>
    <a href="{ctx['owner_wa_url']}" target="_blank" class="shrink-0 px-3 py-1.5 rounded-lg bg-white text-slate-950 font-bold hover:bg-slate-200 transition">
      Launch Site
    </a>
    <button onclick="document.getElementById('studio-preview-badge').remove()" aria-label="Dismiss" class="text-slate-400 hover:text-white text-base leading-none px-1">×</button>
  </div>

  <script>
    function openBookingModal(serviceName) {{
      const m = document.getElementById('booking-modal');
      const inp = document.getElementById('modal-service-input');
      if (inp && serviceName) inp.value = serviceName;
      m.classList.remove('hidden');
      m.classList.add('flex');
      document.body.style.overflow = 'hidden';
    }}
    function closeBookingModal() {{
      const m = document.getElementById('booking-modal');
      m.classList.add('hidden');
      m.classList.remove('flex');
      document.body.style.overflow = '';
    }}
    function submitPreviewForm(e) {{
      e.preventDefault();
      closeBookingModal();
      const t = document.createElement('div');
      t.className = 'fixed top-5 right-5 z-50 bg-slate-950 text-white px-5 py-4 rounded-xl shadow-2xl max-w-sm text-xs leading-relaxed border border-white/15';
      t.innerHTML = '<div class="font-bold mb-1">Interactive Booking Preview</div><div class="text-slate-300">Once live on {ctx["bname_js"]}\\'s domain, every enquiry lands directly in your email &amp; phone. Click <strong>Launch Site</strong> below to claim it.</div>';
      document.body.appendChild(t);
      setTimeout(() => t.remove(), 5500);
    }}
    // Smooth Scroll-Reveal Observer
    const revObs = new IntersectionObserver((entries) => {{
      entries.forEach((en) => {{
        if (en.isIntersecting) {{
          en.target.classList.add('is-visible');
          revObs.unobserve(en.target);
        }}
      }});
    }}, {{ threshold: 0.12 }});
    document.querySelectorAll('.reveal').forEach((el) => revObs.observe(el));
  </script>
"""
