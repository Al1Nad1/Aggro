import time
from typing import Dict, Any, List, Optional
import aiohttp
from d2_tb.config import Config, logger

STRATZ_BRACKET_MAP: Dict[str, str] = {
    "herald": "HERALD",
    "guardian": "GUARDIAN",
    "crusader": "CRUSADER",
    "archon": "ARCHON",
    "legend": "LEGEND",
    "ancient": "ANCIENT",
    "divine": "DIVINE",
    "immortal": "IMMORTAL",
}


class StratzClient:
    """Official STRATZ GraphQL client for exact per-rank x per-position (Pos 1-5) hero meta."""

    ENDPOINT = "https://api.stratz.com/graphql"
    CACHE_TTL = 1800  # 30 minutes

    def __init__(self, token: Optional[str] = None):
        self.token = (token if token is not None else Config.STRATZ_API_TOKEN) or ""
        self._session: Optional[aiohttp.ClientSession] = None
        self._cache: Dict[str, tuple[float, Dict[int, List[Dict[str, Any]]]]] = {}
        self._constants_cache: Optional[tuple[float, Dict[str, Any]]] = None

    @property
    def enabled(self) -> bool:
        return bool(self.token)

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(ssl=False, limit=10)
            headers = {
                "Authorization": f"Bearer {self.token}",
                "User-Agent": "STRATZ_API",
                "Content-Type": "application/json",
            }
            self._session = aiohttp.ClientSession(connector=connector, headers=headers)
        return self._session

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def get_rank_position_meta(self, rank_key: str) -> Optional[Dict[int, List[Dict[str, Any]]]]:
        """
        Fetches exact last-7-days win/pick counts for all 5 positions (1..5)
        for a given rank bracket in a single GraphQL request.
        Returns {1: [...], 2: [...], 3: [...], 4: [...], 5: [...]} or None on failure.
        """
        if not self.enabled:
            return None
        bracket_enum = STRATZ_BRACKET_MAP.get(rank_key)
        if not bracket_enum:
            return None

        now = time.time()
        cached = self._cache.get(rank_key)
        if cached and (now - cached[0]) < self.CACHE_TTL:
            return cached[1]

        query = f"""
        {{
          heroStats {{
            p1: winWeek(take: 1, bracketIds: [{bracket_enum}], positionIds: [POSITION_1], gameModeIds: [ALL_PICK_RANKED]) {{ heroId matchCount winCount }}
            p2: winWeek(take: 1, bracketIds: [{bracket_enum}], positionIds: [POSITION_2], gameModeIds: [ALL_PICK_RANKED]) {{ heroId matchCount winCount }}
            p3: winWeek(take: 1, bracketIds: [{bracket_enum}], positionIds: [POSITION_3], gameModeIds: [ALL_PICK_RANKED]) {{ heroId matchCount winCount }}
            p4: winWeek(take: 1, bracketIds: [{bracket_enum}], positionIds: [POSITION_4], gameModeIds: [ALL_PICK_RANKED]) {{ heroId matchCount winCount }}
            p5: winWeek(take: 1, bracketIds: [{bracket_enum}], positionIds: [POSITION_5], gameModeIds: [ALL_PICK_RANKED]) {{ heroId matchCount winCount }}
          }}
        }}
        """

        try:
            session = await self._get_session()
            timeout = aiohttp.ClientTimeout(total=20)
            async with session.post(self.ENDPOINT, json={"query": query}, timeout=timeout) as resp:
                if resp.status != 200:
                    logger.warning(f"STRATZ GraphQL returned HTTP {resp.status} for {rank_key}")
                    return None
                payload = await resp.json()
                if payload.get("errors"):
                    logger.warning(f"STRATZ GraphQL errors for {rank_key}: {payload['errors']}")
                    return None
                hs = (payload.get("data") or {}).get("heroStats") or {}
                result: Dict[int, List[Dict[str, Any]]] = {
                    1: hs.get("p1") or [],
                    2: hs.get("p2") or [],
                    3: hs.get("p3") or [],
                    4: hs.get("p4") or [],
                    5: hs.get("p5") or [],
                }
                if any(result.values()):
                    self._cache[rank_key] = (now, result)
                    return result
        except Exception as e:
            logger.warning(f"STRATZ request error ({rank_key}): {e}")
        return None

    async def get_build_constants(self) -> Optional[Dict[str, Any]]:
        """Fetches STRATZ hero abilities, talent trees, ability names, and item metadata in 1 request."""
        if not self.enabled:
            return None
        now = time.time()
        if self._constants_cache and (now - self._constants_cache[0]) < 3600 * 6:
            return self._constants_cache[1]

        query = """
        {
          constants {
            gameVersions { id name asOfDateTime }
            heroes {
              id displayName shortName
              stats { primaryAttribute attackType }
              abilities { slot abilityId ability { id name isTalent language { displayName } } }
              talents { slot abilityId }
            }
            abilities { id name isTalent language { displayName } }
            items { id name displayName shortName stat { cost isRecipe } }
          }
        }
        """
        try:
            session = await self._get_session()
            timeout = aiohttp.ClientTimeout(total=25)
            async with session.post(self.ENDPOINT, json={"query": query}, timeout=timeout) as resp:
                if resp.status != 200:
                    logger.warning(f"STRATZ constants returned HTTP {resp.status}")
                    return None
                payload = await resp.json()
                c = (payload.get("data") or {}).get("constants") or {}
                if c.get("heroes"):
                    vers = sorted(c.get("gameVersions") or [], key=lambda x: int(x.get("id") or 0), reverse=True)
                    latest_patch = vers[0].get("name") if vers else ""
                    parsed = {
                        "patch": latest_patch,
                        "heroes": {int(h["id"]): h for h in c.get("heroes") or []},
                        "abilities": {int(a["id"]): a for a in c.get("abilities") or []},
                        "items": {int(i["id"]): i for i in c.get("items") or []},
                    }
                    self._constants_cache = (now, parsed)
                    return parsed
        except Exception as e:
            logger.warning(f"STRATZ constants request error: {e}")
        return None

    async def get_hero_builds_batch(
        self,
        pairs: List[tuple[int, int]],
        bracket_basic: str = "DIVINE_IMMORTAL",
        chunk_size: int = 6,
    ) -> Dict[tuple[int, int], Dict[str, Any]]:
        """
        Fetches skill build (abilityMinLevel, abilityMaxLevel), talents, and item builds
        (starting, boots, full) for a list of (hero_id, pos) pairs using batched GraphQL aliases.
        """
        if not self.enabled or not pairs:
            return {}

        import asyncio

        results: Dict[tuple[int, int], Dict[str, Any]] = {}
        sem = asyncio.Semaphore(4)
        chunks = [pairs[i : i + chunk_size] for i in range(0, len(pairs), chunk_size)]

        async def _fetch_chunk(chunk: List[tuple[int, int]]) -> None:
            parts: List[str] = []
            for idx, (hid, pos) in enumerate(chunk):
                pos_enum = f"POSITION_{pos}"
                b_arg = f"bracketBasicIds: [{bracket_basic}], " if bracket_basic != "ALL" else ""
                parts.append(
                    f"h{idx}_min: abilityMinLevel(heroId: {hid}, {b_arg}positionIds: [{pos_enum}]) {{ abilityId level matchCount winCount }}\n"
                    f"h{idx}_max: abilityMaxLevel(heroId: {hid}, {b_arg}positionIds: [{pos_enum}]) {{ abilityId level matchCount winCount }}\n"
                    f"h{idx}_tal: talent(heroId: {hid}, {b_arg}positionIds: [{pos_enum}]) {{ abilityId matchCount winCount }}\n"
                    f"h{idx}_start: itemStartingPurchase(heroId: {hid}, {b_arg}positionIds: [{pos_enum}]) {{ itemId instance matchCount winCount }}\n"
                    f"h{idx}_boots: itemBootPurchase(heroId: {hid}, {b_arg}positionIds: [{pos_enum}]) {{ itemId time matchCount winCount }}\n"
                    f"h{idx}_full: itemFullPurchase(heroId: {hid}, {b_arg}positionIds: [{pos_enum}], matchLimit: 0) {{ itemId time matchCount winCount }}"
                )
            query = "{\n  heroStats {\n" + "\n".join(parts) + "\n  }\n}"

            async with sem:
                for attempt in range(2):
                    try:
                        session = await self._get_session()
                        timeout = aiohttp.ClientTimeout(total=30)
                        async with session.post(self.ENDPOINT, json={"query": query}, timeout=timeout) as resp:
                            if resp.status == 429 and attempt == 0:
                                await asyncio.sleep(1.5)
                                continue
                            if resp.status != 200:
                                logger.warning(f"STRATZ builds batch HTTP {resp.status}")
                                return
                            payload = await resp.json()
                            hs = (payload.get("data") or {}).get("heroStats") or {}
                            for idx, (hid, pos) in enumerate(chunk):
                                results[(hid, pos)] = {
                                    "minLvl": hs.get(f"h{idx}_min") or [],
                                    "maxLvl": hs.get(f"h{idx}_max") or [],
                                    "tal": hs.get(f"h{idx}_tal") or [],
                                    "start": hs.get(f"h{idx}_start") or [],
                                    "boots": hs.get(f"h{idx}_boots") or [],
                                    "full": hs.get(f"h{idx}_full") or [],
                                }
                            return
                    except Exception as e:
                        logger.warning(f"STRATZ builds batch error (attempt {attempt+1}): {e}")
                        await asyncio.sleep(0.5)

        await asyncio.gather(*(_fetch_chunk(c) for c in chunks))
        return results

    async def get_live_pro_matches(self) -> List[Dict[str, Any]]:
        """Fetches currently live pro league matches from STRATZ GraphQL."""
        if not self.enabled:
            return []
        query = """
        {
          live {
            matches(request: { isLeague: true, take: 15 }) {
              matchId leagueId gameTime
              radiantTeamId direTeamId
              radiantTeam { name logo }
              direTeam { name logo }
              league { displayName }
            }
          }
        }
        """
        try:
            session = await self._get_session()
            timeout = aiohttp.ClientTimeout(total=15)
            async with session.post(self.ENDPOINT, json={"query": query}, timeout=timeout) as resp:
                if resp.status != 200:
                    return []
                payload = await resp.json()
                raw = ((payload.get("data") or {}).get("live") or {}).get("matches") or []
                out = []
                for m in raw:
                    rt = m.get("radiantTeam") or {}
                    dt = m.get("direTeam") or {}
                    if not (rt.get("name") or dt.get("name")):
                        continue
                    out.append({
                        "match_id": m.get("matchId"),
                        "league_id": m.get("leagueId") or 0,
                        "league_name": ((m.get("league") or {}).get("displayName") or "Pro League").strip(),
                        "radiant_name": rt.get("name") or "Radiant",
                        "dire_name": dt.get("name") or "Dire",
                        "radiant_logo": rt.get("logo") or "",
                        "dire_logo": dt.get("logo") or "",
                        "status": "live",
                        "source": "STRATZ",
                    })
                return out
        except Exception as e:
            logger.warning(f"STRATZ live matches error: {e}")
            return []
