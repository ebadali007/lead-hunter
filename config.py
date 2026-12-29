import json
import os
from pathlib import Path
from typing import Any, Dict, List
from dotenv import load_dotenv, set_key

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
KNOWLEDGE_PATH = BASE_DIR / "agency_knowledge.txt"

load_dotenv(dotenv_path=ENV_PATH, override=True)


class Settings:
    """Centralized dynamic configuration loaded from .env with live reload support."""

    def __init__(self):
        self.reload()

    def reload(self):
        load_dotenv(dotenv_path=ENV_PATH, override=True)
        # Global Safety Switch (Never send live messages while DRY_RUN=true)
        self.DRY_RUN: bool = os.getenv("DRY_RUN", "true").lower() in ("true", "1", "yes")

        # AI Brain
        self.GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
        self.GEMINI_COMPLEX_MODEL: str = os.getenv("GEMINI_COMPLEX_MODEL", "gemini-3-flash-preview").strip()
        self.GEMINI_FAST_MODEL: str = os.getenv("GEMINI_FAST_MODEL", "gemini-3.1-flash-lite").strip()
        self.GEMINI_FALLBACK_MODEL: str = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-flash-lite-latest").strip()

        self.GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
        self.GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()

        # Email / SMTP / IMAP Automation (supports custom-domain SMTP/Workspace/Zoho & Gmail fallback)
        self.GMAIL_ADDRESS: str = os.getenv("GMAIL_ADDRESS", "").strip()
        self.GMAIL_APP_PASSWORD: str = os.getenv("GMAIL_APP_PASSWORD", "").strip()
        self.SENDER_NAME: str = os.getenv("SENDER_NAME", "Zai Ebad").strip()
        self.SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
        self.SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
        self.SMTP_USER: str = os.getenv("SMTP_USER", "").strip() or self.GMAIL_ADDRESS
        self.SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "").strip() or self.GMAIL_APP_PASSWORD
        self.SENDER_EMAIL: str = os.getenv("SENDER_EMAIL", "").strip() or self.SMTP_USER or self.GMAIL_ADDRESS
        self.IMAP_HOST: str = os.getenv("IMAP_HOST", "imap.gmail.com").strip()
        self.IMAP_PORT: int = int(os.getenv("IMAP_PORT", "993"))
        self.IMAP_USER: str = os.getenv("IMAP_USER", "").strip() or self.SMTP_USER or self.GMAIL_ADDRESS
        self.IMAP_PASSWORD: str = os.getenv("IMAP_PASSWORD", "").strip() or self.SMTP_PASSWORD or self.GMAIL_APP_PASSWORD
        self.DKIM_SELECTOR: str = os.getenv("DKIM_SELECTOR", "").strip()
        self.WARMUP_START_DATE: str = os.getenv("WARMUP_START_DATE", "").strip()
        self.SMTP_ACCOUNTS_JSON: str = os.getenv("SMTP_ACCOUNTS_JSON", "").strip()

        # Agency & Booking Details
        self.AGENCY_NAME: str = os.getenv("AGENCY_NAME", "Zai Ebad Digital").strip()
        self.AGENCY_OWNER_EMAIL: str = os.getenv("AGENCY_OWNER_EMAIL", self.GMAIL_ADDRESS).strip()
        # Personal inbox that receives every lead's authentic details + audit + screenshots
        self.MY_PERSONAL_EMAIL: str = (
            os.getenv("MY_PERSONAL_EMAIL", "").strip() or self.AGENCY_OWNER_EMAIL or self.GMAIL_ADDRESS
        )
        self.SEND_LEAD_REPORTS_TO_OWNER: bool = os.getenv(
            "SEND_LEAD_REPORTS_TO_OWNER", "false"
        ).lower() in ("true", "1", "yes")
        self.AGENCY_OWNER_WHATSAPP: str = os.getenv("AGENCY_OWNER_WHATSAPP", "+923293246454").strip()
        self.CALENDAR_BOOKING_LINK: str = os.getenv(
            "CALENDAR_BOOKING_LINK", "https://calendly.com/your-agency/15min-discovery-call"
        ).strip()
        self.AGENCY_PORTFOLIO_URL: str = os.getenv(
            "AGENCY_PORTFOLIO_URL", "https://ebadali007.github.io/lead-hunter/"
        ).strip()
        self.PUBLIC_PAGES_URL: str = os.getenv(
            "PUBLIC_PAGES_URL", "https://ebadali007.github.io/lead-hunter"
        ).strip().rstrip("/")
        self.DEMOS_DIR: Path = BASE_DIR / "docs" / "demos"
        self.DEMOS_DIR.mkdir(parents=True, exist_ok=True)

        # Europe Targeting & Compliance
        self.TARGET_COUNTRIES: str = os.getenv(
            "TARGET_COUNTRIES", "FR,ES,PT,PL,CZ,IT,BE,IE,UK"
        ).strip()
        self.TARGET_CATEGORIES: str = os.getenv(
            "TARGET_CATEGORIES",
            "restaurants,dentists,hair salons,plumbers,electricians,gyms,hotels/B&Bs",
        ).strip()
        self.EXCLUDED_EMAIL_COUNTRIES: str = os.getenv(
            "EXCLUDED_EMAIL_COUNTRIES", "DE,AT,NL"
        ).strip()
        self.LEAD_SCORE_THRESHOLD: int = int(os.getenv("LEAD_SCORE_THRESHOLD", "40"))

        # Anti-Spam & Safety Limits (single mailbox hard max 40; default 25; delay 3-9 min)
        self.HARD_MAX_EMAIL_LIMIT: int = int(os.getenv("HARD_MAX_EMAIL_LIMIT", "40"))
        self.DAILY_EMAIL_LIMIT: int = min(
            max(1, int(os.getenv("DAILY_EMAIL_LIMIT", "25"))),
            max(1, self.HARD_MAX_EMAIL_LIMIT),
        )
        self.DAILY_WHATSAPP_LIMIT: int = int(os.getenv("DAILY_WHATSAPP_LIMIT", "20"))
        self.MIN_OUTREACH_DELAY_SECONDS: int = int(os.getenv("MIN_OUTREACH_DELAY_SECONDS", "180"))
        self.MAX_OUTREACH_DELAY_SECONDS: int = int(os.getenv("MAX_OUTREACH_DELAY_SECONDS", "540"))
        self.REPLY_CHECK_INTERVAL_MINUTES: int = int(os.getenv("REPLY_CHECK_INTERVAL_MINUTES", "5"))
        self.EOD_REPORT_TIME: str = os.getenv("EOD_REPORT_TIME", "20:00").strip()
        self.AUTOPILOT_ENABLED: bool = os.getenv("AUTOPILOT_ENABLED", "true").lower() in ("true", "1", "yes")

        # Playwright & Database
        self.HEADLESS_SCRAPER: bool = os.getenv("HEADLESS_SCRAPER", "true").lower() in ("true", "1", "yes")
        self.WHATSAPP_SESSION_DIR: Path = BASE_DIR / os.getenv("WHATSAPP_SESSION_DIR", "./whatsapp_session")
        self.DATABASE_PATH: Path = BASE_DIR / os.getenv("DATABASE_PATH", "./lead_hunter.db")
        self.SCREENSHOTS_DIR: Path = BASE_DIR / "screenshots"
        self.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        self.PORT: int = int(os.getenv("PORT", "8000"))

    def update_env(self, updates: dict):
        """Persist updated key-value settings to .env and reload."""
        if not ENV_PATH.exists():
            ENV_PATH.write_text("", encoding="utf-8")
        for key, value in updates.items():
            if value is not None:
                set_key(str(ENV_PATH), key, str(value))
        self.reload()

    def get_knowledge_base(self) -> str:
        """Read agency_knowledge.txt for the AI Sales Agent."""
        if KNOWLEDGE_PATH.exists():
            return KNOWLEDGE_PATH.read_text(encoding="utf-8")
        return "Agency Name: " + self.AGENCY_NAME

    def save_knowledge_base(self, content: str):
        """Overwrite agency_knowledge.txt from Dashboard UI."""
        KNOWLEDGE_PATH.write_text(content, encoding="utf-8")

    def append_self_learning_insight(self, insight: str):
        """Append new learned sales insight into agency_knowledge.txt."""
        current = self.get_knowledge_base()
        if insight.strip() and insight.strip() not in current:
            updated = current.rstrip() + f"\n- Learned Insight: {insight.strip()}\n"
            KNOWLEDGE_PATH.write_text(updated, encoding="utf-8")

    def is_gemini_configured(self) -> bool:
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY != "your_gemini_api_key_here")

    def is_groq_configured(self) -> bool:
        return bool(self.GROQ_API_KEY and self.GROQ_API_KEY != "your_groq_api_key_here")

    def get_primary_sender_email(self) -> str:
        return (self.SENDER_EMAIL or self.SMTP_USER or self.GMAIL_ADDRESS or "").strip()

    def get_smtp_accounts(self) -> List[Dict[str, Any]]:
        """Return configured SMTP accounts (supports multi-mailbox rotation or single fallback)."""
        accounts: List[Dict[str, Any]] = []
        raw_json = (self.SMTP_ACCOUNTS_JSON or "").strip()
        if raw_json:
            try:
                parsed = json.loads(raw_json)
                if isinstance(parsed, list):
                    for item in parsed:
                        if not isinstance(item, dict):
                            continue
                        user = (item.get("user") or item.get("email") or "").strip()
                        pwd = (item.get("password") or "").strip()
                        email_addr = (item.get("email") or user).strip()
                        if user and pwd and email_addr:
                            accounts.append(
                                {
                                    "email": email_addr,
                                    "user": user,
                                    "password": pwd,
                                    "host": (item.get("host") or self.SMTP_HOST).strip(),
                                    "port": int(item.get("port") or self.SMTP_PORT),
                                    "imap_host": (item.get("imap_host") or self.IMAP_HOST).strip(),
                                    "imap_port": int(item.get("imap_port") or self.IMAP_PORT),
                                    "daily_cap": min(
                                        max(1, int(item.get("daily_cap") or self.DAILY_EMAIL_LIMIT)),
                                        self.HARD_MAX_EMAIL_LIMIT,
                                    ),
                                    "warmup_start_date": (item.get("warmup_start_date") or self.WARMUP_START_DATE).strip(),
                                    "dkim_selector": (item.get("dkim_selector") or self.DKIM_SELECTOR).strip(),
                                }
                            )
            except Exception:
                pass
        if accounts:
            return accounts

        user = (self.SMTP_USER or self.GMAIL_ADDRESS or "").strip()
        pwd = (self.SMTP_PASSWORD or self.GMAIL_APP_PASSWORD or "").strip()
        email_addr = (self.SENDER_EMAIL or user).strip()
        if user and pwd and "xxxx" not in pwd and email_addr != "your_agency_email@gmail.com":
            return [
                {
                    "email": email_addr,
                    "user": user,
                    "password": pwd,
                    "host": self.SMTP_HOST,
                    "port": self.SMTP_PORT,
                    "imap_host": self.IMAP_HOST,
                    "imap_port": self.IMAP_PORT,
                    "daily_cap": min(max(1, self.DAILY_EMAIL_LIMIT), self.HARD_MAX_EMAIL_LIMIT),
                    "warmup_start_date": self.WARMUP_START_DATE,
                    "dkim_selector": self.DKIM_SELECTOR,
                }
            ]
        return []

    def is_gmail_configured(self) -> bool:
        if self.get_smtp_accounts():
            return True
        user = (self.SMTP_USER or self.GMAIL_ADDRESS or "").strip()
        pwd = (self.SMTP_PASSWORD or self.GMAIL_APP_PASSWORD or "").strip()
        return bool(
            user
            and user != "your_agency_email@gmail.com"
            and pwd
            and "xxxx" not in pwd
        )

    def is_email_configured(self) -> bool:
        return self.is_gmail_configured()


settings = Settings()

