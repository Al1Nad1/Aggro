"""Liquipedia-style tournament structure builder from OpenDota league matches & SQL explorer."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple
import requests
import urllib3
from d2_tb.config import logger

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

SERIES_TYPE_MAP = {0: "Bo1", 1: "Bo3", 2: "Bo5", 3: "Bo2"}

TOURNAMENT_LOGO_PATTERNS = [
    ("dreamleague", "dreamleague"),
    ("blast", "blast_slam"),
    ("1win", "1win"),
    ("fissure", "fissure"),
    ("pari universe", "fissure"),
    ("wallachia", "pgl_wallachia"),
    ("pgl", "pgl_wallachia"),
    ("the international", "ti"),
    ("esports world cup", "ewc"),
    ("esl one", "esl_one"),
    ("esl ", "esl_one"),
    ("clavision", "clavision"),
    ("dota pit", "clavision"),
    ("betboom", "betboom"),
    ("riyadh", "riyadh"),
]


def resolve_tournament_logo_slug(league_name: str) -> str:
    low = (league_name or "").lower()
    for needle, slug in TOURNAMENT_LOGO_PATTERNS:
        if needle in low:
            return slug
    return ""


def fetch_leagues_hero_stats(league_ids: List[int]) -> Dict[int, List[Dict[str, Any]]]:
    """Fetches complete pick/ban/win hero statistics for multiple leagues in one SQL query."""
    clean_ids = sorted({int(x) for x in league_ids if x and int(x) > 0})
    if not clean_ids:
        return {}
    id_csv = ",".join(str(x) for x in clean_ids)
    sql = (
        "SELECT m.leagueid, pb.hero_id, "
        "COUNT(*) FILTER (WHERE pb.is_pick = true) AS picks, "
        "COUNT(*) FILTER (WHERE pb.is_pick = false) AS bans, "
        "COUNT(*) FILTER (WHERE pb.is_pick = true AND "
        "((pb.team = 0 AND m.radiant_win = true) OR (pb.team = 1 AND m.radiant_win = false))) AS wins "
        "FROM picks_bans pb JOIN matches m ON pb.match_id = m.match_id "
        f"WHERE m.leagueid IN ({id_csv}) "
        "GROUP BY m.leagueid, pb.hero_id"
    )
    out: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    try:
        r = requests.get(
            "https://api.opendota.com/api/explorer",
            params={"sql": sql},
            timeout=30,
            verify=False,
        )
        if r.status_code == 200:
            rows = r.json().get("rows") or []
            for row in rows:
                lid = int(row.get("leagueid") or 0)
                hid = int(row.get("hero_id") or 0)
                if lid and hid:
                    out[lid].append({
                        "hero_id": hid,
                        "picks": int(row.get("picks") or 0),
                        "bans": int(row.get("bans") or 0),
                        "wins": int(row.get("wins") or 0),
                    })
    except Exception as e:
        logger.warning(f"[TournamentBuilder] OpenDota explorer hero stats fetch failed: {e}")
    return dict(out)


def _team_info(
    team_id: Any,
    fallback_name: Optional[str],
    team_map: Dict[int, Dict[str, str]],
    default_label: str,
) -> Dict[str, Any]:
    tid = int(team_id or 0)
    info = team_map.get(tid, {}) if tid else {}
    name = (fallback_name or info.get("name") or default_label).strip()
    logo = info.get("logo") or ""
    key = str(tid) if tid else name.lower()
    return {"id": tid, "key": key, "name": name, "logo": logo}


def _group_into_series(
    valid_matches: List[Dict[str, Any]],
    team_map: Dict[int, Dict[str, str]],
) -> List[Dict[str, Any]]:
    """Groups raw league matches into ordered series with exact team scores."""
    buckets: Dict[Any, List[Dict[str, Any]]] = defaultdict(list)
    for m in valid_matches:
        sid = int(m.get("series_id") or 0)
        if sid > 0:
            buckets[("s", sid)].append(m)
        else:
            rt = int(m.get("radiant_team_id") or 0) or (m.get("radiant_team_name") or m.get("radiant_name") or "r")
            dt = int(m.get("dire_team_id") or 0) or (m.get("dire_team_name") or m.get("dire_name") or "d")
            pair = tuple(sorted([str(rt), str(dt)]))
            day_bucket = int(m.get("start_time") or 0) // 21600
            buckets[("f", pair, day_bucket)].append(m)

    series_list: List[Dict[str, Any]] = []
    for key, ms in buckets.items():
        ms.sort(key=lambda x: int(x.get("start_time") or 0))
        first = ms[0]
        team_a = _team_info(
            first.get("radiant_team_id"),
            first.get("radiant_team_name") or first.get("radiant_name"),
            team_map,
            "Radiant",
        )
        team_b = _team_info(
            first.get("dire_team_id"),
            first.get("dire_team_name") or first.get("dire_name"),
            team_map,
            "Dire",
        )
        score_a = 0
        score_b = 0
        games: List[Dict[str, Any]] = []

        for g_idx, g in enumerate(ms, start=1):
            rad_info = _team_info(
                g.get("radiant_team_id"),
                g.get("radiant_team_name") or g.get("radiant_name"),
                team_map,
                "Radiant",
            )
            rad_is_a = rad_info["key"] == team_a["key"]
            rad_win = bool(g.get("radiant_win"))
            a_won_game = rad_win if rad_is_a else (not rad_win)
            if a_won_game:
                score_a += 1
            else:
                score_b += 1

            games.append({
                "num": g_idx,
                "match_id": int(g["match_id"]),
                "winner": "a" if a_won_game else "b",
                "rad_score": int(g.get("radiant_score") or 0),
                "dire_score": int(g.get("dire_score") or 0),
                "duration": int(g.get("duration") or 0),
                "start_time": int(g.get("start_time") or 0),
            })

        stype_raw = int(first.get("series_type") or 0)
        fmt = SERIES_TYPE_MAP.get(stype_raw, "Bo3")
        if max(score_a, score_b) >= 3:
            fmt = "Bo5"
        elif len(games) == 2 and score_a == 1 and score_b == 1:
            fmt = "Bo2"
        elif len(games) == 3 and fmt in ("Bo1", "Bo2"):
            fmt = "Bo3"

        winner = "a" if score_a > score_b else ("b" if score_b > score_a else "draw")
        series_list.append({
            "series_id": int(first.get("series_id") or games[0]["match_id"]),
            "format": fmt,
            "start_time": games[0]["start_time"],
            "end_time": games[-1]["start_time"],
            "team_a": team_a,
            "team_b": team_b,
            "score_a": score_a,
            "score_b": score_b,
            "winner": winner,
            "games": games,
        })

    series_list.sort(key=lambda s: (s["start_time"], s["series_id"]))
    return series_list


def _split_stages(series_list: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """Splits chronological series into (group_stage, playoffs_without_gf, grand_final)."""
    if not series_list:
        return [], [], None

    # 1. Identify Grand Final: latest Bo5 in final 3 series, else very latest series
    gf_idx = len(series_list) - 1
    for idx in range(len(series_list) - 1, max(-1, len(series_list) - 4), -1):
        if series_list[idx]["format"] == "Bo5":
            gf_idx = idx
            break
    grand_final = series_list[gf_idx]
    before_gf = series_list[:gf_idx]

    if not before_gf:
        return [], [], grand_final

    # 2. If there are Bo2 or Bo1 series, everything up to the last Bo2/Bo1 (+2h) is Group Stage
    gs_fmt_indices = [i for i, s in enumerate(before_gf) if s["format"] in ("Bo2", "Bo1") or s["winner"] == "draw"]
    split_idx = 0
    if gs_fmt_indices:
        last_gs_ts = before_gf[gs_fmt_indices[-1]]["start_time"]
        split_idx = 0
        for i, s in enumerate(before_gf):
            if s["start_time"] <= last_gs_ts + 7200:
                split_idx = i + 1

    group_part = before_gf[:split_idx]
    playoff_cand = before_gf[split_idx:]

    # 3. Handle multi-stage Bo3 tournaments (e.g., DreamLeague GS2 28 Bo3s + Playoffs,
    #    or PGL Wallachia Swiss Group Stage ~33 Bo3s + 8-team Double-Elim 13+1 Playoffs)
    if len(playoff_cand) > 15:
        # Look for a rest-day gap (>= 16 hours) separating Group Stage from Playoffs
        # Prefer the earliest gap inside the last 15 series (yielding 6..14 playoff series)
        # rather than a 1-day break before Finals Day.
        gap_candidates = []
        search_start = max(1, len(playoff_cand) - 15)
        for i in range(search_start, len(playoff_cand)):
            gap = playoff_cand[i]["start_time"] - playoff_cand[i - 1]["end_time"]
            if gap >= 16 * 3600:
                rem_len = len(playoff_cand) - i
                if 3 <= rem_len <= 14:
                    gap_candidates.append((i, rem_len, gap))

        best_gap_idx = None
        if gap_candidates:
            # Prefer a full playoff bracket (6..14 series) over a finals-only tail (3..5)
            full_gaps = [g for g in gap_candidates if g[1] >= 6]
            chosen = max(full_gaps, key=lambda x: x[2]) if full_gaps else max(gap_candidates, key=lambda x: x[2])
            best_gap_idx = chosen[0]

        if best_gap_idx is not None:
            group_part = group_part + playoff_cand[:best_gap_idx]
            playoff_cand = playoff_cand[best_gap_idx:]
        else:
            tail3_teams = {s["team_a"]["key"] for s in playoff_cand[-3:]} | {s["team_b"]["key"] for s in playoff_cand[-3:]}
            if len(tail3_teams) <= 4:
                cut = len(playoff_cand) - 3
            else:
                cut = max(0, len(playoff_cand) - 13)
            group_part = group_part + playoff_cand[:cut]
            playoff_cand = playoff_cand[cut:]

    # If a tournament had NO group stage detected and <= 15 series total, keep all as playoffs
    return group_part, playoff_cand, grand_final


def _build_bracket(
    playoffs: List[Dict[str, Any]],
    grand_final: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Reconstructs Upper Bracket rounds, Lower Bracket rounds, and Grand Final."""
    losses: Dict[str, int] = defaultdict(int)
    ub_wins: Dict[str, int] = defaultdict(int)
    lb_played: Dict[str, int] = defaultdict(int)

    ub_by_round: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    lb_by_round: Dict[int, List[Dict[str, Any]]] = defaultdict(list)

    for s in playoffs:
        ka, kb = s["team_a"]["key"], s["team_b"]["key"]
        is_lower = (losses[ka] > 0) or (losses[kb] > 0)
        if not is_lower:
            r_idx = max(ub_wins[ka], ub_wins[kb])
            ub_by_round[r_idx].append(s)
            if s["winner"] == "a":
                ub_wins[ka] += 1
                losses[kb] += 1
            elif s["winner"] == "b":
                ub_wins[kb] += 1
                losses[ka] += 1
        else:
            r_idx = max(lb_played[ka], lb_played[kb])
            lb_by_round[r_idx].append(s)
            lb_played[ka] += 1
            lb_played[kb] += 1
            if s["winner"] == "a":
                losses[kb] += 1
            elif s["winner"] == "b":
                losses[ka] += 1

    def _name_ub_rounds(round_map: Dict[int, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        keys = sorted(round_map.keys())
        n = len(keys)
        rounds = []
        for idx, k in enumerate(keys):
            rem = n - 1 - idx
            if rem == 0:
                title = "Upper Bracket Final" if lb_by_round else "Semifinals"
                if len(round_map[k]) == 1 and not lb_by_round:
                    title = "Playoff Final"
            elif rem == 1:
                title = "Upper Semifinals" if lb_by_round else "Semifinals"
            elif rem == 2:
                title = "Upper Quarterfinals" if lb_by_round else "Quarterfinals"
            else:
                title = f"Upper Round {idx + 1}"
            rounds.append({"title": title, "series": round_map[k]})
        return rounds

    def _name_lb_rounds(round_map: Dict[int, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        if not round_map:
            return []
        keys = sorted(round_map.keys())
        # Ensure the final Lower Bracket match sits cleanly in its own 1-match "Lower Bracket Final" column
        last_k = keys[-1]
        if len(round_map[last_k]) > 1:
            round_map[last_k].sort(key=lambda s: s["start_time"])
            lb_final = round_map[last_k].pop()
            round_map[last_k + 1] = [lb_final]
            keys = sorted(round_map.keys())
        n = len(keys)
        rounds = []
        for idx, k in enumerate(keys):
            rem = n - 1 - idx
            if rem == 0:
                title = "Lower Bracket Final"
            elif rem == 1:
                title = "Lower Semifinal" if len(round_map[k]) == 1 else "Lower Semifinals"
            elif rem == 2:
                title = "Lower Quarterfinals"
            else:
                title = f"Lower Round {idx + 1}"
            rounds.append({"title": title, "series": round_map[k]})
        return rounds

    return {
        "upper_rounds": _name_ub_rounds(ub_by_round),
        "lower_rounds": _name_lb_rounds(lb_by_round),
        "grand_final": grand_final,
    }


def _build_standings(series_pool: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Computes Liquipedia-style Group Stage standings from a list of series."""
    stats: Dict[str, Dict[str, Any]] = {}

    def _ensure(t: Dict[str, Any]) -> Dict[str, Any]:
        if t["key"] not in stats:
            stats[t["key"]] = {
                "id": t["id"],
                "name": t["name"],
                "logo": t["logo"],
                "sw": 0,
                "sd": 0,
                "sl": 0,
                "mw": 0,
                "ml": 0,
            }
        elif not stats[t["key"]]["logo"] and t["logo"]:
            stats[t["key"]]["logo"] = t["logo"]
        return stats[t["key"]]

    for s in series_pool:
        sa = _ensure(s["team_a"])
        sb = _ensure(s["team_b"])
        sa["mw"] += s["score_a"]
        sa["ml"] += s["score_b"]
        sb["mw"] += s["score_b"]
        sb["ml"] += s["score_a"]
        if s["winner"] == "a":
            sa["sw"] += 1
            sb["sl"] += 1
        elif s["winner"] == "b":
            sb["sw"] += 1
            sa["sl"] += 1
        else:
            sa["sd"] += 1
            sb["sd"] += 1

    rows = list(stats.values())
    for r in rows:
        tot_m = r["mw"] + r["ml"]
        r["win_pct"] = round((r["mw"] / max(tot_m, 1)) * 100.0, 1)
        r["pts"] = r["sw"] * 2 + r["sd"]

    rows.sort(key=lambda r: (r["pts"], r["mw"] - r["ml"], r["mw"], r["win_pct"]), reverse=True)
    n = len(rows)
    for idx, r in enumerate(rows, start=1):
        r["rank"] = idx
        if n <= 6:
            r["zone"] = "upper" if idx <= 2 else ("lower" if idx <= 4 else "elim")
        elif n <= 10:
            r["zone"] = "upper" if idx <= 4 else ("lower" if idx <= 6 else "elim")
        else:
            r["zone"] = "upper" if idx <= 4 else ("lower" if idx <= 8 else "elim")
    return rows


def build_tournament_detail(
    league_id: int,
    league_name: str,
    raw_matches: List[Dict[str, Any]],
    team_map: Dict[int, Dict[str, str]],
    heroes_dict: Dict[str, Dict[str, Any]],
    raw_hero_rows: List[Dict[str, Any]],
    is_live: bool = False,
) -> Optional[Dict[str, Any]]:
    """Builds a full Liquipedia-grade tournament payload + lightweight summary card."""
    valid = [m for m in (raw_matches or []) if m.get("match_id") and (m.get("duration") or 0) >= 600]
    if not valid:
        return None

    series_all = _group_into_series(valid, team_map)
    if not series_all:
        return None

    group_series, playoff_series, grand_final = _split_stages(series_all)
    bracket = _build_bracket(playoff_series, grand_final)
    standings = _build_standings(group_series if group_series else series_all)

    # Tag each series with its stage for the All Series view
    for s in group_series:
        s["stage"] = "group"
    for s in playoff_series:
        s["stage"] = "playoffs"
    if grand_final:
        grand_final["stage"] = "grand_final"

    # Champion & Runner-Up from Grand Final
    champion_name, champion_logo = "", ""
    runner_name, runner_logo = "", ""
    gf_score = ""
    if grand_final and not is_live:
        if grand_final["winner"] == "a":
            champion_name, champion_logo = grand_final["team_a"]["name"], grand_final["team_a"]["logo"]
            runner_name, runner_logo = grand_final["team_b"]["name"], grand_final["team_b"]["logo"]
            gf_score = f"{grand_final['score_a']} - {grand_final['score_b']}"
        elif grand_final["winner"] == "b":
            champion_name, champion_logo = grand_final["team_b"]["name"], grand_final["team_b"]["logo"]
            runner_name, runner_logo = grand_final["team_a"]["name"], grand_final["team_a"]["logo"]
            gf_score = f"{grand_final['score_b']} - {grand_final['score_a']}"

    # Overall tournament KPIs
    total_games = len(valid)
    rad_wins = sum(1 for m in valid if m.get("radiant_win"))
    rad_wr = round((rad_wins / max(total_games, 1)) * 100.0, 1)
    avg_dur = int(sum(int(m.get("duration") or 0) for m in valid) / max(total_games, 1))
    team_keys = {s["team_a"]["key"] for s in series_all} | {s["team_b"]["key"] for s in series_all}
    start_ts = min(int(m.get("start_time") or 0) for m in valid)
    latest_ts = max(int(m.get("start_time") or 0) for m in valid)

    # Tournament Hero Statistics (Most Contested, Most Picked, Most Banned, Highest WR)
    hero_entries: List[Dict[str, Any]] = []
    unique_picked = 0
    for r in raw_hero_rows or []:
        hid = int(r.get("hero_id") or 0)
        picks = int(r.get("picks") or 0)
        bans = int(r.get("bans") or 0)
        wins = int(r.get("wins") or 0)
        contested = picks + bans
        if not hid or contested <= 0:
            continue
        if picks > 0:
            unique_picked += 1
        hmeta = heroes_dict.get(str(hid), {})
        hero_entries.append({
            "id": hid,
            "name": hmeta.get("name", f"Hero {hid}"),
            "img": hmeta.get("img", ""),
            "picks": picks,
            "bans": bans,
            "contested": contested,
            "contest_pct": round(min(100.0, (contested / max(total_games, 1)) * 100.0), 1),
            "pick_pct": round(min(100.0, (picks / max(total_games, 1)) * 100.0), 1),
            "ban_pct": round(min(100.0, (bans / max(total_games, 1)) * 100.0), 1),
            "wins": wins,
            "wr": round((wins / picks) * 100.0, 1) if picks > 0 else 0.0,
        })

    hero_entries.sort(key=lambda x: (x["contested"], x["picks"], x["wr"]), reverse=True)

    summary = {
        "league_id": league_id,
        "name": league_name,
        "status": "live" if is_live else "completed",
        "match_count": total_games,
        "series_count": len(series_all),
        "team_count": len(team_keys),
        "unique_heroes": unique_picked,
        "radiant_wr": rad_wr,
        "avg_duration": avg_dur,
        "start_time": start_ts,
        "latest_start_time": latest_ts,
        "champion": champion_name,
        "champion_logo": champion_logo,
        "runner_up": runner_name,
        "runner_up_logo": runner_logo,
        "gf_score": gf_score,
    }

    detail = {
        "summary": summary,
        "bracket": bracket,
        "standings": standings,
        "group_series": list(reversed(group_series)),
        "playoff_series": list(reversed(([grand_final] if grand_final else []) + playoff_series)),
        "all_series": list(reversed(series_all)),
        "hero_stats": {
            "total_games": total_games,
            "unique_heroes": unique_picked,
            "radiant_wr": rad_wr,
            "avg_duration": avg_dur,
            "heroes": hero_entries[:60],
        },
    }
    return detail
