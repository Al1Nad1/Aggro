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
