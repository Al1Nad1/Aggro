import re
import time
from html import unescape
from typing import List, Dict
import aiohttp
from d2_tb.config import logger


class LiquipediaClient:
    """Fetches active/upcoming/recent Tier 1 tournaments from Liquipedia MediaWiki API."""

    API_URL = "https://liquipedia.net/dota2/api.php"
    CACHE_TTL_SECONDS = 1800

    def __init__(self):
        self.headers = {
            "User-Agent": "D2-TB-TelegramBot/2.0 (https://github.com/Al1Nad1/dota2-telegram-bot)",
            "Accept-Encoding": "gzip",
        }
        self._cache: List[Dict[str, str]] = []
        self._cache_time: float = 0.0

    async def get_tier1_tournaments(self, force_refresh: bool = False) -> List[Dict[str, str]]:
        """Returns Tier 1 tournament dicts: {'name': ..., 'title': ..., 'href': ...}."""
        now = time.time()
        if not force_refresh and self._cache and (now - self._cache_time) < self.CACHE_TTL_SECONDS:
            return self._cache

        tournaments = await self._fetch_from_page("Portal:Tournaments")
        if not tournaments:
            tournaments = await self._fetch_from_page("Tier_1_Tournaments")

        if tournaments:
            self._cache = tournaments
            self._cache_time = now
        return self._cache

    async def _fetch_from_page(self, page: str) -> List[Dict[str, str]]:
        params = {
            "action": "parse",
            "page": page,
            "format": "json",
            "prop": "text",
        }
        try:
            timeout = aiohttp.ClientTimeout(total=25)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    self.API_URL, params=params, headers=self.headers, ssl=False
                ) as resp:
                    if resp.status != 200:
                        logger.warning(f"Liquipedia API returned {resp.status} for {page}")
                        return []
                    payload = await resp.json()
                    html = payload.get("parse", {}).get("text", {}).get("*", "")
                    if not html:
                        return []
                    return self._parse_tournaments_html(html, page)
        except Exception as e:
            logger.warning(f"Liquipedia fetch failed for {page}: {e}")
            return []

    def _parse_tournaments_html(self, html: str, page: str) -> List[Dict[str, str]]:
        results: List[Dict[str, str]] = []
        seen = set()

        portal_pattern = re.compile(
            r'<a[^>]+title="Tier 1 Tournaments"[^>]*>Tier 1</a>\s*</td>\s*'
            r'<td[^>]+data-sort-value="([^"]+)"[^>]*>.*?'
            r'<a[^>]+href="/dota2/([^"#]+)"[^>]*title="([^"]+)"',
            re.DOTALL | re.IGNORECASE,
        )
        for sort_val, href, title in portal_pattern.findall(html):
            name = unescape(sort_val or title).strip()
            if not name:
                continue
            key = name.lower()
            if key not in seen:
                seen.add(key)
                results.append({"name": name, "title": unescape(title).strip(), "href": href})

        if not results:
            t1_pattern = re.compile(
                r'<div[^>]*class="[^"]*(?:Tournament|gridCell)[^"]*"[^>]*>.*?'
                r'<a[^>]+href="/dota2/([^"#]+)"[^>]*title="([^"]+)"[^>]*>([^<]+)</a>',
                re.DOTALL | re.IGNORECASE,
            )
            for href, title, text in t1_pattern.findall(html):
                name = unescape(text).strip()
                if not name or len(name) < 3:
                    continue
                if any(skip in href for skip in ("File:", "Category:", "Template:", "Liquipedia:", "Portal:")):
                    continue
                key = name.lower()
                if key not in seen:
                    seen.add(key)
                    results.append({"name": name, "title": unescape(title).strip(), "href": href})

        logger.info(f"Liquipedia ({page}): parsed {len(results)} Tier 1 tournament entries")
        return results[:50]

    async def get_live_and_upcoming_matches(self) -> List[Dict[str, object]]:
        """Parses live and upcoming pro matches (team names, dark-mode logos, tournament) from Liquipedia:Matches."""
        params = {
            "action": "parse",
            "page": "Liquipedia:Matches",
            "format": "json",
            "prop": "text",
        }
        try:
            timeout = aiohttp.ClientTimeout(total=25)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    self.API_URL, params=params, headers=self.headers, ssl=False
                ) as resp:
                    if resp.status != 200:
                        return []
                    payload = await resp.json()
                    raw = unescape(payload.get("parse", {}).get("text", {}).get("*", ""))
                    if not raw:
                        return []
        except Exception as e:
            logger.warning(f"Liquipedia Matches fetch failed: {e}")
            return []

        now = int(time.time())
        cards = re.split(r'class="match-ticker-card__header"', raw)[1:]
        out: List[Dict[str, object]] = []
        seen = set()
        for blk in cards[:90]:
            names = [
                re.sub(r"<[^>]+>", "", m).strip()
                for m in re.findall(r'class="team-name"[^>]*>(.*?)</div>', blk, re.S)
            ]
            if len(names) < 2 or (names[0] == "TBD" and names[1] == "TBD"):
                continue
            opps_html = blk.split("match-ticker-card-tournament")[0]
            opp_chunks = re.split(r'class="block-team"', opps_html)[1:3]
            logos = []
            for ch in opp_chunks:
                dm = re.search(r'darkmode[^>]*>.*?<img[^>]+src="([^"]+)"', ch, re.S)
                im = dm or re.search(r'<img[^>]+src="([^"]+)"', ch, re.S)
                u = im.group(1) if im else ""
                if u.startswith("/"):
                    u = "https://liquipedia.net" + u
                logos.append(u)

            ts_m = re.search(r'data-timestamp="(\d+)"', blk)
            ts = int(ts_m.group(1)) if ts_m else 0
            t_m = re.search(r'class="match-ticker-card-tournament"[^>]*>.*?title="([^"]+)"', blk, re.S)
            tour = t_m.group(1).split("#")[0].replace("_", " ").replace("/", " ") if t_m else "Pro Tournament"
            is_finished = "data-finished" in blk or (ts > 0 and ts < now - 14400)
            if is_finished:
                continue
            status = "live" if (ts > 0 and ts <= now + 300) else "upcoming"
            dedup = (status, names[0].lower(), names[1].lower(), tour.lower())
            if dedup in seen:
                continue
            seen.add(dedup)
            out.append({
                "match_id": None,
                "league_id": 0,
                "league_name": tour.strip(),
                "tier1": False,
                "radiant_name": names[0],
                "dire_name": names[1],
                "radiant_logo": logos[0] if len(logos) > 0 else "",
                "dire_logo": logos[1] if len(logos) > 1 else "",
                "status": status,
                "start_time": ts,
                "source": "Liquipedia",
            })
        logger.info(f"Liquipedia (Matches): parsed {len(out)} live/upcoming pro matches")
        return out[:24]
