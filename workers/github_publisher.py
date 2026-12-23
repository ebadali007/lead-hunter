import base64
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from config import settings
from workers.demo_generator import demo_generator, detect_niche

BASE_DIR = Path(__file__).resolve().parent.parent
THEMES_ASSETS_DIR = BASE_DIR / "docs" / "assets" / "themes"
SCROLLY_ASSETS_DIR = BASE_DIR / "docs" / "assets" / "scrollytelling"


def _get_github_token() -> str:
    """Resolve GitHub PAT from GH_REPO_TOKEN env var or local git credential store."""
    env_tok = os.getenv("GH_REPO_TOKEN", "").strip()
    if env_tok:
        return env_tok
    try:
        cmd = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            text=True,
            capture_output=True,
            timeout=10,
        )
        for line in cmd.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except Exception:
        pass
    return ""


def _slugify_repo_name(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (name or "website").lower()).strip("-")[:52]
    return slug or "showcase-website"


class GitHubPortfolioPublisher:
    """
    Publishes generated client / showcase websites as standalone PUBLIC GitHub repositories
    with automatic GitHub Pages hosting (https://<owner>.github.io/<repo>/) so the owner's
    GitHub profile grows organically with clean, live, portfolio-grade frontend projects.
    """

    def __init__(self, owner: str = "ebadali007"):
        self.owner = owner

    def _headers(self, token: str) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "EbadPortfolioPublisher",
        }

    def _put_file(
        self,
        client: httpx.Client,
        headers: Dict[str, str],
        repo_name: str,
        path_in_repo: str,
        content_bytes: bytes,
        commit_msg: str,
    ) -> bool:
        url = f"https://api.github.com/repos/{self.owner}/{repo_name}/contents/{path_in_repo}"
        sha = None
        r_get = client.get(url, headers=headers)
        if r_get.status_code == 200:
            sha = r_get.json().get("sha")

        payload: Dict[str, Any] = {
            "message": commit_msg,
            "content": base64.b64encode(content_bytes).decode("ascii"),
            "branch": "main",
        }
        if sha:
            payload["sha"] = sha

        r_put = client.put(url, headers=headers, json=payload)
        return r_put.status_code in (200, 201)

    def publish_website_repo(
        self,
        lead: Dict[str, Any],
        repo_name: Optional[str] = None,
        description: Optional[str] = None,
        topics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Create/update a PUBLIC GitHub repository with index.html, local AI assets, README & live Pages."""
        token = _get_github_token()
        if not token:
            return {"ok": False, "error": "No GitHub token available (set GH_REPO_TOKEN or login git)."}

        bname = (lead.get("business_name") or "Business Website").strip()
        cat = (lead.get("category") or "Business").strip()
        city = (lead.get("location") or "Global").split(",")[0].strip()
        niche = detect_niche(cat, bname)

        final_repo = _slugify_repo_name(repo_name or f"{bname}-web")
        live_url = f"https://{self.owner}.github.io/{final_repo}/"
        repo_url = f"https://github.com/{self.owner}/{final_repo}"
        final_desc = (
            description
            or f"Modern responsive {cat} website for {bname} ({city}) — interactive booking, custom branding & animations."
        )[:240]

        # Render standalone HTML using local ./assets/ path
        html_content = demo_generator.render_demo_html(lead, asset_prefix="./assets")

        # Find any local theme JPGs referenced inside html_content (e.g. ./assets/roofing_hero.jpg)
        referenced_assets = sorted(set(re.findall(r"\./assets/([a-zA-Z0-9_\-]+\.(?:jpg|jpeg|png|webp))", html_content)))

        readme_md = f"""# {bname} — {cat} Website

A modern, responsive, high-converting **{cat}** web application designed and engineered for **{bname}** ({city}).

### Live Website
👉 **{live_url}**

### Highlights
- **Industry-Tailored Design System:** Custom typography, responsive grid architecture, and smooth CSS micro-interactions.
- **Interactive Booking & Lead Capture:** Built-in appointment/quote request modal and direct click-to-call integration.
- **Custom Vector Branding:** Bespoke SVG brand emblem crafted specifically for {bname}.
- **Zero-Framework Bloat:** Lightning-fast load time with Tailwind CSS, semantic HTML5, and IntersectionObserver scroll reveals.

### Tech Stack
- HTML5 · Tailwind CSS · Modern CSS Animations (`@keyframes`, transitions, responsive grids) · Vanilla JavaScript

---
*Crafted by **Ebad Ali (Zai Ebad)** — Frontend & Full-Stack Web Developer*
"""

        headers = self._headers(token)
        with httpx.Client(timeout=30.0) as client:
            # 1. Create PUBLIC repository (or reuse if already exists)
            r_check = client.get(f"https://api.github.com/repos/{self.owner}/{final_repo}", headers=headers)
            if r_check.status_code == 404:
                r_create = client.post(
                    "https://api.github.com/user/repos",
                    headers=headers,
                    json={
                        "name": final_repo,
                        "description": final_desc,
                        "homepage": live_url,
                        "private": False,
                        "auto_init": True,
                    },
                )
                if r_create.status_code not in (200, 201):
                    return {"ok": False, "error": f"Repo create failed ({r_create.status_code}): {r_create.text[:200]}"}
                time.sleep(1.2)  # let GitHub initialize default main branch
            else:
                # Ensure public + homepage + description updated
                client.patch(
                    f"https://api.github.com/repos/{self.owner}/{final_repo}",
                    headers=headers,
                    json={"private": False, "description": final_desc, "homepage": live_url},
                )

            # 2. Upload index.html, .nojekyll, README.md, and any referenced theme assets
            self._put_file(client, headers, final_repo, "index.html", html_content.encode("utf-8"), f"feat: publish responsive {niche} website for {bname}")
            self._put_file(client, headers, final_repo, "README.md", readme_md.encode("utf-8"), "docs: add portfolio README with live preview link")
            self._put_file(client, headers, final_repo, ".nojekyll", b"", "chore: disable jekyll for clean static hosting")

            for asset_file in referenced_assets:
                local_path = SCROLLY_ASSETS_DIR / asset_file
                if not local_path.exists():
                    local_path = THEMES_ASSETS_DIR / asset_file
                if local_path.exists() and local_path.is_file():
                    self._put_file(
                        client,
                        headers,
                        final_repo,
                        f"assets/{asset_file}",
                        local_path.read_bytes(),
                        f"assets: add bespoke theme image {asset_file}",
                    )

            # 3. Set GitHub Topics for stronger profile discoverability
            clean_topics = topics or ["html5", "tailwindcss", "responsive-website", "frontend", "web-design", niche]
            client.put(
                f"https://api.github.com/repos/{self.owner}/{final_repo}/topics",
                headers=headers,
                json={"names": [re.sub(r"[^a-z0-9\-]", "", t.lower()) for t in clean_topics if t][:8]},
            )

            # 4. Enable GitHub Pages from main branch root (/)
            r_pages = client.get(f"https://api.github.com/repos/{self.owner}/{final_repo}/pages", headers=headers)
            if r_pages.status_code == 404:
                client.post(
                    f"https://api.github.com/repos/{self.owner}/{final_repo}/pages",
                    headers=headers,
                    json={"source": {"branch": "main", "path": "/"}},
                )

        return {
            "ok": True,
            "repo_name": final_repo,
            "repo_url": repo_url,
            "live_url": live_url,
            "niche": niche,
            "assets_uploaded": len(referenced_assets),
        }


github_publisher = GitHubPortfolioPublisher()
