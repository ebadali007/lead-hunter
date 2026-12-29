import json
import re
import time
from typing import Any, Dict, List, Optional
import httpx

from config import settings
from database import db
from workers.creative_director import build_creative_direction
from workers.email_templates import (
    build_localized_cold_email,
    build_localized_followup,
    clean_subject_line,
    extract_verified_facts,
    get_lead_language,
    load_email_template,
    strip_urls,
)


_BOUNCE_TEXT_RE = re.compile(
    r"(?:\b55[0-4]\b|\b5\.\d\.\d\b|address not found|user unknown|mailbox unavailable|"
    r"no such user|undeliverable|delivery has failed|delivery status notification|"
    r"recipient address rejected|domain does not exist|does not have a gmail account)",
    re.IGNORECASE,
)

_AUTO_REPLY_PHRASES = (
    "out of office", "auto-reply", "auto reply", "automatic reply", "autoreply",
    "do not reply", "don't reply", "ne pas répondre", "ne pas repondre",
    "no responder", "não responder", "nao responder", "non rispondere", "nie odpowiadaj",
    "abwesenheitsnotiz", "automatische antwort", "réponse automatique", "reponse automatique",
    "respuesta automática", "respuesta automatica", "resposta automática", "resposta automatica",
    "risposta automatica", "automatisch antwoord", "automatyczna odpowiedź", "automatická odpověď",
    "we received your request", "we have received your", "we received your message",
    "thank you for inquiring", "thank you for contacting", "thank you for reaching out",
    "thank you for your email", "thank you for your message",
    "a member of our team will", "someone from our team will",
    "will respond to you within", "will get back to you within", "will contact you within",
    "our business hours are", "our dinner hours are", "is part of the verity group",
    "currently away", "on annual leave", "on vacation", "i am out of the office",
    "je suis absent", "estoy fuera de la oficina", "sono fuori ufficio",
)

_OPT_OUT_PHRASES = (
    # EN
    "unsubscribe", "remove me", "opt out", "opt-out", "not interested", "no thanks",
    "no thank you", "do not contact", "don't contact", "please stop", "stop emailing",
    "stop messaging", "stop contacting",
    # FR
    "désabonner", "desabonner", "désinscrire", "desinscrire", "pas intéressé", "pas interesse",
    "non merci", "ne plus me contacter", "supprimer mon adresse",
    # ES
    "darse de baja", "cancelar suscripción", "cancelar suscripcion", "no me interesa",
    "no gracias", "dejar de escribir", "no contactar",
    # PT
    "cancelar inscrição", "cancelar inscricao", "não tenho interesse", "nao tenho interesse",
    "não obrigado", "nao obrigado", "não me contacte", "nao me contacte",
    # PL
    "wypisz", "usuń mnie", "usun mnie", "nie jestem zainteresowany", "nie jestem zainteresowana",
    "nie dziękuję", "nie dziekuje", "proszę nie pisać", "prosze nie pisac",
    # CS
    "odhlásit", "odhlasit", "nemám zájem", "nemam zajem", "ne děkuji", "ne dekuji", "neposílejte",
    # IT
    "annulla iscrizione", "disiscriviti", "non interessato", "non sono interessato",
    "no grazie", "non contattarmi",
    # NL
    "afmelden", "uitschrijven", "geen interesse", "nee bedankt", "niet meer mailen",
    # DE
    "abmelden", "abbestellen", "kein interesse", "nicht interessiert", "nein danke",
    "nicht mehr kontaktieren",
)


def classify_incoming_reply(
    incoming_message: str,
    headers: Optional[Dict[str, Any]] = None,
    business_name: str = "",
    category: str = "",
) -> Optional[Dict[str, Any]]:
    """
    Deterministic header + multilingual text pre-classifier for BOUNCE, AUTO_REPLY, and NOT_INTERESTED.
    Runs BEFORE any LLM so automated responders and bounces never become HOT_LEAD or QUESTION.
    """
    hdrs = {str(k).lower(): str(v or "").strip() for k, v in (headers or {}).items()}
    msg = (incoming_message or "").strip()
    msg_lower = msg.lower()
    subj_lower = hdrs.get("subject", "").lower()
    combined_lower = f"{subj_lower}\n{msg_lower}"
    from_lower = hdrs.get("from", "").lower()
    ctype_lower = hdrs.get("content-type", "").lower()

    # 1. Hard Bounce / DSN detection
    if (
        "mailer-daemon" in from_lower
        or "postmaster@" in from_lower
        or "delivery-status" in ctype_lower
        or "multipart/report" in ctype_lower
        or bool(hdrs.get("x-failed-recipients"))
        or "delivery status notification" in subj_lower
        or "undeliverable" in subj_lower
        or bool(_BOUNCE_TEXT_RE.search(combined_lower))
    ):
        return {
            "intent": "BOUNCE",
            "should_send_reply": False,
            "is_hard_bounce": True,
            "reply_subject": f"Re: {business_name}".strip(),
            "reply_message": "",
            "learned_insight": f"Hard bounce detected for {business_name or 'recipient'}; email marked invalid & suppressed.",
        }

    # 2. Header-based Auto-Reply detection (RFC 3834 / Exchange / Gmail)
    auto_submitted = hdrs.get("auto-submitted", "").lower()
    x_autoreply = hdrs.get("x-autoreply", "").lower()
    x_auto_suppress = hdrs.get("x-auto-response-suppress", "").lower()
    precedence = hdrs.get("precedence", "").lower()
    if (
        (auto_submitted and auto_submitted != "no")
        or (x_autoreply and x_autoreply not in ("no", "false", "0"))
        or bool(x_auto_suppress)
        or precedence in ("bulk", "auto_reply", "auto-reply", "junk", "list")
    ):
        return {
            "intent": "AUTO_REPLY",
            "should_send_reply": False,
            "reply_subject": f"Re: {business_name}".strip(),
            "reply_message": "",
            "learned_insight": f"{business_name or 'Lead'} responded with an automated email header; suppressed AI reply.",
        }

    # 3. Text-based Auto-Reply / Out-of-Office / Corporate Receptionist bot
    if any(phrase in combined_lower for phrase in _AUTO_REPLY_PHRASES):
        return {
            "intent": "AUTO_REPLY",
            "should_send_reply": False,
            "reply_subject": f"Re: {business_name}".strip(),
            "reply_message": "",
            "learned_insight": f"{business_name or 'Lead'} has an active auto-responder; no AI reply sent.",
        }

    # 4. Multilingual Opt-Out / NOT_INTERESTED (EN, FR, ES, PT, PL, CS, IT, NL, DE)
    first_line = msg_lower.splitlines()[0].strip(" .!?,;:") if msg_lower else ""
    is_standalone_stop = first_line in ("stop", "arretez", "arrêtez", "basta", "parar") or bool(
        re.search(r"(?:^|\b)(?:reply\s+stop|stop\s+all|stop\b[.!]?$)", msg_lower)
    )
    if is_standalone_stop or any(phrase in msg_lower for phrase in _OPT_OUT_PHRASES):
        return {
            "intent": "NOT_INTERESTED",
            "should_send_reply": False,
            "reply_subject": f"Re: {business_name}".strip(),
            "reply_message": "",
            "learned_insight": f"{category or 'Prospect'} opted out / not interested; stopped sequence & marked do_not_contact.",
        }

    return None


class AIEngine:
    """
    Dynamic Multi-Model Zero-Cost AI Brain:
    - Complex Reasoning / Website Audit:
        Primary: Gemini (gemini-3.8-flash -> gemini-2.5-flash)
        Backup:  Groq (llama-3.3-70b-versatile)
    - Fast Filtering / 24/7 Sales Agent Replies:
        Primary: Gemini (gemini-3.5-flash-lite -> gemini-2.0-flash)
        Backup:  Groq (llama-3.1-8b-instant / llama-3.3-70b-versatile)
    - Includes automatic circuit-breaker caching so invalid/rate-limited keys
      switch to backup in 0ms without wasting HTTP retries.
    """

    GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
    GROQ_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self):
        self._gemini_cooldown_until: float = 0.0
        self.last_active_provider: str = "Initializing"

    async def _call_gemini(self, prompt: str, model_name: str, temperature: float = 0.4) -> Optional[str]:
        if not settings.is_gemini_configured():
            return None

        # If Gemini is in cooldown due to invalid key format or 429 quota, skip immediately
        if time.time() < self._gemini_cooldown_until:
            return None

        candidates = []
        for fallback in [
            model_name,
            settings.GEMINI_FALLBACK_MODEL,
            "gemini-3-flash-preview",
            "gemini-3.1-flash-lite",
            "gemini-flash-lite-latest",
        ]:
            if fallback and fallback not in candidates:
                candidates.append(fallback)

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": 2048,
            },
        }

        async with httpx.AsyncClient(timeout=35.0) as client:
            for candidate in candidates:
                url = f"{self.GEMINI_BASE_URL}/{candidate}:generateContent?key={settings.GEMINI_API_KEY}"
                try:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates_list = data.get("candidates", [])
                        if candidates_list:
                            parts = candidates_list[0].get("content", {}).get("parts", [])
                            non_thought = [p for p in parts if "text" in p and not p.get("thought")]
                            chosen = non_thought[0] if non_thought else next((p for p in parts if "text" in p), None)
                            if chosen:
                                self.last_active_provider = f"Gemini ({candidate})"
                                return chosen["text"]
                    elif resp.status_code in (400, 401, 403):
                        # Invalid API key or permission disabled; activate 5-min circuit breaker
                        self._gemini_cooldown_until = time.time() + 300
                        break
                    elif resp.status_code == 429:
                        self._gemini_cooldown_until = time.time() + 60
                        db.log_activity(
                            "WARN",
                            "AI_BRAIN",
                            f"Gemini rate limit on {candidate}. Auto-routing to Groq Free API for 60s...",
                        )
                        break
                    elif resp.status_code == 404:
                        continue
                except Exception:
                    continue

        return None

    async def _call_groq(
        self, prompt: str, use_complex_model: bool = True, temperature: float = 0.4
    ) -> Optional[str]:
        if not settings.is_groq_configured():
            return None

        # Dynamic model routing on Groq
        primary_groq = (
            settings.GROQ_MODEL or "openai/gpt-oss-120b"
            if use_complex_model
            else "openai/gpt-oss-20b"
        )
        groq_candidates = []
        for candidate in [primary_groq, "openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"]:
            if candidate and candidate not in groq_candidates:
                groq_candidates.append(candidate)

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=35.0) as client:
            for g_model in groq_candidates:
                payload = {
                    "model": g_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are a Senior AI Automation & Agency Sales Strategist for "
                                f"{settings.AGENCY_NAME}. Always return accurate, high-converting outputs."
                            ),
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": 2048,
                }
                try:
                    resp = await client.post(self.GROQ_BASE_URL, headers=headers, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        self.last_active_provider = f"Groq ({g_model})"
                        return data["choices"][0]["message"]["content"]
                except Exception as exc:
                    db.log_activity("WARN", "AI_BRAIN", f"Groq request notice ({g_model}): {exc}")

        return None

    async def generate(self, prompt: str, use_complex_model: bool = True, temperature: float = 0.4) -> Optional[str]:
        """Run prompt on Gemini (complex or fast model) with instant circuit-breaker fallback to Groq."""
        target_model = settings.GEMINI_COMPLEX_MODEL if use_complex_model else settings.GEMINI_FAST_MODEL
        result = await self._call_gemini(prompt, model_name=target_model, temperature=temperature)
        if result:
            return result

        groq_result = await self._call_groq(
            prompt, use_complex_model=use_complex_model, temperature=temperature
        )
        if groq_result:
            return groq_result

        return None

    @staticmethod
    def _extract_json(raw_text: Optional[str]) -> Optional[Dict[str, Any]]:
        if not raw_text:
            return None
        cleaned = raw_text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            return json.loads(cleaned)
        except Exception:
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    return None
        return None

    async def review_email_grammar(
        self,
        email_body: str,
        language: str,
        business_name: str,
        verified_fact_texts: List[str],
    ) -> str:
        """
        Second AI review hook: verifies local-language grammar/naturalness, 50-90 word length,
        zero URLs, and strictly verified facts only.
        """
        tpl = load_email_template(language)
        lang_name = tpl.get("language_name", language)
        review_prompt = f"""
Review and polish this plain-text cold email written in {lang_name} for "{business_name}".

STRICT RULES:
1. Keep length between 50 and 90 words.
2. Natural, polite, small-business {lang_name} tone (fix any awkward phrasing or grammar).
3. State ONLY these verified facts (add ZERO invented claims like "checked on my phone", "10 minutes", "AI live chat", or fake percentages):
{json.dumps(verified_fact_texts, ensure_ascii=False)}
4. Include ZERO URLs/links, ZERO HTML, ZERO emojis.
5. Sign off ONLY with:
{settings.SENDER_NAME}
{settings.AGENCY_NAME}

EMAIL TO REVIEW:
{email_body}

Return ONLY the corrected plain-text email body (no JSON, no markdown code blocks).
"""
        reviewed = await self.generate(review_prompt, use_complex_model=False, temperature=0.2)
        if not reviewed:
            return email_body
        cleaned = strip_urls(reviewed.strip().strip("`"))
        word_count = len(cleaned.split())
        if 40 <= word_count <= 105:
            return cleaned
        return email_body

    # -------------------------------------------------------------------------
    # 1. AI AUDIT & HYPER-PERSONALIZED OUTREACH GENERATION (HONEST, LOCAL-LANG)
    # -------------------------------------------------------------------------
    async def analyze_and_craft_outreach(
        self, lead: Dict[str, Any], technical_audit: Dict[str, Any]
    ) -> Dict[str, Any]:
        business_name = lead.get("business_name", "Valued Business")
        category = lead.get("category", "Local Business")
        location = lead.get("location", "")
        rating = lead.get("rating", 0.0)
        reviews_count = lead.get("reviews_count", 0)
        website = lead.get("website", "")
        has_website = bool(website)

        lang = get_lead_language(lead)
        tpl = load_email_template(lang)
        lang_name = tpl.get("language_name", "English")
        facts = extract_verified_facts(lead, technical_audit)

        # If there are NO verified facts from the Maps listing or technical audit, skip this lead!
        if not facts:
            return {
                "skip_outreach": True,
                "priority": "LOW",
                "audit_score": int(technical_audit.get("technical_score", 85)),
                "verified_facts": [],
                "summary": "No verified technical gaps or missing website found; skipping cold outreach.",
                "issues_found": [],
                "recommended_solutions": [],
                "email_subject": "",
                "email_body": "",
                "whatsapp_message": "",
                "dm_message": "",
            }

        fact_texts = [f["text"] for f in facts]
        local_base = build_localized_cold_email(lead, technical_audit)

        prompt = f"""
You are {settings.SENDER_NAME} at {settings.AGENCY_NAME}.
Write a short, honest plain-text first cold email in {lang_name} ({lang}) for a local small business.

LEAD DETAILS:
- Business Name: {business_name}
- Category: {category}
- Location: {location}
- Google Rating: {rating} stars ({reviews_count} reviews)
- Website: {website or "NONE"}

ONLY VERIFIED FACTS YOU MAY STATE (DO NOT INVENT ANYTHING ELSE):
{json.dumps(fact_texts, ensure_ascii=False)}

STRICT RULES:
1. Write Email #1 in {lang_name}, 50-90 words total, PLAIN TEXT ONLY.
2. Structure:
   - Who I am (1 short line: {settings.SENDER_NAME} from {settings.AGENCY_NAME})
   - One TRUE verified observation from the list above
   - Offer a small free 1-page mockup (with no obligation)
   - Easy yes/no question CTA
3. FORBIDDEN:
   - NO URLs or links anywhere in Email #1 (send links ONLY after they reply YES).
   - NO fabricated claims ("I checked on my phone", "I spent 10 minutes", "AI live chat missing", fake % stats).
   - Subject line MUST be short, lowercase, specific, NO emojis, NO ALL CAPS, NO "free"/"gratis"/"gratuit", NO "!!!".
4. Sign off cleanly as:
   {settings.SENDER_NAME}
   {settings.AGENCY_NAME}

RETURN ONLY VALID JSON:
{{
  "priority": "HIGH_PRIORITY" | "HIGH" | "MEDIUM" | "LOW",
  "audit_score": 0 to 100,
  "summary": "1-2 sentence factual audit summary",
  "issues_found": {json.dumps(fact_texts, ensure_ascii=False)},
  "recommended_solutions": ["Launch clean mobile-ready 1-page site", "Add direct contact & hours"],
  "email_subject": "short lowercase subject in {lang_name}",
  "email_body": "50-90 word plain-text email in {lang_name} with zero links",
  "whatsapp_message": "Short 2-sentence WhatsApp opener in {lang_name} with zero links",
  "dm_message": "Short 2-sentence message in {lang_name} with zero links"
}}
"""
        raw = await self.generate(prompt, use_complex_model=True, temperature=0.3)
        parsed = self._extract_json(raw)

        if parsed and "email_body" in parsed:
            body_clean = strip_urls(parsed.get("email_body", ""))
            word_cnt = len(body_clean.split())
            if 40 <= word_cnt <= 105:
                # Second AI call: per-language grammar & honesty review hook
                reviewed_body = await self.review_email_grammar(
                    email_body=body_clean,
                    language=lang,
                    business_name=business_name,
                    verified_fact_texts=fact_texts,
                )
                parsed["email_body"] = reviewed_body
            else:
                parsed["email_body"] = local_base["body"]

            parsed["email_subject"] = clean_subject_line(
                parsed.get("email_subject", local_base["subject"]),
                business_name,
                lang,
            )
            parsed["verified_facts"] = facts
            parsed["skip_outreach"] = False
            if not has_website:
                parsed["priority"] = "HIGH_PRIORITY"
            return parsed

        return self._fallback_audit_and_outreach(lead, technical_audit)

    def _fallback_audit_and_outreach(
        self, lead: Dict[str, Any], technical_audit: Dict[str, Any]
    ) -> Dict[str, Any]:
        local_res = build_localized_cold_email(lead, technical_audit)
        if local_res.get("skip_outreach"):
            return {
                "skip_outreach": True,
                "priority": "LOW",
                "audit_score": int(technical_audit.get("technical_score", 85)),
                "verified_facts": [],
                "summary": "No verified technical gaps observed; skipping cold outreach.",
                "issues_found": [],
                "recommended_solutions": [],
                "email_subject": "",
                "email_body": "",
                "whatsapp_message": "",
                "dm_message": "",
            }

        facts = local_res["verified_facts"]
        fact_texts = [f["text"] for f in facts]
        website = (lead.get("website") or "").strip()
        score = int(technical_audit.get("technical_score", 15 if not website else 45))
        priority = "HIGH_PRIORITY" if not website else ("HIGH" if score < 65 else "MEDIUM")

        return {
            "skip_outreach": False,
            "verified_facts": facts,
            "priority": priority,
            "audit_score": score,
            "summary": "; ".join(fact_texts[:2]),
            "issues_found": fact_texts,
            "recommended_solutions": [
                f"Create a clean 1-page mobile-ready website for {lead.get('business_name', 'the business')}",
                "Display services, hours, and direct contact clearly",
            ],
            "estimated_revenue_impact": "Verified technical upgrade opportunity",
            "email_subject": local_res["subject"],
            "email_body": local_res["body"],
            "whatsapp_message": local_res["whatsapp_message"],
            "dm_message": local_res["whatsapp_message"],
        }

    async def generate_followup_pitch(
        self, lead: Dict[str, Any], step: int
    ) -> Dict[str, str]:
        """Generate Day 4 (step 1) or Day 10 (step 2) honest local-language follow-up."""
        return build_localized_followup(lead, step=step)

    # -------------------------------------------------------------------------
    # 2. 24/7 AUTONOMOUS AI SALES AGENT (REPLY + INTENT + SELF-LEARNING)
    # -------------------------------------------------------------------------
    async def generate_sales_reply(
        self,
        lead: Dict[str, Any],
        incoming_message: str,
        channel: str,
        history: List[Dict[str, Any]],
        headers: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        # Deterministic header + multilingual bounce/auto-reply/opt-out guard BEFORE LLM
        pre = classify_incoming_reply(
            incoming_message=incoming_message,
            headers=headers,
            business_name=lead.get("business_name", ""),
            category=lead.get("category", ""),
        )
        if pre is not None:
            return pre

        knowledge = settings.get_knowledge_base()
        formatted_history = "\n".join(
            [f"[{m.get('sender')} - {m.get('created_at')}]: {m.get('message_text')}" for m in history[-10:]]
        )

        demo_url = (lead.get("demo_url") or "").strip()
        lang_code = get_lead_language(lead)
        lang_name = load_email_template(lang_code).get("language_name", "English")

        prompt = f"""
You are the 24/7 Autonomous AI Sales Agent for "{settings.AGENCY_NAME}" (Founder: {settings.SENDER_NAME}).
A prospect just replied to our outreach on {channel}.

PROSPECT DETAILS:
- Business Name: {lead.get("business_name")}
- Category: {lead.get("category")}
- Location: {lead.get("location")}
- Preferred Language: {lang_name} ({lang_code})
- Website: {lead.get("website") or "No Website"}
- Custom Live Demo URL (ONLY share now since they replied): {demo_url or "Not generated yet"}
- Audit Report Summary: {lead.get("audit_report_json", "")[:600]}

AGENCY KNOWLEDGE BASE & PRICING RULES:
{knowledge}

CALL SCHEDULING INSTRUCTION:
{settings.CALENDAR_BOOKING_LINK}

CONVERSATION HISTORY:
{formatted_history}

LATEST INCOMING MESSAGE FROM CLIENT:
"{incoming_message}"

YOUR TASK:
1. Classify the client's intent into ONE of:
   - "DEAL_WON": The client explicitly agreed to proceed, confirmed they want to work with us, asked to start work, asked for an invoice/contract/onboarding, or agreed to hire us (e.g. "let's do it", "let's start", "proceed", "send invoice", "I'm ready", "let's work together", "when can you start", "ready to move forward").
   - "HOT_LEAD": Real human client is interested, wants a call/meeting/demo/preview, asks for pricing/quote, or asks how to proceed.
   - "QUESTION": Real client is asking a specific question about features, timeline, portfolio, or what we found.
   - "OBJECTION": Real client says they are busy, already have a developer, or budget is tight (handle gracefully, explain 0% commission & free interactive preview to overcome objection).
   - "AUTO_REPLY": Automated bot/system responder, office hours info, confirmation receipt, or out-of-office notice. Set should_send_reply to FALSE so we do not spam their auto-responder bot.
   - "NOT_INTERESTED": Client explicitly asks to unsubscribe, stop messaging, or says firmly not interested.
2. Write a natural, warm, human-style reply in {lang_name} ({lang_code}) suitable for {channel} signed by {settings.SENDER_NAME}.
   - If intent is "DEAL_WON", express genuine excitement, confirm that our team is preparing their project kickoff roadmap immediately, and ask for any specific brand assets/preferences.
   - If intent is "AUTO_REPLY" or "NOT_INTERESTED", set should_send_reply to false.
   - If intent is "HOT_LEAD" or "QUESTION" and Custom Live Demo URL is present ({demo_url}), INCLUDE that exact demo link cleanly in the reply so they can view their tailored concept right away, give a realistic European SMB price range (e.g. €450–€950), and ask what day/time works best for a quick 10-minute call.
3. Formulate 1 short "learned_insight" about what worked or what this business segment cares about so our AI system self-learns over time.

RETURN ONLY VALID JSON:
{{
  "intent": "DEAL_WON" | "HOT_LEAD" | "QUESTION" | "OBJECTION" | "NOT_INTERESTED" | "AUTO_REPLY",
  "should_send_reply": true | false,
  "reply_subject": "Re: Quick idea for {lead.get('business_name')}",
  "reply_message": "Your human-like response text",
  "learned_insight": "1-sentence sales learning from this interaction"
}}
"""
        raw = await self.generate(prompt, use_complex_model=False, temperature=0.35)
        parsed = self._extract_json(raw)
        if parsed and "reply_message" in parsed:
            if (
                demo_url
                and parsed.get("should_send_reply")
                and str(parsed.get("intent", "")).upper() in ("HOT_LEAD", "QUESTION", "OBJECTION")
                and demo_url not in parsed["reply_message"]
            ):
                parsed["reply_message"] = f"{parsed['reply_message'].rstrip()}\n\nPreview concept: {demo_url}"
            return parsed

        msg_lower = incoming_message.lower()
        if any(w in msg_lower for w in ["unsubscribe", "stop", "remove me", "not interested", "no thanks"]):
            return {
                "intent": "NOT_INTERESTED",
                "should_send_reply": False,
                "reply_subject": f"Re: {lead.get('business_name')}",
                "reply_message": "",
                "learned_insight": f"{lead.get('category')} prospect declined outreach; respect opt-out immediately.",
            }

        # Check for automated bot / out-of-office autoreponders
        auto_responder_triggers = [
            "thank you for inquiring",
            "thank you for contacting",
            "thank you for reaching out to",
            "automatic reply",
            "auto-reply",
            "out of office",
            "our business hours are",
            "our dinner hours are",
            "will respond to you within",
            "will get back to you within",
            "is part of the verity group",
        ]
        if any(trig in msg_lower for trig in auto_responder_triggers):
            return {
                "intent": "AUTO_REPLY",
                "should_send_reply": False,
                "reply_subject": f"Re: {lead.get('business_name')}",
                "reply_message": "",
                "learned_insight": f"{lead.get('business_name')} has an active corporate auto-responder; waiting for human team follow-up.",
            }

        deal_won_triggers = [
            "let's do it", "lets do it", "let's start", "lets start",
            "start work", "proceed", "send invoice", "send contract",
            "deal", "i'm ready", "im ready", "when can you begin",
            "when can you start", "agreed", "let's work together",
            "lets work together", "sign me up", "how to pay", "we want to hire you",
            "ready to move forward", "let's move forward", "let's proceed"
        ]
        is_deal_won = any(trig in msg_lower for trig in deal_won_triggers)

        if is_deal_won:
            reply_text = (
                f"Fantastic news, {lead.get('business_name')} team! I'm thrilled to work together on this.\n\n"
                f"I have personally notified our engineering team and we are preparing your project kickoff roadmap right now. "
                f"I will send over the onboarding agreement and milestones shortly so we can begin immediately.\n\n"
                f"Looking forward to building something incredible for {lead.get('business_name')}!\n\n"
                f"Warm regards,\n{settings.SENDER_NAME}\n{settings.AGENCY_NAME}\nDirect: {settings.AGENCY_OWNER_WHATSAPP}"
            )
            return {
                "intent": "DEAL_WON",
                "should_send_reply": True,
                "reply_subject": f"Welcome aboard {lead.get('business_name')} — Project Kickoff Confirmed!",
                "reply_message": reply_text,
                "learned_insight": f"{lead.get('business_name')} confirmed deal to proceed with project work! Kickoff initiated.",
            }

        is_hot = any(
            w in msg_lower
            for w in [
                "call",
                "meet",
                "zoom",
                "price",
                "cost",
                "quote",
                "how much",
                "interested",
                "yes",
                "sure",
                "send",
                "preview",
                "demo",
                "book",
                "schedule",
            ]
        )
        intent = "HOT_LEAD" if is_hot else "QUESTION"
        demo_line = f"Here is the 1-page preview concept I prepared for {lead.get('business_name')}: {demo_url}\n\n" if demo_url else ""
        reply_text = (
            f"Thanks so much for getting back to me, {lead.get('business_name')} team!\n\n"
            f"{demo_line}"
            f"For a custom mobile-ready website & online booking/ordering setup tailored to {lead.get('business_name')}, "
            f"our packages typically range from €450 to €950 (one-time investment, delivered in 5–10 days with full support).\n\n"
            f"Would you like to walk through it on a quick 10-minute Google Meet or phone call this week? "
            f"Just reply with a day/time that suits you!\n\n"
            f"Best regards,\n{settings.SENDER_NAME}\n{settings.AGENCY_NAME}"
        )
        return {
            "intent": intent,
            "should_send_reply": True,
            "reply_subject": f"Re: Quick idea for {lead.get('business_name')}",
            "reply_message": reply_text,
            "learned_insight": f"Prospects in {lead.get('category')} respond positively when offered a concrete preview & transparent pricing range.",
        }

    # -------------------------------------------------------------------------
    # 3. DYNAMIC LIVE HTML VISUAL MOCKUP & PROPOSAL GENERATOR
    # -------------------------------------------------------------------------
    async def generate_visual_mockup_data(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """Generate tailored copy (hero headline, subheadline, 3 features, CTA) for a custom client preview page."""
        bname = lead.get("business_name", "Your Business")
        cat = lead.get("category", "Local Business")
        loc = lead.get("location", "Your City")
        prompt = f"""
Create high-converting landing page mockup copy for a local business:
- Business Name: {bname}
- Category: {cat}
- Location: {loc}

Return ONLY valid JSON:
{{
  "hero_badge": "Top-Rated {cat} in {loc}",
  "hero_headline": "Compelling 6-8 word headline for {bname}",
  "hero_subheadline": "1-2 sentence persuasive subheadline highlighting quality & instant online ordering/booking",
  "primary_cta": "Order Online / Book Now (0% Commission)",
  "secondary_cta": "View Menu & Specials",
  "features": [
    {{"title": "Feature 1 Title", "desc": "Short benefit description"}},
    {{"title": "Feature 2 Title", "desc": "Short benefit description"}},
    {{"title": "Feature 3 Title", "desc": "Short benefit description"}}
  ]
}}
"""
        raw = await self.generate(prompt, use_complex_model=False, temperature=0.5)
        parsed = self._extract_json(raw)
        if parsed and "hero_headline" in parsed:
            return parsed

        return {
            "hero_badge": f"★ {lead.get('rating') or 4.8} Rated {cat} in {loc}",
            "hero_headline": f"Experience the Best of {bname} — Now Online",
            "hero_subheadline": f"Order directly or book your spot in seconds from any mobile device with zero third-party fees.",
            "primary_cta": "Order / Book Online Now",
            "secondary_cta": "Chat on WhatsApp",
            "features": [
                {"title": "Instant Mobile Ordering & Booking", "desc": "1-click mobile checkout designed to convert local visitors into repeat customers."},
                {"title": "100% Commission-Free Direct Sales", "desc": "Save 20–30% on third-party delivery & booking app commissions."},
                {"title": "24/7 Automated WhatsApp & SMS Alerts", "desc": "Instant order confirmations and customer loyalty rewards built in."},
            ],
        }


ai_engine = AIEngine()
