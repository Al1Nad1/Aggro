import io
from pathlib import Path
from typing import Dict, Any, List, Optional
from jinja2 import Environment, FileSystemLoader
from playwright.async_api import async_playwright
from d2_tb.config import PROJECT_ROOT
from d2_tb.rendering.assets import AssetManager
from d2_tb.rendering.meta_roles import (
    POSITIONS_META,
    RANK_BRACKETS,
    ORDERED_PUB_RANKS,
    compute_meta_score,
    get_hero_positions,
)
from d2_tb.rendering.tournament_builder import resolve_tournament_logo_slug

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

RADIANT_TOWER_COORDS = [
    (24, 78), (24, 108), (22, 138),
    (82, 118), (62, 136), (46, 152),
    (160, 174), (98, 176), (58, 174),
    (30, 164), (37, 170),
]
DIRE_TOWER_COORDS = [
    (40, 24), (102, 24), (138, 28),
    (114, 82), (138, 62), (148, 52),
    (174, 122), (174, 90), (170, 62),
    (162, 34), (169, 41),
]
RADIANT_RAX_COORDS = [
    (27, 145), (18, 145),
    (45, 160), (40, 155),
    (50, 169), (50, 178),
]
DIRE_RAX_COORDS = [
    (146, 24), (146, 33),
    (152, 43), (157, 48),
    (166, 54), (175, 54),
]

# Filter out consumables & raw early components from Item Timings timeline
IGNORED_TIMELINE_ITEMS = {
    "tango", "tango_single", "flask", "clarity", "enchanted_mango", "branches",
    "faerie_fire", "ward_observer", "ward_sentry", "ward_dispenser", "dust",
    "smoke_of_deceit", "tpscroll", "quelling_blade", "circlet", "gauntlets",
    "slippers", "mantle", "ring_of_protection", "blight_stone", "orb_of_venom",
    "magic_stick", "wind_lace", "boots", "infused_raindrop", "fluffy_hat",
    "gloves", "blades_of_attack", "chainmail", "cloak", "sobi_mask",
    "ring_of_regen", "ogre_axe", "blade_of_alacrity", "staff_of_wizardry",
    "broadsword", "claymore", "mithril_hammer", "javelin", "quarterstaff",
    "helm_of_iron_will", "morbid_mask", "voodoo_mask", "void_stone",
    "ring_of_health", "energy_booster", "vitality_booster", "point_booster",
    "platemail", "talisman_of_evasion", "hyperstone", "ultimate_orb",
    "demon_edge", "mystic_staff", "reaver", "eagle", "relic", "crown",
    "diadem", "cornucopia", "tiara_of_selemene", "blood_grenade", "famango",
    "great_famango", "greater_famango", "cheese", "aegis", "refresher_shard",
    "belt_of_strength", "boots_of_elves", "robe", "shadow_amulet", "ghost",
    "ring_of_tarrasque", "blitz_knuckles", "orb_of_frost", "ring_of_basilius",
    "headdress", "buckler", "magic_wand", "bracer", "wraith_band", "null_talisman",
    "soul_ring", "bottle", "orb_of_corrosion",
}


def _file_uri(path: str) -> str:
    return Path(path).resolve().as_uri() if path else ""


def _fmt_time(seconds: int) -> str:
    s = max(0, int(seconds or 0))
    return f"{s // 60}:{s % 60:02d}"


def _fmt_k(val: float) -> str:
    v = abs(val)
    if v >= 1000:
        return f"{v / 1000:.1f}K"
    return str(int(v))


class ScorecardRenderer:
    """Renders broadcast-style Dota 2 match carousels, player profiles, and meta cards."""

    def __init__(self, assets: Optional[AssetManager] = None):
        self.assets = assets or AssetManager()
        self.env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
        self._playwright = None
        self._browser = None

    async def _get_browser(self):
        if self._browser and self._browser.is_connected():
            return self._browser
        self._playwright = await async_playwright().start()
        launch_args = ["--no-sandbox", "--disable-dev-shm-usage"]
        try:
            self._browser = await self._playwright.chromium.launch(
                channel="chrome", headless=True, args=launch_args
            )
        except Exception:
            self._browser = await self._playwright.chromium.launch(
                headless=True, args=launch_args
            )
        return self._browser

    async def warmup(self) -> None:
        """Pre-launches Chromium on bot startup so first render is instant."""
        await self._get_browser()

    async def close(self) -> None:
        """Closes persistent Playwright browser & instance."""
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

    async def _render_html(self, html: str, tmp_name: str = "_render_tmp.html") -> io.BytesIO:
        tmp_html = TEMPLATE_DIR / tmp_name
        tmp_html.write_text(html, encoding="utf-8")

        browser = await self._get_browser()
        page = await browser.new_page(viewport={"width": 1280, "height": 740}, device_scale_factor=1.5)
        try:
            try:
                await page.goto(tmp_html.resolve().as_uri(), wait_until="load", timeout=15000)
            except Exception:
                await page.goto(tmp_html.resolve().as_uri(), wait_until="domcontentloaded", timeout=10000)
            img_bytes = await page.screenshot(type="jpeg", quality=92)
        finally:
            await page.close()

        buf = io.BytesIO(img_bytes)
        buf.seek(0)
        return buf

    # ---------- Shared Match Helpers ----------

    def _match_header_ctx(self, match_data: Dict[str, Any]) -> Dict[str, Any]:
        duration = int(match_data.get("duration", 0) or 0)
        rad_team = match_data.get("radiant_team") or {}
        dire_team = match_data.get("dire_team") or {}
        league = match_data.get("league") or {}

        if league.get("name"):
            badge_name = league["name"]
        elif match_data.get("game_mode") == 23:
            badge_name = "TURBO MATCH"
        elif match_data.get("lobby_type") == 7:
            badge_name = "RANKED MATCH"
        else:
            badge_name = "PUBLIC MATCH"

        logo_slug = resolve_tournament_logo_slug(badge_name)
        league_logo_path = PROJECT_ROOT / "docs" / "assets" / "tournaments" / f"{logo_slug}.png" if logo_slug else None
        league_logo = _file_uri(str(league_logo_path)) if (league_logo_path and league_logo_path.exists()) else ""

        return {
            "match_id": match_data.get("match_id", ""),
            "duration_str": _fmt_time(duration),
            "radiant_win": bool(match_data.get("radiant_win")),
            "radiant_score": match_data.get("radiant_score", 0),
            "dire_score": match_data.get("dire_score", 0),
            "radiant_name": rad_team.get("name") or match_data.get("radiant_name") or "RADIANT",
            "dire_name": dire_team.get("name") or match_data.get("dire_name") or "DIRE",
            "radiant_logo": rad_team.get("logo_url") or "",
            "dire_logo": dire_team.get("logo_url") or "",
            "league_name": badge_name,
            "league_logo": league_logo,
        }

    def _build_buildings(self, match_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        buildings: List[Dict[str, Any]] = []
        tr = match_data.get("tower_status_radiant", 0) or 0
        td = match_data.get("tower_status_dire", 0) or 0
        rr = match_data.get("barracks_status_radiant", 0) or 0
        rd = match_data.get("barracks_status_dire", 0) or 0

        for idx, (x, y) in enumerate(RADIANT_TOWER_COORDS):
            buildings.append({"kind": "tower", "x": x, "y": y, "color": "#4ade80" if (tr >> idx) & 1 else "#2b3038"})
        for idx, (x, y) in enumerate(DIRE_TOWER_COORDS):
            buildings.append({"kind": "tower", "x": x, "y": y, "color": "#f87171" if (td >> idx) & 1 else "#2b3038"})
        for idx, (x, y) in enumerate(RADIANT_RAX_COORDS):
            buildings.append({"kind": "rax", "x": x, "y": y, "color": "#22c55e" if (rr >> idx) & 1 else "#2b3038"})
        for idx, (x, y) in enumerate(DIRE_RAX_COORDS):
            buildings.append({"kind": "rax", "x": x, "y": y, "color": "#ef4444" if (rd >> idx) & 1 else "#2b3038"})
        return buildings

    def _format_player(self, p: Dict[str, Any], highlight_player_id: Optional[int] = None) -> Dict[str, Any]:
        hero_uri = _file_uri(self.assets.get_hero_path(p.get("hero_id", 0)))
        items = [_file_uri(self.assets.get_item_path(p.get(f"item_{i}", 0))) for i in range(6)]
        neutral = _file_uri(self.assets.get_item_path(p.get("item_neutral", 0)))
        name = p.get("name") or p.get("personaname") or "Anonymous"
        net_worth = p.get("net_worth") or p.get("total_gold") or 0
        acc_id = p.get("account_id")
        is_highlighted = bool(highlight_player_id and acc_id and int(acc_id) == int(highlight_player_id))
        has_scepter = bool(p.get("aghanims_scepter")) or any(int(p.get(f"item_{i}") or 0) == 108 for i in range(6))
        has_shard = bool(p.get("aghanims_shard"))
        aghs_state = (
            "both"
            if (has_scepter and has_shard)
            else "scepter_only"
            if has_scepter
            else "shard_only"
            if has_shard
            else "none"
        )
        aghs_img = _file_uri(str(PROJECT_ROOT / "docs" / "assets" / "aghs" / f"{aghs_state}.png"))
        return {
            "name": name,
            "level": p.get("level", 1),
            "hero_img": hero_uri,
            "net_worth": f"{net_worth:,}",
            "lh": p.get("last_hits", 0),
            "dn": p.get("denies", 0),
            "gpm": p.get("gold_per_min", 0),
            "xpm": p.get("xp_per_min", 0),
            "kills": p.get("kills", 0),
            "deaths": p.get("deaths", 0),
            "assists": p.get("assists", 0),
            "hero_dmg": p.get("hero_damage", 0) or 0,
            "tower_dmg": p.get("tower_damage", 0) or 0,
            "items": items,
            "neutral": neutral,
            "scepter": has_scepter,
            "shard": has_shard,
            "aghs_img": aghs_img,
            "aghs_active": has_scepter or has_shard,
            "highlighted": is_highlighted,
        }

    def _build_draft(
        self, match_data: Dict[str, Any], rad_raw: List[Dict[str, Any]], dire_raw: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        picks_bans = sorted(match_data.get("picks_bans") or [], key=lambda x: x.get("order", 0))
        rad_picks, dire_picks, bans = [], [], []

        for entry in picks_bans:
            hero_uri = _file_uri(self.assets.get_hero_path(entry.get("hero_id", 0)))
            order_num = entry.get("order", 0) + 1
            if entry.get("is_pick"):
                item = {"img": hero_uri, "order": order_num}
                (rad_picks if entry.get("team") == 0 else dire_picks).append(item)
            else:
                bans.append({"img": hero_uri, "team": entry.get("team", 0)})

        if not rad_picks and not dire_picks:
            for idx, p in enumerate(rad_raw[:5], start=1):
                rad_picks.append({"img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))), "order": idx})
            for idx, p in enumerate(dire_raw[:5], start=1):
                dire_picks.append({"img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))), "order": idx})

        pick_rows = []
        for i in range(5):
            rp = rad_picks[i] if i < len(rad_picks) else {"img": "", "order": "-"}
            dp = dire_picks[i] if i < len(dire_picks) else {"img": "", "order": "-"}
            pick_rows.append({
                "rad_img": rp["img"], "rad_order": rp["order"],
                "dire_img": dp["img"], "dire_order": dp["order"],
            })
        return {"pick_rows": pick_rows, "bans": bans}

    # ---------- Slide 1: Main Scorecard ----------

    async def render_match(self, match_data: Dict[str, Any], highlight_player_id: Optional[int] = None) -> io.BytesIO:
        players = match_data.get("players", [])
        rad_raw = [p for p in players if p.get("player_slot", 0) < 128]
        dire_raw = [p for p in players if p.get("player_slot", 0) >= 128]

        radiant_players = [self._format_player(p, highlight_player_id) for p in rad_raw]
        dire_players = [self._format_player(p, highlight_player_id) for p in dire_raw]

        rad_gold = sum((p.get("total_gold") or p.get("net_worth") or 0) for p in rad_raw)
        dire_gold = sum((p.get("total_gold") or p.get("net_worth") or 0) for p in dire_raw)
        rad_gold_pct = round((rad_gold / max(rad_gold + dire_gold, 1)) * 100, 1)

        ctx = self._match_header_ctx(match_data)
        draft = self._build_draft(match_data, rad_raw, dire_raw)
        html = self.env.get_template("scorecard.html").render(
            **ctx,
            radiant_players=radiant_players,
            dire_players=dire_players,
            radiant_by_dmg=sorted(radiant_players, key=lambda x: x["hero_dmg"], reverse=True),
            dire_by_dmg=sorted(dire_players, key=lambda x: x["hero_dmg"], reverse=True),
            radiant_by_tower=sorted(radiant_players, key=lambda x: x["tower_dmg"], reverse=True),
            dire_by_tower=sorted(dire_players, key=lambda x: x["tower_dmg"], reverse=True),
            radiant_gold_k=round(rad_gold / 1000),
            dire_gold_k=round(dire_gold / 1000),
            radiant_gold_pct=rad_gold_pct,
            minimap_uri=_file_uri(str(PROJECT_ROOT / "docs" / "assets" / "minimap_742.png")),
            buildings=self._build_buildings(match_data),
            pick_rows=draft["pick_rows"],
            bans=draft["bans"],
        )
        return await self._render_html(html, "_render_slide1.html")

    # ---------- Slide 2: Gold/XP Graph + Objectives + Highlights ----------

    async def _render_momentum_slide(self, match_data: Dict[str, Any], slide_num: int, total_slides: int) -> io.BytesIO:
        ctx = self._match_header_ctx(match_data)
        players = match_data.get("players", [])
        gold_adv = match_data.get("radiant_gold_adv") or []
        xp_adv = match_data.get("radiant_xp_adv") or []

        has_graph = len(gold_adv) >= 2
        gold_line_points = ""
        gold_area_points = ""
        xp_line_points = ""
        y_grid = []
        x_ticks = []
        peak_rad_gold, peak_rad_min = "0", 0
        peak_dire_gold, peak_dire_min = "0", 0
        final_gold_str = "Even"

        if has_graph:
            all_vals = list(gold_adv) + list(xp_adv)
            max_abs = max([abs(v) for v in all_vals] + [5000])
            # Round scale nicely to nearest 5k
            scale_max = max(5000, ((int(max_abs) + 4999) // 5000) * 5000)

            x0, x1 = 55.0, 1185.0
            y_top, y_mid, y_bot = 10.0, 120.0, 230.0
            n = len(gold_adv)

            def to_xy(idx: int, val: float) -> tuple[float, float]:
                px = x0 + (idx / max(n - 1, 1)) * (x1 - x0)
                py = y_mid - (val / scale_max) * (y_mid - y_top)
                return round(px, 1), round(max(y_top, min(y_bot, py)), 1)

            g_pts = [to_xy(i, v) for i, v in enumerate(gold_adv)]
            gold_line_points = " ".join(f"{x},{y}" for x, y in g_pts)
            gold_area_points = f"{x0},{y_mid} " + gold_line_points + f" {g_pts[-1][0]},{y_mid}"

            if len(xp_adv) >= 2:
                x_pts = [to_xy(i, v) for i, v in enumerate(xp_adv[:n])]
                xp_line_points = " ".join(f"{x},{y}" for x, y in x_pts)

            for frac in (1.0, 0.5, 0.0, -0.5, -1.0):
                val = int(scale_max * frac)
                py = round(y_mid - frac * (y_mid - y_top), 1)
                lbl = "0" if val == 0 else (f"+{val // 1000}K" if val > 0 else f"{val // 1000}K")
                y_grid.append({"y": py, "label": lbl, "is_zero": val == 0})

            step = max(5, (n // 8) // 5 * 5 or 5)
            for m_idx in range(0, n, step):
                px = round(x0 + (m_idx / max(n - 1, 1)) * (x1 - x0), 1)
                x_ticks.append({"x": px, "label": f"{m_idx}m"})

            max_rad_v = max(gold_adv)
            if max_rad_v > 0:
                peak_rad_min = gold_adv.index(max_rad_v)
                peak_rad_gold = _fmt_k(max_rad_v)
            min_dire_v = min(gold_adv)
            if min_dire_v < 0:
                peak_dire_min = gold_adv.index(min_dire_v)
                peak_dire_gold = _fmt_k(abs(min_dire_v))

            last_g = gold_adv[-1]
            if last_g > 0:
                final_gold_str = f"{ctx['radiant_name']} +{_fmt_k(last_g)}"
            elif last_g < 0:
                final_gold_str = f"{ctx['dire_name']} +{_fmt_k(abs(last_g))}"

        # Objectives list (up to 10 milestones)
        raw_objs = match_data.get("objectives") or []
        objectives = []
        for ob in raw_objs:
            otype = ob.get("type") or ""
            t_str = _fmt_time(ob.get("time", 0))
            if otype == "CHAT_MESSAGE_FIRSTBLOOD":
                slot = ob.get("player_slot", 0)
                side = "rad" if slot < 128 else "dire"
                objectives.append({"time": t_str, "icon": "🩸", "label": "First Blood", "side": side})
            elif otype == "CHAT_MESSAGE_ROSHAN_KILL":
                side = "rad" if ob.get("team") == 2 else "dire"
                team_lbl = ctx["radiant_name"] if side == "rad" else ctx["dire_name"]
                objectives.append({"time": t_str, "icon": "🐉", "label": f"Roshan slain ({team_lbl})", "side": side})
            elif otype == "CHAT_MESSAGE_AEGIS":
                slot = ob.get("player_slot", 0)
                side = "rad" if slot < 128 else "dire"
                objectives.append({"time": t_str, "icon": "🛡️", "label": "Aegis Picked Up", "side": side})
            elif otype == "building_kill":
                key = ob.get("key") or ""
                if "rax" in key or "tower3" in key or "fort" in key:
                    destroyed_rad = "goodguys" in key
                    side = "dire" if destroyed_rad else "rad"
                    nice = key.replace("npc_dota_goodguys_", "Rad ").replace("npc_dota_badguys_", "Dire ").replace("_", " ").title()
                    objectives.append({"time": t_str, "icon": "🏰", "label": nice, "side": side})
        objectives = objectives[:10]

        # Highlights / MVPs (4 cards)
        highlights = []
        if players:
            # Check for Rampage or Ultra Kill first
            for p in players:
                mk = p.get("multi_kills") or {}
                if mk.get("5"):
                    highlights.append({
                        "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                        "label": "🔥 RAMPAGE!",
                        "value": f"{mk['5']}x Rampage",
                        "player": p.get("name") or p.get("personaname") or "Anonymous",
                    })
                elif mk.get("4"):
                    highlights.append({
                        "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                        "label": "⚡ ULTRA KILL",
                        "value": f"{mk['4']}x Ultra Kill",
                        "player": p.get("name") or p.get("personaname") or "Anonymous",
                    })

            top_dmg = max(players, key=lambda x: x.get("hero_damage") or 0)
            top_gpm = max(players, key=lambda x: x.get("gold_per_min") or 0)
            top_tower = max(players, key=lambda x: x.get("tower_damage") or 0)
            top_kda = max(players, key=lambda x: ((x.get("kills") or 0) + (x.get("assists") or 0)) / max(x.get("deaths") or 1, 1))

            stat_cards = [
                ("⚔️ Top Hero Damage", f"{(top_dmg.get('hero_damage') or 0):,}", top_dmg),
                ("💰 Highest GPM", f"{top_gpm.get('gold_per_min') or 0} GPM", top_gpm),
                ("🏰 Top Tower Damage", f"{(top_tower.get('tower_damage') or 0):,}", top_tower),
                ("👑 Best K/D/A", f"{top_kda.get('kills',0)}/{top_kda.get('deaths',0)}/{top_kda.get('assists',0)}", top_kda),
            ]
            for lbl, val, p in stat_cards:
                if len(highlights) >= 4:
                    break
                highlights.append({
                    "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                    "label": lbl,
                    "value": val,
                    "player": p.get("name") or p.get("personaname") or "Anonymous",
                })
            highlights = highlights[:4]

        html = self.env.get_template("slide_momentum.html").render(
            **ctx,
            slide_num=slide_num,
            total_slides=total_slides,
            has_graph=has_graph,
            gold_line_points=gold_line_points,
            gold_area_points=gold_area_points,
            xp_line_points=xp_line_points,
            y_grid=y_grid,
            x_ticks=x_ticks,
            peak_rad_gold=peak_rad_gold,
            peak_rad_min=peak_rad_min,
            peak_dire_gold=peak_dire_gold,
            peak_dire_min=peak_dire_min,
            final_gold_str=final_gold_str,
            objectives=objectives,
            highlights=highlights,
        )
        return await self._render_html(html, "_render_slide2.html")

    # ---------- Slide 3: Laning + Benchmarks + Support/Vision ----------

    async def _render_analytics_slide(self, match_data: Dict[str, Any], slide_num: int, total_slides: int) -> io.BytesIO:
        ctx = self._match_header_ctx(match_data)
        players = match_data.get("players", [])
        rad_raw = [p for p in players if p.get("player_slot", 0) < 128]
        dire_raw = [p for p in players if p.get("player_slot", 0) >= 128]

        # 1. Laning breakdown (Top = Rad Off(3) vs Dire Safe(1), Mid = 2 vs 2, Bot = Rad Safe(1) vs Dire Off(3))
        lane_specs = [
            ("TOP LANE", 3, 1),
            ("MID LANE", 2, 2),
            ("BOT LANE", 1, 3),
        ]
        lanes = []
        for lname, r_role, d_role in lane_specs:
            r_group = [p for p in rad_raw if p.get("lane_role") == r_role]
            d_group = [p for p in dire_raw if p.get("lane_role") == d_role]
            r_gold = sum((p.get("gold_t")[10] if isinstance(p.get("gold_t"), list) and len(p.get("gold_t")) > 10 else 0) for p in r_group)
            d_gold = sum((p.get("gold_t")[10] if isinstance(p.get("gold_t"), list) and len(p.get("gold_t")) > 10 else 0) for p in d_group)
            r_lh = sum((p.get("lh_t")[10] if isinstance(p.get("lh_t"), list) and len(p.get("lh_t")) > 10 else 0) for p in r_group)
            d_lh = sum((p.get("lh_t")[10] if isinstance(p.get("lh_t"), list) and len(p.get("lh_t")) > 10 else 0) for p in d_group)

            if r_gold == 0 and d_gold == 0:
                winner_cls, winner_text = "even", "UNPARSED"
                rg_str, dg_str = "—", "—"
            else:
                diff = r_gold - d_gold
                if diff > 500:
                    winner_cls, winner_text = "rad", f"{ctx['radiant_name'][:14]} +{diff:,}"
                elif diff < -500:
                    winner_cls, winner_text = "dire", f"{ctx['dire_name'][:14]} +{abs(diff):,}"
                else:
                    winner_cls, winner_text = "even", "EVEN"
                rg_str, dg_str = _fmt_k(r_gold), _fmt_k(d_gold)

            lanes.append({
                "name": lname,
                "winner_cls": winner_cls,
                "winner_text": winner_text,
                "rad_heroes": [_file_uri(self.assets.get_hero_path(p.get("hero_id", 0))) for p in r_group[:3]],
                "dire_heroes": [_file_uri(self.assets.get_hero_path(p.get("hero_id", 0))) for p in d_group[:3]],
                "rad_gold": rg_str,
                "dire_gold": dg_str,
                "rad_lh": r_lh,
                "dire_lh": d_lh,
            })

        # 2. Benchmarks table (all 10 players)
        benchmarks = []
        for p in rad_raw + dire_raw:
            bm = p.get("benchmarks") or {}
            side = "rad" if p.get("player_slot", 0) < 128 else "dire"
            metric_defs = [
                ("gold_per_min", lambda x: f"{int(x)}"),
                ("hero_damage_per_min", lambda x: f"{int(x)}"),
                ("last_hits_per_min", lambda x: f"{x:.1f}"),
                ("kills_per_min", lambda x: f"{x:.2f}"),
            ]
            metrics = []
            pcts = []
            for key, fmt_fn in metric_defs:
                entry = bm.get(key) or {}
                raw_v = entry.get("raw") or 0
                pct = int(round((entry.get("pct") or 0) * 100))
                pcts.append(pct)
                if pct >= 85:
                    cls, color = "pct-gold", "#fbbf24"
                elif pct >= 60:
                    cls, color = "pct-green", "#4ade80"
                else:
                    cls, color = "pct-mid", "#64748b"
                metrics.append({"raw": fmt_fn(raw_v), "pct": pct, "cls": cls, "color": color})

            benchmarks.append({
                "side": side,
                "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                "name": p.get("name") or p.get("personaname") or "Anonymous",
                "metrics": metrics,
                "avg_pct": int(round(sum(pcts) / max(len(pcts), 1))),
            })

        # 3. Vision & Support rows + Ward Map dots
        team_vision = {
            "rad_obs": sum(p.get("obs_placed") or 0 for p in rad_raw),
            "dire_obs": sum(p.get("obs_placed") or 0 for p in dire_raw),
            "rad_sen": sum(p.get("sen_placed") or 0 for p in rad_raw),
            "dire_sen": sum(p.get("sen_placed") or 0 for p in dire_raw),
            "rad_dewards": sum((p.get("observer_kills") or 0) + (p.get("sentry_kills") or 0) for p in rad_raw),
            "dire_dewards": sum((p.get("observer_kills") or 0) + (p.get("sentry_kills") or 0) for p in dire_raw),
            "rad_stacks": sum(p.get("camps_stacked") or 0 for p in rad_raw),
            "dire_stacks": sum(p.get("camps_stacked") or 0 for p in dire_raw),
        }

        ward_dir = PROJECT_ROOT / "docs" / "assets" / "wards"
        obs_rad_uri = _file_uri(str(ward_dir / "obs_rad.png"))
        obs_dire_uri = _file_uri(str(ward_dir / "obs_dire.png"))
        sen_rad_uri = _file_uri(str(ward_dir / "sen_rad.png"))
        sen_dire_uri = _file_uri(str(ward_dir / "sen_dire.png"))

        ward_dots = []
        for p in players:
            is_rad = p.get("player_slot", 0) < 128
            color = "#4ade80" if is_rad else "#f87171"
            for w in (p.get("obs_log") or [])[:15]:
                wx, wy = w.get("x"), w.get("y")
                if wx is not None and wy is not None:
                    sx = max(8.0, min(192.0, ((float(wx) - 64.0) / 128.0) * 200.0))
                    sy = max(8.0, min(192.0, (1.0 - (float(wy) - 64.0) / 128.0) * 200.0))
                    ward_dots.append({
                        "x": round(sx, 1),
                        "y": round(sy, 1),
                        "color": color,
                        "kind": "obs",
                        "icon": obs_rad_uri if is_rad else obs_dire_uri,
                    })
            for w in (p.get("sen_log") or [])[:10]:
                wx, wy = w.get("x"), w.get("y")
                if wx is not None and wy is not None:
                    sx = max(8.0, min(192.0, ((float(wx) - 64.0) / 128.0) * 200.0))
                    sy = max(8.0, min(192.0, (1.0 - (float(wy) - 64.0) / 128.0) * 200.0))
                    ward_dots.append({
                        "x": round(sx, 1),
                        "y": round(sy, 1),
                        "color": "#38bdf8" if is_rad else "#f472b6",
                        "kind": "sen",
                        "icon": sen_rad_uri if is_rad else sen_dire_uri,
                    })

        # Top 6 support/utility contributors sorted by wards + healing + stuns
        def sup_score(p: Dict[str, Any]) -> float:
            return (
                (p.get("obs_placed") or 0) * 4
                + (p.get("sen_placed") or 0) * 2
                + ((p.get("hero_healing") or 0) / 500.0)
                + ((p.get("stuns") or 0) / 10.0)
            )

        support_rows = []
        for p in sorted(players, key=sup_score, reverse=True)[:6]:
            support_rows.append({
                "side": "rad" if p.get("player_slot", 0) < 128 else "dire",
                "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                "name": p.get("name") or p.get("personaname") or "Anonymous",
                "obs": p.get("obs_placed") or 0,
                "sen": p.get("sen_placed") or 0,
                "dewards": (p.get("observer_kills") or 0) + (p.get("sentry_kills") or 0),
                "healing": _fmt_k(p.get("hero_healing") or 0),
                "stuns": int(round(p.get("stuns") or 0)),
            })

        html = self.env.get_template("slide_analytics.html").render(
            **ctx,
            slide_num=slide_num,
            total_slides=total_slides,
            lanes=lanes,
            benchmarks=benchmarks,
            team_vision=team_vision,
            minimap_uri=_file_uri(str(PROJECT_ROOT / "docs" / "assets" / "minimap_742.png")),
            ward_dots=ward_dots,
            support_rows=support_rows,
        )
        return await self._render_html(html, "_render_slide3.html")

    # ---------- Slide 4: Item Timings Timeline ----------

    def _extract_item_timeline(self, p: Dict[str, Any]) -> List[Dict[str, Any]]:
        logs = p.get("purchase_log") or []
        seen = set()
        timeline = []
        for entry in logs:
            key = (entry.get("key") or "").strip()
            if not key or key.startswith("recipe_") or key in IGNORED_TIMELINE_ITEMS:
                continue
            if key in seen:
                continue
            seen.add(key)
            img = _file_uri(self.assets.get_item_path_by_key(key))
            if not img:
                continue
            mins = max(0, int((entry.get("time") or 0) // 60))
            timeline.append({"img": img, "min": mins})
            if len(timeline) >= 12:
                break
        return timeline

    async def _render_items_slide(self, match_data: Dict[str, Any], slide_num: int, total_slides: int) -> io.BytesIO:
        ctx = self._match_header_ctx(match_data)
        players = match_data.get("players", [])
        rad_raw = [p for p in players if p.get("player_slot", 0) < 128]
        dire_raw = [p for p in players if p.get("player_slot", 0) >= 128]

        def build_rows(group: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            rows = []
            for p in group:
                nw = p.get("net_worth") or p.get("total_gold") or 0
                rows.append({
                    "hero_img": _file_uri(self.assets.get_hero_path(p.get("hero_id", 0))),
                    "name": p.get("name") or p.get("personaname") or "Anonymous",
                    "net_worth": f"{nw:,}",
                    "gpm": p.get("gold_per_min", 0),
                    "timeline": self._extract_item_timeline(p),
                })
            return rows

        html = self.env.get_template("slide_items.html").render(
            **ctx,
            slide_num=slide_num,
            total_slides=total_slides,
            radiant_timings=build_rows(rad_raw),
            dire_timings=build_rows(dire_raw),
        )
        return await self._render_html(html, "_render_slide4.html")

    # ---------- Full Match Carousel (1 to 4 slides) ----------

    async def render_match_carousel(
        self, match_data: Dict[str, Any], highlight_player_id: Optional[int] = None
    ) -> List[io.BytesIO]:
        players = match_data.get("players", [])
        has_momentum = bool(match_data.get("radiant_gold_adv") or match_data.get("objectives"))
        has_items = any(bool(p.get("purchase_log")) for p in players)

        # Slide 1 (Scorecard) + Slide 3 (Benchmarks/Laning/Vision) always included;
        # Slide 2 (Gold/XP & Objectives) and Slide 4 (Item Timings) included when parsed data exists.
        total_slides = 2 + (1 if has_momentum else 0) + (1 if has_items else 0)

        slides: List[io.BytesIO] = []
        slides.append(await self.render_match(match_data, highlight_player_id=highlight_player_id))

        cur = 2
        if has_momentum:
            slides.append(await self._render_momentum_slide(match_data, cur, total_slides))
            cur += 1

        slides.append(await self._render_analytics_slide(match_data, cur, total_slides))
        cur += 1

        if has_items:
            slides.append(await self._render_items_slide(match_data, cur, total_slides))

        return slides

    # ---------- Player Profile Carousel (2 slides) ----------

    async def render_player_carousel(self, bundle: Dict[str, Any]) -> List[io.BytesIO]:
        profile_info = (bundle.get("profile") or {}).get("profile") or {}
        persona_name = profile_info.get("personaname") or f"Player {bundle.get('player_id', '')}"
        avatar = profile_info.get("avatarfull") or profile_info.get("avatarmedium") or ""
        player_id = bundle.get("player_id", "")

        recent = (bundle.get("recent_matches") or [])[:20]
        form_strip = []
        rad_w = rad_g = dire_w = dire_g = 0
        sum_k = sum_d = sum_a = sum_gpm = sum_xpm = 0

        recent_rows = []
        for idx, m in enumerate(recent):
            is_rad = (m.get("player_slot", 0) < 128)
            won = (is_rad and m.get("radiant_win")) or (not is_rad and not m.get("radiant_win"))
            form_strip.append(won)
            if is_rad:
                rad_g += 1
                rad_w += 1 if won else 0
            else:
                dire_g += 1
                dire_w += 1 if won else 0

            k, d, a = m.get("kills", 0), m.get("deaths", 0), m.get("assists", 0)
            gpm, xpm = m.get("gold_per_min", 0), m.get("xp_per_min", 0)
            sum_k += k
            sum_d += d
            sum_a += a
            sum_gpm += gpm
            sum_xpm += xpm

            if idx < 10:
                hid = m.get("hero_id", 0)
                recent_rows.append({
                    "hero_img": _file_uri(self.assets.get_hero_path(hid)),
                    "hero_name": self.assets.get_hero_display_name(hid),
                    "duration": _fmt_time(m.get("duration", 0)),
                    "match_id": m.get("match_id", ""),
                    "kda": f"{k}/{d}/{a}",
                    "gpm": gpm,
                    "xpm": xpm,
                    "won": won,
                })

        n = max(len(recent), 1)
        wins = sum(1 for x in form_strip if x)
        losses = len(form_strip) - wins
        win_rate = round((wins / n) * 100, 1)

        # Current streak
        streak = 0
        streak_win = True
        if form_strip:
            streak_win = form_strip[0]
            for res in form_strip:
                if res == streak_win:
                    streak += 1
                else:
                    break
        streak_text = f"🔥 {streak} WIN STREAK" if streak_win else f"❄️ {streak} LOSS STREAK"

        html1 = self.env.get_template("slide_profile_overview.html").render(
            persona_name=persona_name,
            avatar=avatar,
            player_id=player_id,
            streak_win=streak_win,
            streak_text=streak_text,
            win_rate=win_rate,
            wins=wins,
            losses=losses,
            avg_k=round(sum_k / n, 1),
            avg_d=round(sum_d / n, 1),
            avg_a=round(sum_a / n, 1),
            kda_ratio=round((sum_k + sum_a) / max(sum_d, 1), 2),
            avg_gpm=int(round(sum_gpm / n)),
            avg_xpm=int(round(sum_xpm / n)),
            rad_wr=round((rad_w / max(rad_g, 1)) * 100, 1),
            rad_record=f"{rad_w}W - {rad_g - rad_w}L",
            dire_wr=round((dire_w / max(dire_g, 1)) * 100, 1),
            dire_record=f"{dire_w}W - {dire_g - dire_w}L",
            form_strip=form_strip,
            recent_rows=recent_rows,
        )

        # Slide 2: Top Signature Heroes & Party Peers
        top_heroes = []
        for h in (bundle.get("heroes") or [])[:8]:
            games = int(h.get("games") or 0)
            if games <= 0:
                continue
            hw = int(h.get("win") or 0)
            hid = int(h.get("hero_id") or 0)
            top_heroes.append({
                "hero_img": _file_uri(self.assets.get_hero_path(hid)),
                "name": self.assets.get_hero_display_name(hid),
                "games": games,
                "wins": hw,
                "losses": games - hw,
                "wr": round((hw / games) * 100, 1),
            })

        top_peers = []
        for pr in (bundle.get("peers") or [])[:8]:
            games = int(pr.get("with_games") or pr.get("games") or 0)
            if games <= 0:
                continue
            pw = int(pr.get("with_win") or pr.get("win") or 0)
            top_peers.append({
                "avatar": pr.get("avatarfull") or pr.get("avatar") or "",
                "name": pr.get("personaname") or f"Player {pr.get('account_id', '')}",
                "games": games,
                "wins": pw,
                "losses": games - pw,
                "wr": round((pw / games) * 100, 1),
            })

        html2 = self.env.get_template("slide_profile_heroes.html").render(
            persona_name=persona_name,
            player_id=player_id,
            top_heroes=top_heroes,
            top_peers=top_peers,
        )

        return [
            await self._render_html(html1, "_render_prof1.html"),
            await self._render_html(html2, "_render_prof2.html"),
        ]

    # ---------- Patch Meta Cards (Per-Rank, Top 5 Per Position: STRATZ Exact Role + OpenDota Fallback) ----------

    async def render_rank_meta(
        self,
        hero_stats: List[Dict[str, Any]],
        rank_key: str = "divine",
        slide_label: str = "",
        stratz_pos_data: Optional[Dict[int, List[Dict[str, Any]]]] = None,
    ) -> io.BytesIO:
        rank = dict(RANK_BRACKETS.get(rank_key, RANK_BRACKETS["divine"]))
        hero_name_by_id = {
            int(h.get("id") or 0): h.get("localized_name") or self.assets.get_hero_display_name(int(h.get("id") or 0))
            for h in (hero_stats or [])
        }

        def style_wr(wr: float) -> tuple[str, str, float]:
            bar_pct = round(max(12.0, min(100.0, ((wr - 44.0) / 16.0) * 100.0)), 1)
            if wr >= 54.0:
                return "wr-high", "#4ade80", bar_pct
            if wr >= 51.0:
                return "wr-good", "#fbbf24", bar_pct
            return "wr-mid", "#64748b", bar_pct

        def fmt_count(p: int, pr: Optional[float] = None, bans: int = 0) -> str:
            if rank["key"] == "pro":
                return f"{p}p / {bans}b"
            c_str = f"{p / 1000:.1f}K" if p >= 1000 else str(p)
            if pr is not None:
                return f"{c_str} • {pr:.1f}% PR"
            return f"{c_str} picks"

        positions_ctx = []
        all_pos_entries: List[Dict[str, Any]] = []
        most_picked: List[Dict[str, Any]] = []

        if stratz_pos_data and any(stratz_pos_data.values()):
            # Exact STRATZ Role-Queue Per-Rank x Per-Position stats (Last 7 Days)
            data_source_note = "STRATZ Exact Role-Queue Data (Last 7 Days) • Ranked All Pick • Pos 1–5"
            hero_totals: Dict[int, List[int]] = {}  # hid -> [matches, wins]

            for pm in POSITIONS_META:
                pos_num = pm["pos"]
                rows = stratz_pos_data.get(pos_num) or []
                total_pos_matches = sum(int(x.get("matchCount") or 0) for x in rows)
                # Accumulate overall picks per hero across all 5 positions
                for x in rows:
                    hid = int(x.get("heroId") or 0)
                    mc = int(x.get("matchCount") or 0)
                    wc = int(x.get("winCount") or 0)
                    if hid:
                        cur = hero_totals.setdefault(hid, [0, 0])
                        cur[0] += mc
                        cur[1] += wc

                # Threshold: >= 1% position pick rate (min 200 matches) + Bayesian Meta Score (WR x Volume)
                min_mc = max(200, int(total_pos_matches * 0.01))
                filtered = [x for x in rows if int(x.get("matchCount") or 0) >= min_mc]
                if len(filtered) < 5:
                    filtered = [x for x in rows if int(x.get("matchCount") or 0) >= 30]

                entries = []
                for x in filtered:
                    hid = int(x.get("heroId") or 0)
                    mc = int(x.get("matchCount") or 0)
                    wc = int(x.get("winCount") or 0)
                    wr = round((wc / max(mc, 1)) * 100, 1)
                    pr = (mc / max(total_pos_matches / 2.0, 1.0)) * 100.0
                    meta_score = compute_meta_score(wc, mc, total_pos_matches)
                    wr_cls, bar_color, bar_pct = style_wr(wr)
                    entries.append({
                        "id": hid,
                        "hero_img": _file_uri(self.assets.get_hero_path(hid)),
                        "name": hero_name_by_id.get(hid) or self.assets.get_hero_display_name(hid),
                        "picks": mc,
                        "picks_str": fmt_count(mc, pr=pr),
                        "wr": wr,
                        "meta_score": meta_score,
                        "wr_cls": wr_cls,
                        "bar_pct": bar_pct,
                        "bar_color": bar_color,
                    })

                top5 = sorted(entries, key=lambda e: (e["meta_score"], e["picks"]), reverse=True)[:5]
                all_pos_entries.extend(top5)
                positions_ctx.append({
                    **pm,
                    "top1": top5[0] if top5 else None,
                    "rest": top5[1:5],
                })

            for hid, (mc, wc) in sorted(hero_totals.items(), key=lambda kv: kv[1][0], reverse=True)[:5]:
                wr = round((wc / max(mc, 1)) * 100, 1)
                most_picked.append({
                    "hero_img": _file_uri(self.assets.get_hero_path(hid)),
                    "name": hero_name_by_id.get(hid) or self.assets.get_hero_display_name(hid),
                    "picks_str": fmt_count(mc),
                    "wr": wr,
                })
            mvp_hero = max(all_pos_entries, key=lambda x: (x["meta_score"], x["picks"])) if all_pos_entries else None

        else:
            # OpenDota Fallback (also used for Pro Scene)
            data_source_note = "OpenDota Live Patch Statistics • Pos 1 Carry • Pos 2 Mid • Pos 3 Offlane • Pos 4 & 5 Support"
            pick_key = rank["pick_key"]
            win_key = rank["win_key"]
            min_picks = rank["min_picks"]

            if rank["key"] == "immortal" and not any(int(h.get("8_pick") or 0) >= 100 for h in hero_stats):
                pick_key, win_key, rank["name"] = "7_pick", "7_win", "DIVINE+"

            eligible = [h for h in hero_stats if int(h.get(pick_key) or 0) >= min_picks]
            if len(eligible) < 25:
                eligible = [h for h in hero_stats if int(h.get(pick_key) or 0) > 0]
            total_od_picks = sum(int(h.get(pick_key) or 0) for h in eligible)

            def build_od_entry(h: Dict[str, Any]) -> Dict[str, Any]:
                picks = int(h.get(pick_key) or 0)
                wins = int(h.get(win_key) or 0)
                bans = int(h.get("pro_ban") or 0)
                wr = round((wins / max(picks, 1)) * 100, 1)
                wr_cls, bar_color, bar_pct = style_wr(wr)
                hid = int(h.get("id") or 0)
                return {
                    "id": hid,
                    "hero_img": _file_uri(self.assets.get_hero_path(hid)),
                    "name": h.get("localized_name") or self.assets.get_hero_display_name(hid),
                    "picks": picks,
                    "picks_str": fmt_count(picks, bans=bans),
                    "wr": wr,
                    "meta_score": compute_meta_score(wins, picks, total_od_picks),
                    "wr_cls": wr_cls,
                    "bar_pct": bar_pct,
                    "bar_color": bar_color,
                }

            all_entries = [build_od_entry(h) for h in eligible]
            mvp_hero = max(all_entries, key=lambda x: (x["meta_score"], x["picks"])) if all_entries else None
            most_picked = sorted(all_entries, key=lambda x: x["picks"], reverse=True)[:5]

            for pm in POSITIONS_META:
                pos_num = pm["pos"]
                pos_heroes = [h for h in eligible if get_hero_positions(h)[0] == pos_num]
                pos_entries = sorted(
                    [build_od_entry(h) for h in pos_heroes],
                    key=lambda x: (x["meta_score"], x["picks"]),
                    reverse=True,
                )[:5]
                positions_ctx.append({
                    **pm,
                    "top1": pos_entries[0] if pos_entries else None,
                    "rest": pos_entries[1:5],
                })

        for p_item in positions_ctx:
            r_svg = PROJECT_ROOT / "docs" / "assets" / "roles" / f"pos{p_item['pos']}.svg"
            p_item["role_icon_uri"] = _file_uri(str(r_svg)) if r_svg.exists() else ""

        medal_file = PROJECT_ROOT / "docs" / "assets" / "ranks" / f"{rank['key']}.png"
        rank_medal_uri = _file_uri(str(medal_file)) if medal_file.exists() else ""

        html = self.env.get_template("slide_meta.html").render(
            rank=rank,
            rank_medal_uri=rank_medal_uri,
            data_source_note=data_source_note,
            mvp_hero=mvp_hero,
            slide_label=slide_label,
            positions=positions_ctx,
            most_picked=most_picked,
        )
        return await self._render_html(html, f"_render_meta_{rank['key']}.html")

    async def render_all_ranks_meta_carousel(
        self,
        hero_stats: List[Dict[str, Any]],
        stratz_by_rank: Optional[Dict[str, Optional[Dict[int, List[Dict[str, Any]]]]]] = None,
    ) -> List[io.BytesIO]:
        slides: List[io.BytesIO] = []
        total = len(ORDERED_PUB_RANKS)
        stratz_map = stratz_by_rank or {}
        for idx, rkey in enumerate(ORDERED_PUB_RANKS, start=1):
            slides.append(
                await self.render_rank_meta(
                    hero_stats,
                    rank_key=rkey,
                    slide_label=f"Slide {idx}/{total}",
                    stratz_pos_data=stratz_map.get(rkey),
                )
            )
        return slides

    async def render_meta_card(self, hero_stats: List[Dict[str, Any]]) -> io.BytesIO:
        return await self.render_rank_meta(hero_stats, rank_key="divine")
