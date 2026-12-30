"""
Deep STRATZ hero build analyzer:
Produces validated, live-patch Skill Build (Levels 1-16 + Max Order),
Talent Tree (Lv 10/15/20/25 Pick% & WR%), and Item Progression
(Starting -> Boots & Early -> Core Timeline -> Late/Luxury) per (hero_id, position).
"""

from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

CDN_ABILITY_BASE = "https://cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/abilities"
CDN_ITEM_BASE = "https://cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/items"

# Dota 2 standard basic-skill max level caps at hero level L (1-indexed)
# Lv1:1, Lv2:1, Lv3:2, Lv4:2, Lv5:3, Lv6:3, Lv7+:4
def _basic_cap(hero_lvl: int, is_invoker: bool = False) -> int:
    if is_invoker:
        return min(7, (hero_lvl + 1) // 2)
    return min(4, (hero_lvl + 1) // 2)


def _clean_text(text: Optional[str]) -> str:
    if not text:
        return ""
    return text.replace("%%", "%").replace("  ", " ").strip()


def _ability_icon(name: str) -> str:
    return f"{CDN_ABILITY_BASE}/{name}.png" if name else ""


def _item_icon(short_name: str) -> str:
    return f"{CDN_ITEM_BASE}/{short_name}.png" if short_name else ""


def _build_skill_order(
    hero_const: Dict[str, Any],
    min_lvl_rows: List[Dict[str, Any]],
    max_lvl_rows: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Reconstructs exact Max Priority and legal Lv 1-16 Skill Order from STRATZ live data."""
    hero_id = int(hero_const.get("id") or 0)
    is_invoker = hero_id == 74
    is_meepo = hero_id == 82

    # Map hero's own non-hidden, non-talent abilities by abilityId
    hero_abs: Dict[int, Dict[str, Any]] = {}
    for entry in hero_const.get("abilities") or []:
        ab = entry.get("ability") or {}
        aid = entry.get("abilityId") or ab.get("id")
        name = ab.get("name") or ""
        if not aid or not name or name == "generic_hidden" or ab.get("isTalent"):
            continue
        if name.startswith("invoker_empty"):
            continue
        slot = int(entry.get("slot") or 0)
        disp = _clean_text((ab.get("language") or {}).get("displayName")) or name.replace("_", " ").title()
        hero_abs[int(aid)] = {
            "id": int(aid),
            "slot": slot,
            "name": name,
            "display": disp,
            "img": _ability_icon(name),
        }

    # Aggregate minLvl and maxLvl counts for hero's own abilities
    min_by_ab: Dict[int, List[Tuple[int, int, int]]] = defaultdict(list)
    min_total: Dict[int, int] = defaultdict(int)
    for row in min_lvl_rows or []:
        aid = int(row.get("abilityId") or 0)
        if aid not in hero_abs:
            continue
        lvl = int(row.get("level") or 0)
        mc = int(row.get("matchCount") or 0)
        wc = int(row.get("winCount") or 0)
        if lvl >= 1 and mc > 0:
            min_by_ab[aid].append((lvl, mc, wc))
            min_total[aid] += mc

    max_by_ab: Dict[int, List[Tuple[int, int]]] = defaultdict(list)
    max_total: Dict[int, int] = defaultdict(int)
    for row in max_lvl_rows or []:
        aid = int(row.get("abilityId") or 0)
        if aid not in hero_abs:
            continue
        lvl = int(row.get("level") or 0)
        mc = int(row.get("matchCount") or 0)
        if lvl >= 1 and mc > 0:
            max_by_ab[aid].append((lvl, mc))
            max_total[aid] += mc

    if not min_total:
        return {"abilities": [], "max_order": [], "levels": [], "sample_matches": 0}

    peak_total = max(min_total.values())
    # Filter to genuine levelable skills (at least 10% of peak matches)
    active_ids = [aid for aid, tot in min_total.items() if tot >= max(10, peak_total * 0.10)]
    active_ids.sort(key=lambda aid: hero_abs[aid]["slot"])

    # For Invoker, only Quas(5370)/Wex(5371)/Exort(5372) are leveled
    if is_invoker:
        active_ids = [aid for aid in active_ids if hero_abs[aid]["slot"] in (1, 2, 3)]

    # Identify ultimate vs basic abilities:
    # Ultimate is usually slot 6 (or has no max_total & mode min_lvl >= 6, or is Meepo Divided We Stand)
    ult_id: Optional[int] = None
    basic_ids: List[int] = []
    if not is_invoker:
        for aid in active_ids:
            ab = hero_abs[aid]
            rows = sorted(min_by_ab[aid], key=lambda x: x[1], reverse=True)
            mode_min = rows[0][0] if rows else 1
            if ab["slot"] == 6 or (aid not in max_by_ab and mode_min in (4, 5, 6)):
                ult_id = aid
            else:
                basic_ids.append(aid)
        # Keep up to 3 basic skills if extras slipped in (sorted by total picks)
        if len(basic_ids) > 3:
            basic_ids.sort(key=lambda aid: min_total[aid], reverse=True)
            basic_ids = sorted(basic_ids[:3], key=lambda aid: hero_abs[aid]["slot"])
    else:
        basic_ids = active_ids[:3]

    # Assign clean keyboard labels Q / W / E / R
    key_labels = ["Q", "W", "E", "D"]
    ab_meta_list: List[Dict[str, Any]] = []
    key_map: Dict[int, str] = {}
    for idx, aid in enumerate(basic_ids):
        k = key_labels[idx] if idx < len(key_labels) else f"S{idx+1}"
        key_map[aid] = k
        ab = hero_abs[aid]
        ab_meta_list.append({
            "id": aid,
            "key": k,
            "name": ab["display"],
            "img": ab["img"],
            "is_ult": False,
        })
    if ult_id is not None:
        key_map[ult_id] = "R"
        ab = hero_abs[ult_id]
        ab_meta_list.append({
            "id": ult_id,
            "key": "R",
            "name": ab["display"],
            "img": ab["img"],
            "is_ult": True,
        })

    # Compute preferred first-point level and weighted avg max-level for each basic skill
    first_lvl: Dict[int, int] = {}
    avg_max_lvl: Dict[int, float] = {}
    for aid in basic_ids:
        rows_min = sorted(min_by_ab[aid], key=lambda x: x[1], reverse=True)
        first_lvl[aid] = rows_min[0][0] if rows_min else 1
        # Mode of maxLvl (and weighted avg as tiebreaker)
        rows_max = sorted(max_by_ab.get(aid) or [], key=lambda x: x[1], reverse=True)
        if rows_max:
            mode_max = rows_max[0][0]
            w_sum = sum(l * c for l, c in rows_max)
            c_sum = sum(c for _, c in rows_max)
            avg_max_lvl[aid] = mode_max * 0.6 + (w_sum / max(c_sum, 1)) * 0.4
        else:
            avg_max_lvl[aid] = 15.0 + first_lvl[aid] * 0.1

    # Max priority order: earliest maxed skill first
    max_order_ids = sorted(basic_ids, key=lambda aid: (avg_max_lvl[aid], first_lvl[aid]))

    # Determine ultimate levels
    ult_levels: Set[int] = set()
    if ult_id is not None:
        if is_meepo:
            ult_levels = {4, 11, 18}
        else:
            ult_rows = sorted(min_by_ab[ult_id], key=lambda x: x[1], reverse=True)
            first_ult = ult_rows[0][0] if ult_rows and 5 <= ult_rows[0][0] <= 9 else 6
            ult_levels = {first_ult, 12, 18}

    # Reconstruct legal Lv 1-16 skill build!
    # Talent levels: Lv 10 and Lv 15 (standard Dota 2) unless a basic skill needs to finish earlier
    ranks: Dict[int, int] = {aid: 0 for aid in basic_ids}
    if ult_id is not None:
        ranks[ult_id] = 0

    max_rank = 7 if is_invoker else 4
    levels_out: List[Dict[str, Any]] = []

    # Pre-assign early first-point levels (1..4) from actual mode/count data
    # For each level 1..4, find if any unlearned basic skill has first_lvl == L (prefer highest count at that level)
    def _count_at_min_lvl(aid: int, lvl: int) -> int:
        for l, c, _ in min_by_ab.get(aid, []):
            if l == lvl:
                return c
        return 0

    for lvl in range(1, 17):
        # 1. Ultimate levels
        if ult_id is not None and lvl in ult_levels and ranks[ult_id] < 3:
            ranks[ult_id] += 1
            levels_out.append({"lvl": lvl, "id": ult_id, "key": "R", "type": "ult"})
            continue

        # 2. Standard Talent levels (10 & 15) — note: on Invoker or heroes who take talent at 10/15
        if lvl in (10, 15) and not is_invoker:
            # Check if a basic skill is overwhelmingly taken at Lv 10 instead of talent?
            # Still standard guides always display Talent slot at Lv 10 & Lv 15 (or Lv 10/15 marker).
            levels_out.append({"lvl": lvl, "id": 0, "key": f"T{lvl}", "type": "talent"})
            continue

        cap = _basic_cap(lvl, is_invoker=is_invoker)
        chosen: Optional[int] = None

        # Priority A: Any unlearned basic skill whose mode first-point level is <= current lvl
        unlearned_due = [
            aid for aid in basic_ids
            if ranks[aid] == 0 and first_lvl[aid] <= lvl and ranks[aid] < cap
        ]
        if unlearned_due:
            # Pick the one with highest count at this exact level, then earliest first_lvl
            unlearned_due.sort(key=lambda aid: (_count_at_min_lvl(aid, lvl), -first_lvl[aid]), reverse=True)
            chosen = unlearned_due[0]

        # Priority B: Put point into highest max-priority skill that is below level cap & max_rank
        if chosen is None:
            for aid in max_order_ids:
                if ranks[aid] < min(cap, max_rank):
                    # Respect skipped skill (e.g., Abaddon Q has first_lvl=10 -> don't level before Lv 10 if another skill is available)
                    if ranks[aid] == 0 and first_lvl[aid] > lvl:
                        continue
                    chosen = aid
                    break

        # Priority C: Fallback to any basic skill below cap
        if chosen is None:
            for aid in max_order_ids:
                if ranks[aid] < min(cap, max_rank):
                    chosen = aid
                    break

        if chosen is not None:
            ranks[chosen] += 1
            levels_out.append({"lvl": lvl, "id": chosen, "key": key_map[chosen], "type": "skill"})
        else:
            # All 3 basic skills maxed (e.g. Lv 16 on standard hero -> Attribute Bonus or Talent)
            levels_out.append({"lvl": lvl, "id": 0, "key": "+", "type": "stats"})

    return {
        "abilities": ab_meta_list,
        "max_order": [
            {
                "id": aid,
                "key": key_map[aid],
                "name": hero_abs[aid]["display"],
                "img": hero_abs[aid]["img"],
                "first_lvl": first_lvl[aid],
            }
            for aid in max_order_ids
        ],
        "levels": levels_out,
        "sample_matches": peak_total,
    }


def _build_talents(
    hero_const: Dict[str, Any],
    talent_rows: List[Dict[str, Any]],
    ability_map: Dict[int, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Builds 4-tier Talent Tree (Lv 25 -> 20 -> 15 -> 10) with live Pick% & WR%."""
    stats_by_id: Dict[int, Tuple[int, int]] = {}
    for row in talent_rows or []:
        aid = int(row.get("abilityId") or 0)
        mc = int(row.get("matchCount") or 0)
        wc = int(row.get("winCount") or 0)
        if aid and mc > 0:
            stats_by_id[aid] = (mc, wc)

    slot_to_aid: Dict[int, int] = {}
    for t in hero_const.get("talents") or []:
        slot_to_aid[int(t["slot"])] = int(t["abilityId"])

    tiers = [
        (25, 6, 7),
        (20, 4, 5),
        (15, 2, 3),
        (10, 0, 1),
    ]
    out: List[Dict[str, Any]] = []
    for lvl, s_a, s_b in tiers:
        aid_a = slot_to_aid.get(s_a)
        aid_b = slot_to_aid.get(s_b)
        if not aid_a and not aid_b:
            continue

        def _fmt_side(aid: Optional[int]) -> Dict[str, Any]:
            if not aid:
                return {"id": 0, "name": "—", "picks": 0, "wr": 0.0, "pr": 0.0, "rec": False}
            ab = ability_map.get(aid) or {}
            disp = _clean_text((ab.get("language") or {}).get("displayName")) or ab.get("name") or f"Talent {aid}"
            mc, wc = stats_by_id.get(aid, (0, 0))
            wr = round((wc / mc) * 100.0, 1) if mc > 0 else 0.0
            return {"id": aid, "name": disp, "picks": mc, "wr": wr, "pr": 0.0, "rec": False}

        # Note: in Dota 2 talent VDF, odd slots (1,3,5,7) are typically Left and even slots (0,2,4,6) are Right
        left = _fmt_side(aid_b)
        right = _fmt_side(aid_a)
        tot = left["picks"] + right["picks"]
        if tot > 0:
            left["pr"] = round((left["picks"] / tot) * 100.0, 1)
            right["pr"] = round((right["picks"] / tot) * 100.0, 1)
            # Recommend the side with stronger pick+WR score (pick share dominant when >60%, otherwise higher WR)
            l_score = left["pr"] * 0.65 + left["wr"] * 0.35
            r_score = right["pr"] * 0.65 + right["wr"] * 0.35
            if l_score >= r_score:
                left["rec"] = True
            else:
                right["rec"] = True

        out.append({"level": lvl, "left": left, "right": right})
    return out


def _build_items(
    start_rows: List[Dict[str, Any]],
    boot_rows: List[Dict[str, Any]],
    full_rows: List[Dict[str, Any]],
    stratz_items: Dict[int, Dict[str, Any]],
    od_item_components: Dict[str, List[str]],
    sample_matches: int,
    is_melee: bool = False,
) -> Dict[str, Any]:
    """Builds Starting Kit, Boots & Early, Core Progression (deduped), and Late/Luxury."""

    def _item_meta(iid: int) -> Optional[Dict[str, Any]]:
        it = stratz_items.get(iid)
        if not it:
            return None
        short = it.get("shortName") or (it.get("name") or "").replace("item_", "")
        stat = it.get("stat") or {}
        if stat.get("isRecipe") or "recipe" in short:
            return None
        return {
            "id": iid,
            "key": short,
            "name": _clean_text(it.get("displayName")) or short.replace("_", " ").title(),
            "img": _item_icon(short),
            "cost": int(stat.get("cost") or 0),
        }

    # 1. Starting Items (realistic ~600g kit, max 6 slots)
    start_sorted = sorted(start_rows or [], key=lambda x: int(x.get("matchCount") or 0), reverse=True)
    starting: List[Dict[str, Any]] = []
    budget = 0
    seen_inst: Set[Tuple[int, int]] = set()
    # Skip courier/tp/ward noise if cost==0 unless obs/sentry
    for row in start_sorted:
        iid = int(row.get("itemId") or 0)
        inst = int(row.get("instance") or 0)
        if (iid, inst) in seen_inst:
            continue
        meta = _item_meta(iid)
        if not meta or meta["key"] in ("tpscroll", "courier"):
            continue
        if len(starting) >= 6:
            break
        if budget + meta["cost"] > 640 and len(starting) >= 3:
            continue
        seen_inst.add((iid, inst))
        budget += meta["cost"]
        mc = int(row.get("matchCount") or 0)
        wc = int(row.get("winCount") or 0)
        starting.append({
            "id": iid,
            "name": meta["name"],
            "img": meta["img"],
            "cost": meta["cost"],
            "wr": round((wc / mc) * 100.0, 1) if mc > 0 else 0.0,
        })

    # 2. Boots (top 2 choices)
    boots_out: List[Dict[str, Any]] = []
    boot_total = sum(int(x.get("matchCount") or 0) for x in (boot_rows or []))
    for row in sorted(boot_rows or [], key=lambda x: int(x.get("matchCount") or 0), reverse=True):
        iid = int(row.get("itemId") or 0)
        meta = _item_meta(iid)
        if not meta or meta["key"] == "boots":
            continue
        mc = int(row.get("matchCount") or 0)
        if boot_total > 0 and mc / boot_total < 0.12 and len(boots_out) >= 1:
            continue
        wc = int(row.get("winCount") or 0)
        # STRATZ boot `time` is cumulative seconds across matches
        t_raw = float(row.get("time") or 0)
        avg_min = round((t_raw / mc) / 60.0, 1) if mc > 0 and t_raw > mc * 60 else round(t_raw / max(mc, 1), 1)
        boots_out.append({
            "id": iid,
            "name": meta["name"],
            "img": meta["img"],
            "avg_min": avg_min,
            "picks": mc,
            "pr": round((mc / max(boot_total, 1)) * 100.0, 1),
            "wr": round((wc / mc) * 100.0, 1) if mc > 0 else 0.0,
        })
        if len(boots_out) >= 2:
            break

    # 3. Aggregate itemFullPurchase by itemId
    agg: Dict[int, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])  # [mc, wc, sum(time*mc)]
    for row in full_rows or []:
        iid = int(row.get("itemId") or 0)
        mc = int(row.get("matchCount") or 0)
        wc = int(row.get("winCount") or 0)
        tm = int(row.get("time") or 0)
        if iid and mc > 0:
            agg[iid][0] += mc
            agg[iid][1] += wc
            agg[iid][2] += tm * mc

    boot_ids = {b["id"] for b in boots_out} | {29, 48, 50, 63, 180, 214, 220, 231, 931}
    total_ref = max(sample_matches, max((int(v[0]) for v in agg.values()), default=1))

    early_list: List[Dict[str, Any]] = []
    mid_late_candidates: List[Dict[str, Any]] = []

    for iid, (mc_f, wc_f, tm_f) in agg.items():
        mc = int(mc_f)
        if iid in boot_ids:
            continue
        meta = _item_meta(iid)
        if not meta:
            continue
        if meta["cost"] <= 0 or meta["key"] in (
            "tpscroll", "ward_observer", "ward_sentry", "ward_dispenser",
            "smoke_of_deceit", "dust", "tango", "flask", "clarity",
            "enchanted_mango", "blood_grenade", "faerie_fire", "branches",
            "quelling_blade", "infused_raindrop", "wind_lace", "famango",
            "great_famango", "greater_famango", "pers", "soul_booster",
            "headdress", "buckler", "ring_of_health", "void_stone",
            "cornucopia", "tiara_of_selemene", "diadem", "point_booster",
            "vitality_booster", "energy_booster", "ogre_axe", "blade_of_alacrity",
            "staff_of_wizardry", "mithril_hammer", "javelin", "hyperstone",
            "demon_edge", "sacred_relic", "eaglesong", "reaver", "mystic_staff",
            "ultimate_orb", "platemail", "talisman_of_evasion", "gem",
        ):
            continue
        avg_min = round(tm_f / max(mc, 1), 1)
        pr = round((mc / max(total_ref, 1)) * 100.0, 1)
        wr = round((wc_f / max(mc, 1)) * 100.0, 1)
        entry = {
            "id": iid,
            "key": meta["key"],
            "name": meta["name"],
            "img": meta["img"],
            "cost": meta["cost"],
            "avg_min": avg_min,
            "picks": mc,
            "pr": min(pr, 99.9),
            "wr": wr,
        }
        # Early items: cheap laning items <= 1200g (Wand, Bracer, Wraith Band, Null, Soul Ring, Orb of Corrosion, Urn, Basilius)
        if meta["cost"] <= 1200 and avg_min <= 14.0:
            if pr >= 8.0 or mc >= 200:
                early_list.append(entry)
        elif meta["cost"] > 1200:
            if pr >= 4.0 or mc >= 120:
                mid_late_candidates.append(entry)

    early_list.sort(key=lambda x: x["picks"], reverse=True)
    early_out = early_list[:3]

    # Smart stepping-stone deduplication:
    # Suppress intermediate recipe components bought close to their completed upgrade
    # (e.g., Dragon Lance on melee heroes building Harpoon, Crystalys -> Daedalus, Kaya -> Yasha & Kaya).
    mid_late_candidates.sort(key=lambda x: x["picks"], reverse=True)
    top_pool = mid_late_candidates[:20]
    by_key = {x["key"]: x for x in top_pool}
    suppressed: Set[str] = set()
    if is_melee and "dragon_lance" in by_key and ("harpoon" in by_key or "echo_sabre" in by_key):
        suppressed.add("dragon_lance")
    for item_b in top_pool:
        comps = od_item_components.get(item_b["key"]) or []
        for comp_key in comps:
            item_a = by_key.get(comp_key)
            if not item_a:
                continue
            gap = item_b["avg_min"] - item_a["avg_min"]
            if -4.0 <= gap <= 5.0 and item_b["picks"] >= item_a["picks"] * 0.40:
                suppressed.add(comp_key)

    filtered = [x for x in top_pool if x["key"] not in suppressed]

    # Split into Core Progression (top 6 by popularity, ordered by avg purchase minute)
    # and Late / Situational (next 5 highest-value late extensions)
    core_pick = sorted(filtered[:6], key=lambda x: x["avg_min"])
    core_ids = {x["id"] for x in core_pick}
    late_pool = [x for x in filtered if x["id"] not in core_ids]
    # Rank late items by balanced popularity & win rate
    late_pool.sort(key=lambda x: (x["picks"] * (0.5 + x["wr"] / 100.0)), reverse=True)
    late_out = sorted(late_pool[:5], key=lambda x: x["avg_min"])

    def _strip(it: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": it["id"],
            "name": it["name"],
            "img": it["img"],
            "avg_min": it["avg_min"],
            "pr": it["pr"],
            "wr": it["wr"],
        }

    return {
        "starting": starting,
        "boots": boots_out,
        "early": [_strip(x) for x in early_out],
        "core": [_strip(x) for x in core_pick],
        "late": [_strip(x) for x in late_out],
    }


def analyze_hero_build(
    hero_const: Dict[str, Any],
    pos: int,
    raw_stats: Dict[str, Any],
    ability_map: Dict[int, Dict[str, Any]],
    stratz_items: Dict[int, Dict[str, Any]],
    od_item_components: Dict[str, List[str]],
    bracket_label: str = "Divine / Immortal",
) -> Dict[str, Any]:
    """Combines STRATZ skill, talent, and item stats into a clean hero build record."""
    skills = _build_skill_order(
        hero_const,
        raw_stats.get("minLvl") or [],
        raw_stats.get("maxLvl") or [],
    )
    talents = _build_talents(
        hero_const,
        raw_stats.get("tal") or [],
        ability_map,
    )
    h_stats = hero_const.get("stats") or {}
    is_melee = str(h_stats.get("attackType") or "").lower() in ("melee", "1")
    items = _build_items(
        raw_stats.get("start") or [],
        raw_stats.get("boots") or [],
        raw_stats.get("full") or [],
        stratz_items,
        od_item_components,
        sample_matches=skills.get("sample_matches") or 0,
        is_melee=is_melee,
    )
    return {
        "hero_id": int(hero_const.get("id") or 0),
        "pos": int(pos),
        "bracket": bracket_label,
        "sample_matches": skills.get("sample_matches") or 0,
        "skills": skills,
        "talents": talents,
        "items": items,
    }
