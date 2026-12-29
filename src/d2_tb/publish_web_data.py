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
from d2_tb.rendering.hero_builds import analyze_hero_build

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DOCS_DATA_DIR = PROJECT_ROOT / "docs" / "data"
CDN_BASE = "https://cdn.cloudflare.steamstatic.com/apps/dota2/images"


def _fetch_item_constants() -> tuple[Dict[str, str], Dict[str, List[str]]]:
    """Fetches item ID -> key mapping and item key -> recipe components from OpenDota."""
    id_to_key: Dict[str, str] = {}
    key_to_components: Dict[str, List[str]] = {}
    try:
        r = requests.get("https://api.opendota.com/api/constants/items", timeout=20, verify=False)
        if r.status_code == 200:
            for key, data in r.json().items():
                if data and "id" in data:
                    id_to_key[str(data["id"])] = key
                    comps = data.get("components")
                    if isinstance(comps, list) and comps:
                        key_to_components[key] = [str(c) for c in comps if c]
    except Exception as e:
        logger.warning(f"[WebData] Failed to fetch item constants: {e}")
    return id_to_key, key_to_components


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
        team_map: Dict[int, Dict[str, str]] = {
            int(t["team_id"]): {
                "name": t.get("name") or t.get("tag") or "",
                "logo": t.get("logo_url") or "",
            }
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
        items_dict, item_components = _fetch_item_constants()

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

        # 2. Recent & Past Tier 1 Tournaments + Real Played Matches via /leagues/{id}/matches
        T1_BRANDS = (
            "dreamleague", "blast slam", "pgl wallachia", "esl one",
            "the international", "riyadh", "esports world cup", "fissure",
            "clavision", "betboom dacha",
        )
        SKIP_WORDS = ("qualifier", "qualifiers", "open ", "closed ", "division 2", "regional")
        lp_names = {(x.get("name") or "").lower() for x in (t1_tournaments or [])}

        candidate_leagues = []
        for lid, lg in (leagues or {}).items():
            if lid > 50000 or lid < 15000:
                continue
            lname = (lg.get("name") or "").strip()
            low = lname.lower()
            if not lname or any(sw in low for sw in SKIP_WORDS):
                continue
            is_brand = any(b in low for b in T1_BRANDS)
            is_lp = any(lp and (lp in low or low in lp) for lp in lp_names)
            is_prem = (lg.get("tier") or "").lower() == "premium"
            if is_brand or is_lp or is_prem:
                candidate_leagues.append((lid, lname))

        # Check top 12 highest-ID (most recent) Tier 1 leagues in parallel
        candidate_leagues.sort(key=lambda x: x[0], reverse=True)
        top_candidates = candidate_leagues[:12]
        league_results = await asyncio.gather(
            *(od._get_json(f"/leagues/{lid}/matches", timeout_sec=25) for lid, _ in top_candidates)
        )

        def _pack_match(m: Dict[str, Any], league_name: str, league_id: int, is_t1: bool) -> Dict[str, Any]:
            rtid = m.get("radiant_team_id")
            dtid = m.get("dire_team_id")
            rt_info = team_map.get(int(rtid), {}) if rtid else {}
            dt_info = team_map.get(int(dtid), {}) if dtid else {}
            return {
                "match_id": m.get("match_id"),
                "league_id": league_id,
                "league_name": league_name,
                "tier1": is_t1,
                "radiant_name": m.get("radiant_name") or rt_info.get("name") or "Radiant",
                "dire_name": m.get("dire_name") or dt_info.get("name") or "Dire",
                "radiant_logo": rt_info.get("logo") or "",
                "dire_logo": dt_info.get("logo") or "",
                "radiant_score": m.get("radiant_score", 0),
                "dire_score": m.get("dire_score", 0),
                "radiant_win": bool(m.get("radiant_win")),
                "duration": m.get("duration", 0),
                "start_time": m.get("start_time", 0),
            }

        tournament_groups = []
        all_t1_matches: List[Dict[str, Any]] = []
        seen_mids = set()

        for (lid, lname), raw_ms in zip(top_candidates, league_results):
            if not isinstance(raw_ms, list) or not raw_ms:
                continue
            valid = [m for m in raw_ms if m.get("match_id") and (m.get("duration") or 0) >= 600]
            if not valid:
                continue
            valid.sort(key=lambda x: x.get("start_time") or 0, reverse=True)
            latest_ts = valid[0].get("start_time") or 0
            packed = []
            for m in valid[:16]:
                mid = m["match_id"]
                if mid not in seen_mids:
                    seen_mids.add(mid)
                    packed.append(_pack_match(m, lname, lid, True))
            if packed:
                tournament_groups.append({
                    "league_id": lid,
                    "name": lname,
                    "match_count": len(valid),
                    "latest_start_time": latest_ts,
                    "matches": packed,
                })

        # Sort played Tier 1 tournaments by most recent match first
        tournament_groups.sort(key=lambda g: g["latest_start_time"], reverse=True)
        tournament_groups = tournament_groups[:8]
        for grp in tournament_groups:
            all_t1_matches.extend(grp["matches"])

        # Also add latest live proMatches (including any brand-new games)
        recent_live = []
        for m in (pro_matches or [])[:25]:
            mid = m.get("match_id")
            if mid and mid not in seen_mids and m.get("radiant_name") and m.get("dire_name"):
                seen_mids.add(mid)
                recent_live.append(_pack_match(m, m.get("league_name") or "Pro League", int(m.get("leagueid") or 0), False))
                if len(recent_live) >= 12:
                    break

        all_t1_matches.sort(key=lambda x: x.get("start_time") or 0, reverse=True)

        pro_payload = {
            "updated_at": int(time.time()),
            "tournaments": [
                {
                    "league_id": g["league_id"],
                    "name": g["name"],
                    "match_count": g["match_count"],
                    "latest_start_time": g["latest_start_time"],
                }
                for g in tournament_groups
            ],
            "upcoming": [{"name": x["name"], "href": x.get("href", "")} for x in (t1_tournaments or [])[:12]],
            "matches": all_t1_matches + recent_live,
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

        # 4. Deep Hero Builds (Levels, Talents, Items) for ALL meta heroes across all 9 ranks
        builds_count = 0
        if st.enabled:
            hero_pos_pairs: set[tuple[int, int]] = set()
            hero_stats_by_id = {int(h.get("id") or 0): h for h in (hero_stats or []) if h.get("id")}
            for rdata in ranks_out.values():
                for pcol in rdata.get("positions") or []:
                    pnum = int(pcol["pos"])
                    for h in pcol.get("heroes") or []:
                        if h.get("id"):
                            hero_pos_pairs.add((int(h["id"]), pnum))
                for mp in rdata.get("most_picked") or []:
                    hid = int(mp.get("id") or 0)
                    if hid and not any(x[0] == hid for x in hero_pos_pairs):
                        # Pick hero's most-played position from STRATZ Immortal/Divine or OpenDota fallback
                        best_p = None
                        for rk_try in ("immortal", "divine", "legend", "archon"):
                            sd = stratz_by_rank.get(rk_try)
                            if sd:
                                best_mc = 0
                                for pn in (1, 2, 3, 4, 5):
                                    for row in sd.get(pn) or []:
                                        if int(row.get("heroId") or 0) == hid and int(row.get("matchCount") or 0) > best_mc:
                                            best_mc = int(row.get("matchCount") or 0)
                                            best_p = pn
                                if best_p:
                                    break
                        if not best_p:
                            hrow = hero_stats_by_id.get(hid)
                            best_p = get_hero_positions(hrow)[0] if hrow else 1
                        hero_pos_pairs.add((hid, best_p))

            sorted_pairs = sorted(hero_pos_pairs)
            logger.info(f"[WebData] Fetching STRATZ Levels/Talents/Items for {len(sorted_pairs)} meta (hero, pos) builds...")
            build_consts, raw_div_imm = await asyncio.gather(
                st.get_build_constants(),
                st.get_hero_builds_batch(sorted_pairs, bracket_basic="DIVINE_IMMORTAL"),
            )

            if build_consts:
                # Fallback to ALL brackets for any niche (hero, pos) with sparse Divine/Immortal games
                low_sample_pairs = []
                for pair in sorted_pairs:
                    raw = raw_div_imm.get(pair) or {}
                    max_mc = max((int(r.get("matchCount") or 0) for r in (raw.get("minLvl") or [])), default=0)
                    if max_mc < 60:
                        low_sample_pairs.append(pair)

                raw_all = {}
                if low_sample_pairs:
                    logger.info(f"[WebData] Fetching ALL-bracket fallback for {len(low_sample_pairs)} niche builds...")
                    raw_all = await st.get_hero_builds_batch(low_sample_pairs, bracket_basic="ALL")

                builds_out: Dict[str, Any] = {}
                hero_positions_map: Dict[str, List[int]] = {}
                for hid, pos in sorted_pairs:
                    hconst = build_consts["heroes"].get(hid)
                    if not hconst:
                        continue
                    use_all = (hid, pos) in raw_all and bool(raw_all[(hid, pos)].get("minLvl"))
                    raw = raw_all[(hid, pos)] if use_all else (raw_div_imm.get((hid, pos)) or {})
                    blabel = "All Ranked (Patch Live)" if use_all else "Divine / Immortal"
                    analyzed = analyze_hero_build(
                        hero_const=hconst,
                        pos=pos,
                        raw_stats=raw,
                        ability_map=build_consts["abilities"],
                        stratz_items=build_consts["items"],
                        od_item_components=item_components,
                        bracket_label=blabel,
                    )
                    if analyzed["skills"]["abilities"] or analyzed["items"]["core"]:
                        builds_out[f"{hid}_{pos}"] = analyzed
                        hero_positions_map.setdefault(str(hid), []).append(pos)

                for hid_str in hero_positions_map:
                    hero_positions_map[hid_str].sort()

                builds_payload = {
                    "updated_at": int(time.time()),
                    "hero_positions": hero_positions_map,
                    "builds": builds_out,
                }
                (DOCS_DATA_DIR / "builds.json").write_text(
                    json.dumps(builds_payload, separators=(",", ":")), encoding="utf-8"
                )
                builds_count = len(builds_out)

        logger.info(
            f"[WebData] Published constants.json, pro_feed.json ({len(tournament_groups)} Tier 1 events, "
            f"{len(all_t1_matches) + len(recent_live)} matches), meta.json ({len(ranks_out)} ranks), "
            f"and builds.json ({builds_count} hero builds)."
        )
    finally:
        await od.close()
        await st.close()


def main() -> None:
    asyncio.run(build_web_data())


if __name__ == "__main__":
    main()
