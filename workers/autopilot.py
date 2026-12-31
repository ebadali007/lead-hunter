import asyncio
from datetime import datetime
import random
from typing import Any, Dict, List, Optional

from config import settings
from database import db
from workers.ai_engine import ai_engine
from workers.compliance import can_cold_email
from workers.deliverability import HARD_MAX_EMAILS_PER_MAILBOX, get_warmup_daily_cap
from workers.email_worker import email_worker
from workers.github_publisher import github_publisher
from workers.global_presets import build_europe_rotation_targets
from workers.lead_scoring import compute_lead_score, is_social_or_directory_url
from workers.maps_scraper import maps_scraper
from workers.orchestrator import orchestrator
from workers.website_auditor import website_auditor
from workers.whatsapp_worker import whatsapp_worker

# Dynamically built European rotation targets (cities of ~100k-1M pop + local search terms)
AUTOPILOT_ROTATING_TARGETS = [
    (t["location"], t["category"]) for t in build_europe_rotation_targets()
]


class AutoPilotEngine:
    """
    100% Autonomous 24/7 Cloud & Local Machine:
    - Auto-rotates worldwide locations & business categories.
    - Scrapes Google Maps authentically (no dummy data).
    - Captures live desktop + mobile website screenshots.
    - Dispatches high-converting personalized cold pitches directly to clients (Email 1st choice, WA fallback).
    - Polls Gmail IMAP for replies, negotiates, answers objections & closes deals with AI Sales Agent.
    - If client confirms project (DEAL_WON), immediately dispatches urgent alert email to agency owner!
    """

    def __init__(self):
        self.is_running = False
        self.cycle_in_progress: bool = False

    def get_next_target(self) -> Dict[str, Any]:
        """Fetch the next target city & local-language category strictly from TARGET_COUNTRIES."""
        targets = build_europe_rotation_targets()
        if not targets:
            targets = [{"location": "Lyon, France", "category": "dentiste", "country": "FR", "language": "fr"}]
        state = db.get_autopilot_state()
        rotation_idx = state.get("rotation_index", 0)
        target = targets[rotation_idx % len(targets)]
        return {
            "index": rotation_idx,
            "location": target["location"],
            "category": target["category"],
            "country": target["country"],
            "language": target["language"],
            "total_available": len(targets),
        }

    @staticmethod
    def _pre_score_scraped_candidate(item: Dict[str, Any]) -> Tuple[int, int]:
        """Rank scraped Maps businesses before insertion so high-need SMBs beat modern HTTPS giants."""
        base_score, _ = compute_lead_score(item, check_mx=False)
        website = (item.get("website") or "").strip().lower()
        reviews = int(item.get("reviews_count") or 0)
        if website.startswith("https://") and not is_social_or_directory_url(website) and reviews > 300:
            base_score -= 15
        has_email = 1 if (item.get("email") or "").strip() else 0
        return (base_score + (5 if has_email else 0), has_email)

    async def _wait_before_next_live_send(self, live_sends_so_far: int):
        """Space live outbound emails by 3-9 minutes per deliverability rules."""
        if live_sends_so_far <= 0 or settings.DRY_RUN:
            return
        delay = random.randint(
            settings.MIN_OUTREACH_DELAY_SECONDS,
            settings.MAX_OUTREACH_DELAY_SECONDS,
        )
        await asyncio.sleep(delay)

    async def _scrape_and_rank_candidates(
        self,
        needed_in_batch: int,
    ) -> Tuple[List[Dict[str, Any]], int, str, str, Dict[str, Any]]:
        """Scrape next rotating EU target (with 1 empty fallback), dedupe, and prioritize high-need leads."""
        target_info = self.get_next_target()
        location = target_info["location"]
        category = target_info["category"]
        cur_idx = target_info["index"]

        db.log_activity(
            "INFO",
            "AUTOPILOT",
            f"🌍 Auto-Rotating to Target #{cur_idx + 1}: '{category}' in '{location}' (Batch Goal: {needed_in_batch} leads).",
        )
        db.update_autopilot_state(
            rotation_index=cur_idx + 1,
            current_city=location,
            current_category=category,
        )

        max_scrape = max(14, needed_in_batch * 3 + 3)
        scraped_raw = await maps_scraper.scrape_google_maps(
            location=location,
            category=category,
            max_leads=max_scrape,
        )
        if not scraped_raw:
            fb_target = self.get_next_target()
            db.log_activity(
                "INFO",
                "AUTOPILOT",
                f"🔄 Target '{category}' in '{location}' returned 0 listings; self-healing to fallback '{fb_target['category']}' in '{fb_target['location']}'.",
            )
            cur_idx = fb_target["index"]
            location = fb_target["location"]
            category = fb_target["category"]
            target_info = fb_target
            db.update_autopilot_state(
                rotation_index=cur_idx + 1,
                current_city=location,
                current_category=category,
            )
            scraped_raw = await maps_scraper.scrape_google_maps(
                location=location,
                category=category,
                max_leads=max_scrape,
            )

        unique_candidates: List[Dict[str, Any]] = []
        seen_names = set()
        for item in scraped_raw:
            bname = (item.get("business_name") or "").strip()
            phone = (item.get("phone") or "").strip()
            web = (item.get("website") or "").strip()
            if not bname or bname.lower() in ("search", "google", "maps"):
                continue
            low_name = bname.lower()
            if low_name in seen_names:
                continue
            if db.is_duplicate_lead(bname, phone, web, email=item.get("email", "")):
                continue
            seen_names.add(low_name)
            if target_info.get("country"):
                item.setdefault("country", target_info["country"])
            if target_info.get("language"):
                item.setdefault("language", target_info["language"])
            unique_candidates.append(item)

        unique_candidates.sort(key=self._pre_score_scraped_candidate, reverse=True)
        selected = unique_candidates[:needed_in_batch]

        for item in selected:
            web = (item.get("website") or "").strip()
            ig_url = (item.get("instagram_url") or "").strip()
            if web and (not ig_url or not item.get("email")):
                try:
                    ch = await maps_scraper.extract_contact_channels(web)
                    if ch.get("email") and not item.get("email"):
                        item["email"] = ch["email"]
                    if ch.get("instagram_url") and not ig_url:
                        item["instagram_url"] = ch["instagram_url"]
                    if ch.get("facebook_url") and not item.get("facebook_url"):
                        item["facebook_url"] = ch["facebook_url"]
                    if ch.get("contact_form_url") and not item.get("contact_form_url"):
                        item["contact_form_url"] = ch["contact_form_url"]
                except Exception:
                    pass

        return selected, cur_idx, location, category, target_info

    async def run_cycle(
        self,
        batch_limit: int = 10,
        is_cloud: bool = False,
        now_dt: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        if self.cycle_in_progress:
            return {
                "ok": False,
                "status": "ALREADY_RUNNING",
                "message": "AutoPilot cycle is already in progress!",
            }
        self.cycle_in_progress = True
        try:
            return await self._run_cycle_impl(
                batch_limit=batch_limit, is_cloud=is_cloud, now_dt=now_dt
            )
        finally:
            self.cycle_in_progress = False

    async def _run_cycle_impl(
        self,
        batch_limit: int = 10,
        is_cloud: bool = False,
        now_dt: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Execute one full autonomous cycle:
        1. Check daily email quota (target: 50-60/day).
        2. Auto-rotate to next global location & category.
        3. Scrape fresh Google Maps listings (skipping DB duplicates).
        4. Audit websites, capture dual screenshots.
        5. Dispatch direct client emails (or WhatsApp fallback).
        6. Poll incoming replies, run AI Sales Agent, handle objections, close deals.
        7. If deal won, alert owner immediately.
        """
        stats = db.get_dashboard_stats()
        today = (now_dt or datetime.now()).strftime("%Y-%m-%d")
        emails_today = db.get_today_outreach_counts(now_dt=now_dt).get("emails_today", 0)
        warmup_start = db.get_warmup_start_date(now_dt=now_dt)
        acct_count = max(1, len(settings.get_smtp_accounts()))
        per_box_cap, warmup_day = get_warmup_daily_cap(
            warmup_start,
            configured_limit=min(settings.DAILY_EMAIL_LIMIT, HARD_MAX_EMAILS_PER_MAILBOX),
            now_dt=now_dt,
            hard_max=HARD_MAX_EMAILS_PER_MAILBOX,
        )
        daily_limit = per_box_cap * acct_count

        db.log_activity(
            "INFO",
            "AUTOPILOT",
            f"⚡ AutoPilot Cycle started (Warm-up Day {warmup_day}). Today's outreach: {emails_today}/{daily_limit} emails.",
        )

        # 1. First, always poll for incoming client replies and handle objections
        replies_handled = await orchestrator.poll_all_replies_once()
        if replies_handled > 0:
            db.log_activity(
                "SUCCESS",
                "AUTOPILOT",
                f"💬 AutoPilot handled {replies_handled} client reply(ies) autonomously with AI Sales Agent.",
            )

        # 1.2. Pause all automatic sending while IMAP is failing (prevent sending blind)
        imap_state = db.get_imap_status()
        if email_worker.imap_auth_failed or imap_state.get("imap_auth_failed"):
            warn_msg = imap_state.get("imap_error_message") or "Replies are NOT being read: regenerate the Gmail App Password"
            db.log_activity("ERROR", "AUTOPILOT", f"PAUSED: {warn_msg}")
            return {
                "ok": False,
                "status": "PAUSED_IMAP_FAILURE",
                "replies_handled": replies_handled,
                "message": warn_msg,
            }

        # 1.3. Check 48h Deliverability Auto-Pause (consecutive SMTP failures / 550-554 block / >3% bounce)
        pause_state = db.evaluate_outreach_health_and_maybe_pause(now_dt=now_dt)
        if pause_state.get("paused"):
            warn_msg = pause_state.get("reason") or "Outreach auto-paused for 48h deliverability protection"
            return {
                "ok": False,
                "status": "PAUSED_DELIVERABILITY",
                "replies_handled": replies_handled,
                "message": warn_msg,
            }

        # Keep single GitHub Actions run safely within its timeout budget when spacing live sends
        max_live_sends_this_run = 4 if (is_cloud and not settings.DRY_RUN) else daily_limit
        sends_this_cycle = 0

        # 1.5. Autonomous Multi-Touch Follow-Up Engine (Day 4 & Day 10 Sequences, max 2 follow-ups)
        followup_sent = 0
        if emails_today < daily_limit and sends_this_cycle < max_live_sends_this_run:
            due_followups = db.get_leads_needing_followup(max_followups=2, limit=4, now_dt=now_dt)
            for f_lead in due_followups:
                if emails_today + sends_this_cycle >= daily_limit or sends_this_cycle >= max_live_sends_this_run:
                    break
                step = int(f_lead.get("followup_count") or 0) + 1
                f_pitch = await ai_engine.generate_followup_pitch(f_lead, step=step)
                f_email = (f_lead.get("email") or "").strip()
                if f_email:
                    await self._wait_before_next_live_send(sends_this_cycle)
                    res = await email_worker.send_email(
                        lead_id=f_lead["id"],
                        to_email=f_email,
                        subject=f_pitch["subject"],
                        body=f_pitch["body"],
                        is_reply=False,
                        is_followup=True,
                        now_dt=now_dt,
                    )
                    if res.get("ok"):
                        followup_sent += 1
                        sends_this_cycle += 1
                        db.log_activity(
                            "SUCCESS",
                            "AUTOPILOT",
                            f"📬 [FOLLOW-UP #{step}] Dispatched sequence email ({res.get('status')}) to '{f_lead.get('business_name')}' at {f_email}",
                        )

        # 1.6. Dispatch initial outreach for already-AUDITED leads deferred earlier by OUTSIDE_SEND_WINDOW
        pending_sent = 0
        if emails_today + sends_this_cycle < daily_limit and sends_this_cycle < max_live_sends_this_run:
            pending_initial = db.get_pending_initial_outreach_leads(
                min_score=settings.LEAD_SCORE_THRESHOLD,
                limit=25,
            )
            for p_lead in pending_initial:
                if emails_today + sends_this_cycle >= daily_limit or sends_this_cycle >= max_live_sends_this_run:
                    break
                p_email = (p_lead.get("email") or "").strip()
                if not p_email:
                    continue
                await self._wait_before_next_live_send(sends_this_cycle)
                res = await email_worker.send_email(
                    lead_id=p_lead["id"],
                    to_email=p_email,
                    subject=p_lead.get("draft_email_subject") or f"site web pour {p_lead.get('business_name')}",
                    body=p_lead.get("draft_email_body") or "",
                    is_reply=False,
                    is_followup=False,
                    now_dt=now_dt,
                )
                if res.get("ok"):
                    pending_sent += 1
                    sends_this_cycle += 1
                    db.log_activity(
                        "SUCCESS",
                        "AUTOPILOT",
                        f"✉️ [DEFERRED QUEUE] Email dispatched ({res.get('status')}) to '{p_lead.get('business_name')}' at {p_email}",
                    )

        # 2. Check if daily quota already achieved
        emails_today += followup_sent + pending_sent
        if emails_today >= daily_limit:
            msg = f"Daily outreach goal of {daily_limit} emails already achieved for today ({today})! Standing by to handle replies."
            db.log_activity("SUCCESS", "AUTOPILOT", msg)
            return {
                "ok": True,
                "status": "QUOTA_ACHIEVED",
                "emails_today": emails_today,
                "daily_limit": daily_limit,
                "replies_handled": replies_handled,
                "message": msg,
            }

        # 3. Calculate how many leads to hunt in this batch
        remaining_quota = daily_limit - emails_today
        needed_in_batch = min(max(1, batch_limit), remaining_quota)

        # 4-5. Pick next target, scrape & pre-score high-need EU candidates (self-heal once if 0 actionable)
        dispatched_count = 0
        repos_published_this_cycle = 0
        inserted_lead_ids: List[int] = []
        cur_idx = 0
        location = ""
        category = ""

        for target_attempt in range(2):
            new_leads_to_insert, cur_idx, location, category, _ = await self._scrape_and_rank_candidates(
                needed_in_batch=needed_in_batch
            )
            batch_ids: List[int] = []
            for lead_data in new_leads_to_insert[:needed_in_batch]:
                lid = db.insert_lead(lead_data)
                if lid > 0:
                    batch_ids.append(lid)
                    inserted_lead_ids.append(lid)

            db.log_activity(
                "SUCCESS",
                "AUTOPILOT",
                f"Target '{category}' in '{location}': Saved {len(batch_ids)} prioritized unique leads to database.",
            )

            # 6. Audit websites, generate live interactive demos, and dispatch personalized outreach
            high_need_in_batch = 0
            for lead_id in batch_ids:
                lead = db.get_lead_by_id(lead_id)
                if not lead:
                    continue

                audited_lead = await website_auditor.audit_lead_and_prepare_outreach(lead)

                if (
                    not settings.DRY_RUN
                    and repos_published_this_cycle < 2
                    and not (audited_lead.get("website") or "").strip()
                    and int(audited_lead.get("buying_signal_score") or 0) >= 88
                ):
                    try:
                        pub = await asyncio.to_thread(github_publisher.publish_website_repo, audited_lead)
                        if pub.get("ok") and pub.get("live_url"):
                            repos_published_this_cycle += 1
                            db.update_lead_enrichment(lead_id=lead_id, demo_url=pub["live_url"])
                            audited_lead = db.get_lead_by_id(lead_id) or audited_lead
                            db.log_activity(
                                "SUCCESS",
                                "GITHUB",
                                f"Published public portfolio repo {pub['repo_url']} -> Live: {pub['live_url']}",
                            )
                    except Exception as pub_exc:
                        db.log_activity("WARN", "GITHUB", f"Repo publish skipped: {pub_exc}")

                lead_email = (audited_lead.get("email") or "").strip()
                lead_phone = (audited_lead.get("phone") or "").strip()

                rep_obj = audited_lead.get("audit_report") or {}
                if rep_obj.get("skip_outreach") or not (audited_lead.get("draft_email_body") or "").strip():
                    db.log_activity(
                        "INFO",
                        "AUDITOR",
                        f"Skipped '{lead['business_name']}': no verified audit facts found",
                    )
                    continue

                lead_score = int(audited_lead.get("lead_score") or 0)
                if lead_score < settings.LEAD_SCORE_THRESHOLD:
                    db.log_activity(
                        "INFO",
                        "SCORING",
                        f"Skipped '{lead['business_name']}': lead_score ({lead_score}) < threshold ({settings.LEAD_SCORE_THRESHOLD})",
                    )
                    continue

                high_need_in_batch += 1

                if lead_email:
                    comp_ok, comp_reason = can_cold_email(audited_lead)
                    if not comp_ok:
                        is_manual = comp_reason.startswith("MANUAL_ONLY")
                        db.update_lead_compliance(
                            lead_id=lead_id,
                            compliance_status="MANUAL_ONLY" if is_manual else "BLOCKED",
                            compliance_reason=comp_reason,
                            set_manual_only=is_manual,
                        )
                        db.log_activity(
                            "WARN",
                            "COMPLIANCE",
                            f"Skipped email for '{lead['business_name']}': {comp_reason}",
                        )
                    elif sends_this_cycle >= max_live_sends_this_run or (emails_today + dispatched_count) >= daily_limit:
                        db.update_lead_compliance(
                            lead_id=lead_id,
                            compliance_status="ALLOWED",
                            compliance_reason=comp_reason,
                            set_manual_only=False,
                        )
                        db.log_activity(
                            "INFO",
                            "DELIVERABILITY",
                            f"Queued '{lead['business_name']}' ({lead_email}) for next run batch cap.",
                        )
                    else:
                        await self._wait_before_next_live_send(sends_this_cycle)
                        res = await email_worker.send_email(
                            lead_id=lead_id,
                            to_email=lead_email,
                            subject=audited_lead.get("draft_email_subject", f"Quick idea for {lead['business_name']}"),
                            body=audited_lead.get("draft_email_body", ""),
                            is_reply=False,
                            is_followup=False,
                            now_dt=now_dt,
                        )
                        if res.get("ok"):
                            dispatched_count += 1
                            sends_this_cycle += 1
                            db.log_activity(
                                "SUCCESS",
                                "AUTOPILOT",
                                f"✉️ [OUTREACH {dispatched_count}/{len(batch_ids)}] Email dispatched ({res.get('status')}) to '{lead['business_name']}' at {lead_email}",
                            )
                elif lead_phone:
                    db.update_lead_compliance(
                        lead_id=lead_id,
                        compliance_status="MANUAL_ONLY",
                        compliance_reason="MANUAL_ONLY: No email found; ready in semi-manual WhatsApp/call queue",
                        set_manual_only=True,
                    )
                    db.log_activity(
                        "INFO",
                        "AUTOPILOT",
                        f"📋 '{lead['business_name']}' queued for semi-manual phone/WhatsApp outreach ({lead_phone}).",
                    )

            if high_need_in_batch > 0 or target_attempt >= 1 or sends_this_cycle > 0:
                break
            db.log_activity(
                "INFO",
                "AUTOPILOT",
                f"🔄 Batch '{category}' in '{location}' had 0 actionable high-score leads; self-healing to next EU target.",
            )

        # 7. Final poll for any replies that arrived during outreach
        replies_handled_post = await orchestrator.poll_all_replies_once()

        # Update cycle state
        cur_state = db.get_autopilot_state()
        db.update_autopilot_state(
            cycles=cur_state.get("total_cycles_completed", 0) + 1,
            rotation_index=cur_idx + 1,
            current_city=location,
            current_category=category,
        )

        db.log_activity(
            "SUCCESS",
            "AUTOPILOT",
            f"🏁 AutoPilot Cycle completed for '{category}' in '{location}'. Dispatched {dispatched_count} outreach messages. Daily emails: {emails_today + dispatched_count}/{daily_limit}.",
        )

        return {
            "ok": True,
            "status": "CYCLE_COMPLETED",
            "target": {"location": location, "category": category, "index": cur_idx},
            "new_leads_saved": len(inserted_lead_ids),
            "outreach_dispatched": dispatched_count,
            "replies_handled": replies_handled + replies_handled_post,
            "daily_total_emails": emails_today + dispatched_count,
            "daily_quota": daily_limit,
        }

    async def start_background_daemon(self, interval_minutes: int = 90):
        """Start background 24/7 AutoPilot task inside FastAPI lifespan if not already running."""
        if getattr(self, "_daemon_task", None) and not self._daemon_task.done():
            return
        self._daemon_task = asyncio.create_task(
            self.run_daemon(interval_minutes=interval_minutes, startup_delay_seconds=20)
        )

    async def stop_background_daemon(self):
        self.is_running = False
        task = getattr(self, "_daemon_task", None)
        if task and not task.done():
            task.cancel()

    async def run_daemon(self, interval_minutes: int = 90, startup_delay_seconds: int = 0):
        """Continuous background daemon loop for 24/7 autonomous hunting & follow-ups."""
        self.is_running = True
        db.log_activity("SUCCESS", "AUTOPILOT", f"24/7 AutoPilot Daemon started (Interval: {interval_minutes}m).")
        if startup_delay_seconds > 0:
            try:
                await asyncio.sleep(startup_delay_seconds)
            except asyncio.CancelledError:
                self.is_running = False
                return
        while self.is_running:
            try:
                ap_state = db.get_autopilot_state()
                if ap_state.get("is_enabled", 1):
                    await self.run_cycle(batch_limit=6, is_cloud=False)
                else:
                    db.log_activity("INFO", "AUTOPILOT", "AutoPilot cycle skipped (paused in dashboard).")
            except asyncio.CancelledError:
                self.is_running = False
                break
            except Exception as e:
                db.log_activity("WARN", "AUTOPILOT", f"AutoPilot cycle warning: {e}")

            try:
                await asyncio.sleep(max(60, interval_minutes * 60))
            except asyncio.CancelledError:
                self.is_running = False
                break


autopilot = AutoPilotEngine()
