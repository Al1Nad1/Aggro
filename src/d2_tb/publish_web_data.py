import asyncio
import json
import time
from pathlib import Path
from typing import Dict, Any, List
import requests
import urllib3
from d2_tb.config import Config, PROJECT_ROOT, logger
from d2_tb.clients.opendota import OpenDotaClient
from d2_tb.clients.stratz import StratzClient
from d2_tb.rendering.meta_roles import (
    POSITIONS_META,
    RANK_BRACKETS,
    ORDERED_PUB_RANKS,
    compute_meta_score,
    get_hero_positions,
)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DOCS_DATA_DIR = PROJECT_ROOT / "docs" / "data"
CDN_BASE = "https://cdn.cloudflare.steamstatic.com/apps/dota2/images"


def _fetch_item_constants() -> Dict[str, Any]:
    """Fetches item ID -> key mapping for browser icon rendering."""
    id_to_key: Dict[str, str] = {}
    try:
        r = requests.get("https://api.opendota.com/api/constants/items", timeout=20, verify=False)
        if r.status_code == 200:
            for key, data in r.json().items():
                if data and "id" in data:
                    id_to_key[str(data["id"])] = key
    except Exception as e:
        logger.warning(f"[WebData] Failed to fetch item constants: {e}")
    return id_to_key


async def build_web_data() -> None:
    DOCS_DATA_DIR.mkdir(parents=True, exist_ok=True)
    od = OpenDotaClient()
    st = StratzClient()

    try:
        logger.info("[WebData] Fetching OpenDota heroStats, proMatches, teams, leagues & Liquipedia Tier 1...")
        hero_stats, pro_matches, t1_tournaments, leagues, teams_raw = await asyncio.gather(
            od.get_hero_stats(force_refresh=True),
            od.get_recent_pro_matches(),
            od.liquipedia.get_tier1_tournaments(force_refresh=True),
            od.get_leagues(force_refresh=True),
            od._get_json("/teams", timeout_sec=30),
        )
        team_logos: Dict[int, str] = {
            int(t["team_id"]): (t.get("logo_url") or "")
            for t in (teams_raw or [])
            if isinstance(t, dict) and t.get("team_id")
        }

        # 1. Constants (heroes + items)
        heroes_dict: Dict[str, Dict[str, Any]] = {}
        for h in hero_stats or []:
            hid = int(h.get("id") or 0)
            short = (h.get("name") or "").replace("npc_dota_hero_", "")
            if hid and short:
                heroes_dict[str(hid)] = {
                    "id": hid,
                    "name": h.get("localized_name") or short.replace("_", " ").title(),
                    "short": short,
                    "img": f"{CDN_BASE}/dota_react/heroes/{short}.png",
                }
        items_dict = _fetch_item_constants()

        constants_payload = {
            "updated_at": int(time.time()),
            "cdn_item_base": f"{CDN_BASE}/dota_react/items",
            "default_player_id": Config.PLAYER_ID or "",
            "heroes": heroes_dict,
            "items": items_dict,
        }
        (DOCS_DATA_DIR / "constants.json").write_text(
            json.dumps(constants_payload, separators=(",", ":")), encoding="utf-8"
        )

        # 2. Tier 1 Pro Feed (falls back to recent proMatches if off-season has no Tier 1 games)
        def _pack_pro(m: Dict[str, Any], is_t1: bool) -> Dict[str, Any]:
            rtid = m.get("radiant_team_id")
            dtid = m.get("dire_team_id")
            return {
                "match_id": m.get("match_id"),
                "league_name": m.get("league_name") or "Pro League",
                "tier1": is_t1,
                "radiant_name": m.get("radiant_name") or "Radiant",
                "dire_name": m.get("dire_name") or "Dire",
                "radiant_logo": team_logos.get(int(rtid), "") if rtid else "",
                "dire_logo": team_logos.get(int(dtid), "") if dtid else "",
                "radiant_score": m.get("radiant_score", 0),
                "dire_score": m.get("dire_score", 0),
                "radiant_win": bool(m.get("radiant_win")),
                "duration": m.get("duration", 0),
                "start_time": m.get("start_time", 0),
                "series_type": m.get("series_type", 0),
            }

        t1_matches: List[Dict[str, Any]] = []
        seen_mids = set()
        for m in (pro_matches or [])[:80]:
            if await od.is_tier1_match(m):
                t1_matches.append(_pack_pro(m, True))
                seen_mids.add(m.get("match_id"))
                if len(t1_matches) >= 24:
                    break

        if len(t1_matches) < 12:
            for m in (pro_matches or [])[:40]:
                mid = m.get("match_id")
                if mid and mid not in seen_mids and m.get("radiant_name") and m.get("dire_name"):
                    t1_matches.append(_pack_pro(m, False))
                    seen_mids.add(mid)
                    if len(t1_matches) >= 18:
                        break

        pro_payload = {
            "updated_at": int(time.time()),
            "tournaments": [{"name": x["name"], "href": x.get("href", "")} for x in (t1_tournaments or [])[:20]],
            "matches": t1_matches,
        }
        (DOCS_DATA_DIR / "pro_feed.json").write_text(
            json.dumps(pro_payload, separators=(",", ":")), encoding="utf-8"
        )

        # 3. Per-Rank x Pos 1-5 Meta (STRATZ Exact Role-Queue + OpenDota fallback)
        stratz_by_rank: Dict[str, Any] = {}
        if st.enabled:
            logger.info("[WebData] Fetching STRATZ exact Role-Queue meta for all 8 ranks...")
            results = await asyncio.gather(
                *(st.get_rank_position_meta(rk) for rk in ORDERED_PUB_RANKS)
            )
            stratz_by_rank = dict(zip(ORDERED_PUB_RANKS, results))

        ranks_out: Dict[str, Any] = {}
        for rkey in ORDERED_PUB_RANKS + ["pro"]:
            rinfo = RANK_BRACKETS[rkey]
            st_data = stratz_by_rank.get(rkey)
            positions_out = []
            most_picked = []
            mvp = None

            if st_data and any(st_data.values()):
                source = "STRATZ Exact Role-Queue (Last 7 Days)"
                hero_totals: Dict[int, List[int]] = {}
                all_pos = []
                for pm in POSITIONS_META:
                    pos_num = pm["pos"]
                    rows = st_data.get(pos_num) or []
                    total_pos = sum(int(x.get("matchCount") or 0) for x in rows)
                    for x in rows:
                        hid = int(x.get("heroId") or 0)
                        if hid:
                            c = hero_totals.setdefault(hid, [0, 0])
                            c[0] += int(x.get("matchCount") or 0)
                            c[1] += int(x.get("winCount") or 0)
                    min_mc = max(200, int(total_pos * 0.01))
                    filt = [x for x in rows if int(x.get("matchCount") or 0) >= min_mc]
                    if len(filt) < 5:
                        filt = [x for x in rows if int(x.get("matchCount") or 0) >= 30]
                    entries = []
                    for x in filt:
                        hid = int(x.get("heroId") or 0)
                        mc = int(x.get("matchCount") or 0)
                        wc = int(x.get("winCount") or 0)
                        wr = round((wc / max(mc, 1)) * 100, 1)
                        pr = round((mc / max(total_pos / 2.0, 1.0)) * 100, 1)
                        hmeta = heroes_dict.get(str(hid), {})
                        entries.append({
                            "id": hid,
                            "name": hmeta.get("name", f"Hero {hid}"),
                            "img": hmeta.get("img", ""),
                            "picks": mc,
                            "pr": pr,
                            "wr": wr,
                            "score": round(compute_meta_score(wc, mc, total_pos), 3),
                        })
                    top5 = sorted(entries, key=lambda e: (e["score"], e["picks"]), reverse=True)[:5]
                    all_pos.extend(top5)
                    positions_out.append({**pm, "heroes": top5})

                for hid, (mc, wc) in sorted(hero_totals.items(), key=lambda kv: kv[1][0], reverse=True)[:5]:
                    hmeta = heroes_dict.get(str(hid), {})
                    most_picked.append({
                        "id": hid,
                        "name": hmeta.get("name", f"Hero {hid}"),
                        "img": hmeta.get("img", ""),
                        "picks": mc,
                        "wr": round((wc / max(mc, 1)) * 100, 1),
                    })
                mvp = max(all_pos, key=lambda x: (x["score"], x["picks"])) if all_pos else None
            else:
                source = "OpenDota Live Patch Statistics"
                pk, wk, mp = rinfo["pick_key"], rinfo["win_key"], rinfo["min_picks"]
                if rkey == "immortal" and not any(int(h.get("8_pick") or 0) >= 100 for h in (hero_stats or [])):
                    pk, wk = "7_pick", "7_win"
                elig = [h for h in (hero_stats or []) if int(h.get(pk) or 0) >= mp]
                if len(elig) < 25:
                    elig = [h for h in (hero_stats or []) if int(h.get(pk) or 0) > 0]
                total_od = sum(int(h.get(pk) or 0) for h in elig)

                def mk(h: Dict[str, Any]) -> Dict[str, Any]:
                    hid = int(h.get("id") or 0)
                    p = int(h.get(pk) or 0)
                    w = int(h.get(wk) or 0)
                    hmeta = heroes_dict.get(str(hid), {})
                    return {
                        "id": hid,
                        "name": h.get("localized_name") or hmeta.get("name", f"Hero {hid}"),
                        "img": hmeta.get("img", ""),
                        "picks": p,
                        "bans": int(h.get("pro_ban") or 0),
                        "wr": round((w / max(p, 1)) * 100, 1),
                        "score": round(compute_meta_score(w, p, total_od), 3),
                    }

                all_e = [mk(h) for h in elig]
                mvp = max(all_e, key=lambda x: (x["score"], x["picks"])) if all_e else None
                most_picked = sorted(all_e, key=lambda x: x["picks"], reverse=True)[:5]
                for pm in POSITIONS_META:
                    ph = [mk(h) for h in elig if get_hero_positions(h)[0] == pm["pos"]]
                    top5 = sorted(ph, key=lambda e: (e["score"], e["picks"]), reverse=True)[:5]
                    positions_out.append({**pm, "heroes": top5})

            ranks_out[rkey] = {
                "key": rkey,
                "name": rinfo["name"],
                "icon": rinfo["icon"],
                "accent": rinfo["accent"],
                "source": source,
                "mvp": mvp,
                "most_picked": most_picked,
                "positions": positions_out,
            }

        meta_payload = {
            "updated_at": int(time.time()),
            "order": ORDERED_PUB_RANKS + ["pro"],
            "ranks": ranks_out,
        }
        (DOCS_DATA_DIR / "meta.json").write_text(
            json.dumps(meta_payload, separators=(",", ":")), encoding="utf-8"
        )
        logger.info(f"[WebData] Published constants.json, pro_feed.json ({len(t1_matches)} matches), and meta.json ({len(ranks_out)} ranks).")
    finally:
        await od.close()
        await st.close()


def main() -> None:
    asyncio.run(build_web_data())


if __name__ == "__main__":
    main()
