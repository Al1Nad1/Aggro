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
from d2_tb.rendering.tournament_builder import build_tournament_detail, fetch_leagues_hero_stats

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
        logger.info("[WebData] Fetching OpenDota, STRATZ live & Liquipedia Tier 1...")
        hero_stats, pro_matches, t1_tournaments, lp_live_up, leagues, teams_raw, od_live, st_live = await asyncio.gather(
            od.get_hero_stats(force_refresh=True),
            od.get_recent_pro_matches(),
            od.liquipedia.get_tier1_tournaments(force_refresh=True),
            od.liquipedia.get_live_and_upcoming_matches(),
            od.get_leagues(force_refresh=True),
            od._get_json("/teams", timeout_sec=30),
            od._get_json("/live", timeout_sec=15),
            st.get_live_pro_matches() if st.enabled else asyncio.sleep(0, result=[]),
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
                    "raw_matches": valid,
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

        # Merge Live & Upcoming matches from OpenDota /live + STRATZ live + Liquipedia:Matches
        live_matches: List[Dict[str, Any]] = []
        upcoming_matches: List[Dict[str, Any]] = []
        seen_live_pairs = set()

        def _add_live(item: Dict[str, Any]) -> None:
            k = (
                (item.get("radiant_name") or "").lower(),
                (item.get("dire_name") or "").lower(),
            )
            if k in seen_live_pairs or (not k[0] and not k[1]):
                return
            seen_live_pairs.add(k)
            if item.get("status") == "live":
                live_matches.append(item)
            else:
                upcoming_matches.append(item)

        # 1. STRATZ live league matches
        for sm in (st_live or []):
            _add_live(sm)

        # 2. OpenDota /live league matches
        for om in (od_live or []):
            lid = int(om.get("league_id") or 0)
            rn = (om.get("team_name_radiant") or "").strip()
            dn = (om.get("team_name_dire") or "").strip()
            if lid > 0 and (rn or dn):
                rt = team_map.get(int(om.get("team_id_radiant") or 0), {})
                dt = team_map.get(int(om.get("team_id_dire") or 0), {})
                lg_name = ((leagues or {}).get(lid) or {}).get("name") or "Pro League"
                _add_live({
                    "match_id": om.get("match_id"),
                    "league_id": lid,
                    "league_name": lg_name,
                    "radiant_name": rn or rt.get("name") or "Radiant",
                    "dire_name": dn or dt.get("name") or "Dire",
                    "radiant_logo": rt.get("logo") or "",
                    "dire_logo": dt.get("logo") or "",
                    "status": "live",
                    "start_time": int(time.time()),
                    "source": "OpenDota",
                })

        # 3. Liquipedia live & upcoming pro schedule
        for lm in (lp_live_up or []):
            _add_live(lm)

        live_league_names = {(x.get("league_name") or "").lower() for x in live_matches}
        played_names = {g["name"].lower() for g in tournament_groups}
        upcoming_tournaments = [
            {
                "name": x["name"],
                "href": x.get("href", ""),
                "status": "live" if x["name"].lower() in live_league_names else "upcoming",
            }
            for x in (t1_tournaments or [])[:12]
            if x["name"].lower() not in played_names
        ]

        # Build complete Liquipedia-grade Tournament Details (Brackets, Group Standings, Series, Hero Stats)
        t1_league_ids = [g["league_id"] for g in tournament_groups]
        logger.info(f"[WebData] Fetching complete Tournament Hero Stats via OpenDota Explorer for {len(t1_league_ids)} Tier 1 events...")
        hero_stats_by_league = await asyncio.to_thread(fetch_leagues_hero_stats, t1_league_ids)

        tournaments_detail_map: Dict[str, Any] = {}
        tournament_summaries: List[Dict[str, Any]] = []
        for g in tournament_groups:
            lid = g["league_id"]
            is_live_ev = g["name"].lower() in live_league_names
            detail = build_tournament_detail(
                league_id=lid,
                league_name=g["name"],
                raw_matches=g.get("raw_matches") or [],
                team_map=team_map,
                heroes_dict=heroes_dict,
                raw_hero_rows=hero_stats_by_league.get(lid) or [],
                is_live=is_live_ev,
            )
            if detail:
                tournaments_detail_map[str(lid)] = detail
                tournament_summaries.append(detail["summary"])

        tournaments_payload = {
            "updated_at": int(time.time()),
            "order": [str(s["league_id"]) for s in tournament_summaries],
            "tournaments": tournaments_detail_map,
        }
        (DOCS_DATA_DIR / "tournaments.json").write_text(
            json.dumps(tournaments_payload, separators=(",", ":")), encoding="utf-8"
        )

        pro_payload = {
            "updated_at": int(time.time()),
            "sources": ["OpenDota", "STRATZ", "Liquipedia"],
            "tournaments": tournament_summaries,
            "upcoming": upcoming_tournaments,
            "live_matches": live_matches,
            "upcoming_matches": upcoming_matches,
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

        # 4. ALL 128 Heroes Multi-Role Explorer + Deep Builds (Levels, Talents, Items)
        # Combines live STRATZ Divine+Immortal pubs (this week) + OpenDota Pro Scene stats.
        builds_count = 0
        if st.enabled:
            hero_stats_by_id = {int(h.get("id") or 0): h for h in (hero_stats or []) if h.get("id")}
            build_consts = await st.get_build_constants()

            if build_consts:
                patch_name = build_consts.get("patch") or ""
                # Aggregate Divine + Immortal matches per (hero_id, pos) from STRATZ winWeek
                hi_pos_stats: Dict[int, Dict[int, List[int]]] = {}
                pos_totals_hi: Dict[int, int] = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
                for rk_hi in ("immortal", "divine"):
                    sd = stratz_by_rank.get(rk_hi)
                    if not sd:
                        continue
                    for pnum in (1, 2, 3, 4, 5):
                        for row in sd.get(pnum) or []:
                            hid = int(row.get("heroId") or 0)
                            mc = int(row.get("matchCount") or 0)
                            wc = int(row.get("winCount") or 0)
                            if hid and mc > 0:
                                cell = hi_pos_stats.setdefault(hid, {}).setdefault(pnum, [0, 0])
                                cell[0] += mc
                                cell[1] += wc
                                pos_totals_hi[pnum] += mc

                # Discover all viable roles for EVERY hero in Dota 2 (all 128 heroes)
                hero_pos_pairs: set[tuple[int, int]] = set()
                hero_roles_meta: Dict[int, List[Dict[str, Any]]] = {}

                def _tier_from_score(wr_val: float, picks_val: int, pro_picks: int) -> str:
                    # Balanced high-MMR + Pro viability tier
                    boost = min(1.5, pro_picks / 40.0) if pro_picks >= 10 else 0.0
                    eff = wr_val + boost
                    if eff >= 54.0 and picks_val >= 2500:
                        return "S+"
                    if eff >= 52.0 and picks_val >= 1200:
                        return "S"
                    if eff >= 50.0:
                        return "A"
                    if eff >= 47.5:
                        return "B"
                    return "C"

                for hid, hconst in sorted(build_consts["heroes"].items()):
                    od_h = hero_stats_by_id.get(hid) or {}
                    pro_p = int(od_h.get("pro_pick") or 0)
                    pmap = hi_pos_stats.get(hid) or {}
                    pos_list = sorted(
                        [(p, v[0], v[1]) for p, v in pmap.items() if v[0] > 0],
                        key=lambda x: x[1],
                        reverse=True,
                    )
                    tot_h = sum(x[1] for x in pos_list)
                    chosen_roles: List[Dict[str, Any]] = []
                    if pos_list:
                        for idx, (p, mc, wc) in enumerate(pos_list):
                            share = mc / max(tot_h, 1)
                            if idx == 0 or (share >= 0.12 and mc >= 400) or (mc >= 2500 and share >= 0.08):
                                wr = round((wc / max(mc, 1)) * 100.0, 1)
                                chosen_roles.append({
                                    "pos": p,
                                    "picks": mc,
                                    "wr": wr,
                                    "share": round(share * 100.0, 1),
                                    "tier": _tier_from_score(wr, mc, pro_p),
                                    "score": round(compute_meta_score(wc, mc, max(pos_totals_hi.get(p, 1), 1)), 3),
                                })
                                hero_pos_pairs.add((hid, p))
                    else:
                        fallback_p = get_hero_positions(od_h)[0] if od_h else 1
                        chosen_roles.append({
                            "pos": fallback_p, "picks": 0, "wr": 50.0, "share": 100.0, "tier": "B", "score": 50.0
                        })
                        hero_pos_pairs.add((hid, fallback_p))
                    hero_roles_meta[hid] = chosen_roles

                # Also ensure every (hero, pos) appearing in any rank's Top-5 meta is included
                for rdata in ranks_out.values():
                    for pcol in rdata.get("positions") or []:
                        pnum = int(pcol["pos"])
                        for h in pcol.get("heroes") or []:
                            hid = int(h.get("id") or 0)
                            if hid:
                                hero_pos_pairs.add((hid, pnum))

                sorted_pairs = sorted(hero_pos_pairs)
                logger.info(
                    f"[WebData] Fetching STRATZ Patch {patch_name} Levels/Talents/Items for "
                    f"{len(sorted_pairs)} (hero, pos) builds across {len(build_consts['heroes'])} heroes..."
                )
                raw_div_imm = await st.get_hero_builds_batch(sorted_pairs, bracket_basic="DIVINE_IMMORTAL")

                # Fallback to ALL brackets for any niche (hero, pos) with sparse Divine/Immortal games
                low_sample_pairs = []
                for pair in sorted_pairs:
                    raw = raw_div_imm.get(pair) or {}
                    max_mc = max((int(r.get("matchCount") or 0) for r in (raw.get("minLvl") or [])), default=0)
                    if max_mc < 60:
                        low_sample_pairs.append(pair)

                raw_all = {}
                if low_sample_pairs:
                    logger.info(f"[WebData] Fetching ALL-bracket fallback for {len(low_sample_pairs)} sparse builds...")
                    raw_all = await st.get_hero_builds_batch(low_sample_pairs, bracket_basic="ALL")

                builds_out: Dict[str, Any] = {}
                hero_positions_map: Dict[str, List[int]] = {}
                for hid, pos in sorted_pairs:
                    hconst = build_consts["heroes"].get(hid)
                    if not hconst:
                        continue
                    use_all = (hid, pos) in raw_all and bool(raw_all[(hid, pos)].get("minLvl"))
                    raw = raw_all[(hid, pos)] if use_all else (raw_div_imm.get((hid, pos)) or {})
                    blabel = f"Patch {patch_name} • All Ranked" if use_all else f"Patch {patch_name} • Divine & Immortal"
                    analyzed = analyze_hero_build(
                        hero_const=hconst,
                        pos=pos,
                        raw_stats=raw,
                        ability_map=build_consts["abilities"],
                        stratz_items=build_consts["items"],
                        od_item_components=item_components,
                        bracket_label=blabel,
                    )
                    # Attach high-MMR role stats + Pro stats directly onto the build
                    rm = next((r for r in hero_roles_meta.get(hid, []) if r["pos"] == pos), None)
                    if rm:
                        analyzed["role_wr"] = rm["wr"]
                        analyzed["role_picks"] = rm["picks"]
                        analyzed["role_share"] = rm["share"]
                        analyzed["tier"] = rm["tier"]
                    if analyzed["skills"]["abilities"] or analyzed["items"]["core"]:
                        builds_out[f"{hid}_{pos}"] = analyzed
                        hero_positions_map.setdefault(str(hid), []).append(pos)

                # Order each hero's positions by most-played first (matching hero_roles_meta order)
                for hid_str, plist in hero_positions_map.items():
                    order_map = {r["pos"]: i for i, r in enumerate(hero_roles_meta.get(int(hid_str), []))}
                    plist.sort(key=lambda p: order_map.get(p, 99 + p))

                # Build the complete 128-hero Explorer Index (High-MMR Pubs + Pro Scene)
                attr_norm = {"str": "str", "agi": "agi", "int": "int", "all": "uni"}
                heroes_index: List[Dict[str, Any]] = []
                for hid, hconst in build_consts["heroes"].items():
                    hmeta = heroes_dict.get(str(hid)) or {}
                    od_h = hero_stats_by_id.get(hid) or {}
                    roles = [r for r in hero_roles_meta.get(hid, []) if f"{hid}_{r['pos']}" in builds_out]
                    if not roles:
                        continue
                    tot_hi_picks = sum(r["picks"] for r in roles)
                    best_role = roles[0]
                    w_wr = (
                        round(sum(r["wr"] * r["picks"] for r in roles) / max(tot_hi_picks, 1), 1)
                        if tot_hi_picks > 0
                        else best_role["wr"]
                    )
                    pro_pick = int(od_h.get("pro_pick") or 0)
                    pro_win = int(od_h.get("pro_win") or 0)
                    pro_ban = int(od_h.get("pro_ban") or 0)
                    pro_wr = round((pro_win / pro_pick) * 100.0, 1) if pro_pick > 0 else 0.0
                    raw_attr = str((hconst.get("stats") or {}).get("primaryAttribute") or "all").lower()
                    raw_atk = str(od_h.get("attack_type") or (hconst.get("stats") or {}).get("attackType") or "Melee").lower()
                    atk_norm = "ranged" if "rang" in raw_atk else "melee"
                    heroes_index.append({
                        "id": hid,
                        "name": hmeta.get("name") or hconst.get("displayName") or f"Hero {hid}",
                        "img": hmeta.get("img") or f"{CDN_BASE}/dota_react/heroes/{hconst.get('shortName', '')}.png",
                        "attr": attr_norm.get(raw_attr, "uni"),
                        "atk": atk_norm,
                        "tier": best_role["tier"],
                        "wr": w_wr,
                        "picks": tot_hi_picks,
                        "score": max(r["score"] for r in roles),
                        "pro_pick": pro_pick,
                        "pro_ban": pro_ban,
                        "pro_wr": pro_wr,
                        "roles": roles,
                    })

                heroes_index.sort(key=lambda x: (x["score"], x["picks"]), reverse=True)

                builds_payload = {
                    "updated_at": int(time.time()),
                    "patch": patch_name,
                    "source": f"STRATZ Patch {patch_name} (Divine & Immortal, Last 7 Days) + OpenDota Pro",
                    "heroes_index": heroes_index,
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
            f"and builds.json ({builds_count} builds across {len(heroes_index) if st.enabled and build_consts else 0} heroes)."
        )
    finally:
        await od.close()
        await st.close()


def main() -> None:
    asyncio.run(build_web_data())


if __name__ == "__main__":
    main()
