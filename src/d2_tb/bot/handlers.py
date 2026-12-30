import asyncio
import html
import io
from typing import Dict, List, Optional
from telegram import Update, InputMediaPhoto, Bot
from telegram.ext import ContextTypes
from d2_tb.config import Config, logger
from d2_tb.clients.opendota import OpenDotaClient
from d2_tb.clients.stratz import StratzClient
from d2_tb.rendering.scorecard import ScorecardRenderer
from d2_tb.storage.state import StateManager
from d2_tb.bot.i18n import (
    t,
    build_main_keyboard,
    build_filters_inline_keyboard,
    build_meta_ranks_inline_keyboard,
    match_button_action,
)
from d2_tb.rendering.meta_roles import RANK_BRACKETS, ORDERED_PUB_RANKS


def build_pro_caption(details: dict, lang: str = "en", slide_count: int = 1) -> str:
    league = (details.get("league") or {}).get("name") or ("تورنمنت Tier 1" if lang == "fa" else "Tier 1 Tournament")
    rad = (details.get("radiant_team") or {}).get("name") or details.get("radiant_name") or "Radiant"
    dire = (details.get("dire_team") or {}).get("name") or details.get("dire_name") or "Dire"
    r_score = details.get("radiant_score", 0)
    d_score = details.get("dire_score", 0)
    winner = rad if details.get("radiant_win") else dire
    duration = int(details.get("duration", 0) or 0)
    dur_str = f"{duration // 60}:{duration % 60:02d}"
    mid = details.get("match_id", "")
    slide_hint = f"\n🖼 {slide_count} اسلاید — برای دیدن آمار بیشتر ورق بزنید 👉" if (lang == "fa" and slide_count > 1) else (
        f"\n🖼 {slide_count} slides — swipe for Gold/XP graph, Benchmarks & Item Timings 👉" if slide_count > 1 else ""
    )

    if lang == "fa":
        return (
            f"🏆 {league}\n"
            f"⚔️ {rad} ({r_score}) مقابل ({d_score}) {dire}\n"
            f"✅ برنده: {winner} | ⏱ {dur_str}\n"
            f"🆔 شناسه بازی: {mid}{slide_hint}"
        )
    return (
        f"🏆 {league}\n"
        f"⚔️ {rad} ({r_score}) vs ({d_score}) {dire}\n"
        f"✅ Winner: {winner} | ⏱ {dur_str}\n"
        f"🆔 Match {mid}{slide_hint}"
    )


def build_personal_caption(details: dict, player_id: int, lang: str = "en", slide_count: int = 1) -> str:
    players = details.get("players", [])
    p = next((x for x in players if x.get("account_id") == int(player_id)), None)
    duration = int(details.get("duration", 0) or 0)
    dur_str = f"{duration // 60}:{duration % 60:02d}"
    mid = details.get("match_id", "")
    slide_hint = f"\n🖼 {slide_count} اسلاید — برای دیدن آنالیز کامل ورق بزنید 👉" if (lang == "fa" and slide_count > 1) else (
        f"\n🖼 {slide_count} slides — swipe for full analytics 👉" if slide_count > 1 else ""
    )

    if not p:
        return f"🎮 {'بازی شخصی' if lang == 'fa' else 'Personal Match'}\n⏱ {dur_str} | 🆔 {mid}{slide_hint}"

    is_rad = p.get("player_slot", 0) < 128
    won = (is_rad and details.get("radiant_win")) or (not is_rad and not details.get("radiant_win"))
    k, d, a = p.get("kills", 0), p.get("deaths", 0), p.get("assists", 0)
    gpm, xpm = p.get("gold_per_min", 0), p.get("xp_per_min", 0)

    if lang == "fa":
        outcome = "🏆 پیروزی" if won else "💀 شکست"
        return (
            f"{outcome}\n"
            f"⚔️ آمار KDA: {k}/{d}/{a} | 💰 GPM {gpm} / XPM {xpm}\n"
            f"⏱ {dur_str} | 🆔 شناسه بازی: {mid}{slide_hint}"
        )

    outcome = "🏆 VICTORY" if won else "💀 DEFEAT"
    return (
        f"{outcome}\n"
        f"⚔️ KDA: {k}/{d}/{a} | 💰 GPM {gpm} / XPM {xpm}\n"
        f"⏱ {dur_str} | 🆔 Match {mid}{slide_hint}"
    )


async def send_carousel(bot: Bot, chat_id: int, slides: List[io.BytesIO], caption: str) -> None:
    """Sends 1 image via send_photo or 2..10 images as a native swipeable Telegram Media Group."""
    if not slides:
        return
    if len(slides) == 1:
        slides[0].seek(0)
        await bot.send_photo(chat_id=chat_id, photo=slides[0], caption=caption)
        return

    media = []
    for idx, buf in enumerate(slides[:10]):
        buf.seek(0)
        media.append(InputMediaPhoto(media=buf, caption=caption if idx == 0 else None))
    await bot.send_media_group(chat_id=chat_id, media=media)


class BotHandlers:
    """Telegram command, bilingual button-menu, and inline-callback handlers."""

    def __init__(
        self,
        state: StateManager,
        opendota: OpenDotaClient,
        renderer: ScorecardRenderer,
        stratz: Optional[StratzClient] = None,
    ):
        self.state = state
        self.opendota = opendota
        self.renderer = renderer
        self.stratz = stratz or StratzClient()
        self._pending_input: Dict[int, str] = {}

    def _lang(self, chat_id: int) -> str:
        return self.state.get_chat_lang(chat_id)

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        await update.message.reply_text(
            t(lang, "welcome"),
            parse_mode="HTML",
            reply_markup=build_main_keyboard(lang),
        )

    async def toggle_language(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        new_lang = "fa" if self._lang(chat_id) == "en" else "en"
        self.state.set_chat_lang(chat_id, new_lang)
        await update.message.reply_text(
            t(new_lang, "lang_changed"),
            parse_mode="HTML",
            reply_markup=build_main_keyboard(new_lang),
        )

    async def pro_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        self.state.add_pro_chat(chat_id)
        await update.message.reply_text(
            t(lang, "pro_started"), parse_mode="HTML", reply_markup=build_main_keyboard(lang)
        )

    async def pro_stop(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        self.state.remove_pro_chat(chat_id)
        await update.message.reply_text(
            t(lang, "pro_stopped"), parse_mode="HTML", reply_markup=build_main_keyboard(lang)
        )

    async def pro_latest(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        await update.message.reply_text(t(lang, "pro_fetching"), parse_mode="HTML")

        filters = self.state.get_filters()
        summary = await self.opendota.get_latest_tier1_match(
            tournament_filters=filters["tournaments"],
            team_filters=filters["teams"],
        )
        if not summary:
            await update.message.reply_text(t(lang, "pro_none"))
            return

        details = await self.opendota.get_match_details(summary["match_id"])
        if not details:
            await update.message.reply_text(t(lang, "pro_fail", match_id=summary["match_id"]))
            return

        slides = await self.renderer.render_match_carousel(details)
        await send_carousel(context.bot, chat_id, slides, build_pro_caption(details, lang, len(slides)))

    async def list_tournaments(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        t1 = await self.opendota.liquipedia.get_tier1_tournaments(force_refresh=True)
        if not t1:
            await update.message.reply_text(t(lang, "tournaments_fail"))
            return
        lines = [t(lang, "tournaments_header")] + [f"• {html.escape(item['name'])}" for item in t1[:20]]
        await update.message.reply_text("\n".join(lines), parse_mode="HTML")

    async def filter_team(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        query = " ".join(context.args).strip() if context.args else ""
        if not query:
            self._pending_input[chat_id] = "team"
            await update.message.reply_text(t(lang, "ask_team"), parse_mode="HTML")
            return
        self.state.add_team_filter(query)
        await update.message.reply_text(t(lang, "added_team", query=html.escape(query)), parse_mode="HTML")

    async def filter_tournament(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        query = " ".join(context.args).strip() if context.args else ""
        if not query:
            self._pending_input[chat_id] = "tournament"
            await update.message.reply_text(t(lang, "ask_tournament"), parse_mode="HTML")
            return
        self.state.add_tournament_filter(query)
        await update.message.reply_text(t(lang, "added_tournament", query=html.escape(query)), parse_mode="HTML")

    async def show_filters(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        f = self.state.get_filters()
        teams = html.escape(", ".join(f["teams"])) if f["teams"] else t(lang, "all_teams")
        tournaments = html.escape(", ".join(f["tournaments"])) if f["tournaments"] else t(lang, "all_tournaments")
        await update.message.reply_text(
            t(lang, "filters_status", tournaments=tournaments, teams=teams),
            parse_mode="HTML",
            reply_markup=build_filters_inline_keyboard(lang),
        )

    async def clear_filters(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        self.state.clear_filters()
        await update.message.reply_text(t(lang, "cleared_filters"), parse_mode="HTML")

    async def personal_test(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        if not Config.PLAYER_ID or not Config.PLAYER_ID.isdigit():
            await update.message.reply_text(t(lang, "personal_no_id"))
            return

        await update.message.reply_text(t(lang, "personal_fetching"))
        latest = await self.opendota.get_latest_personal_match(Config.PLAYER_ID)
        if not latest:
            await update.message.reply_text(t(lang, "personal_conn_err"))
            return

        mid = int(latest["match_id"])
        details = await self.opendota.get_match_details(mid)
        if not details:
            await update.message.reply_text(t(lang, "personal_fail"))
            return

        if not details.get("radiant_gold_adv"):
            await self.opendota.request_parse(mid)

        pid = int(Config.PLAYER_ID)
        slides = await self.renderer.render_match_carousel(details, highlight_player_id=pid)
        await send_carousel(context.bot, chat_id, slides, build_personal_caption(details, pid, lang, len(slides)))

    async def start_monitoring(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        if not Config.PLAYER_ID or not Config.PLAYER_ID.isdigit():
            await update.message.reply_text(t(lang, "personal_no_id"))
            return
        self.state.add_personal_chat(chat_id)
        await update.message.reply_text(
            t(lang, "personal_started", player_id=Config.PLAYER_ID, interval=Config.POLL_INTERVAL),
            parse_mode="HTML",
            reply_markup=build_main_keyboard(lang),
        )

    async def stop_monitoring(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        self.state.remove_personal_chat(chat_id)
        await update.message.reply_text(
            t(lang, "personal_stopped"), parse_mode="HTML", reply_markup=build_main_keyboard(lang)
        )

    async def analyze_match(self, update: Update, context: ContextTypes.DEFAULT_TYPE, match_id_str: str = "") -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        raw = match_id_str or (" ".join(context.args).strip() if context.args else "")
        if not raw:
            self._pending_input[chat_id] = "analyze"
            await update.message.reply_text(t(lang, "ask_match_id"), parse_mode="HTML")
            return
        if not raw.isdigit():
            await update.message.reply_text(t(lang, "invalid_id"), parse_mode="HTML")
            return

        mid = int(raw)
        await update.message.reply_text(t(lang, "analyze_fetching", match_id=mid), parse_mode="HTML")
        details = await self.opendota.get_match_details(mid)
        if not details:
            await update.message.reply_text(t(lang, "pro_fail", match_id=mid))
            return

        if not details.get("radiant_gold_adv"):
            await self.opendota.request_parse(mid)

        pid = int(Config.PLAYER_ID) if (Config.PLAYER_ID and Config.PLAYER_ID.isdigit()) else None
        slides = await self.renderer.render_match_carousel(details, highlight_player_id=pid)
        await send_carousel(context.bot, chat_id, slides, build_pro_caption(details, lang, len(slides)))

    async def player_profile(self, update: Update, context: ContextTypes.DEFAULT_TYPE, player_id_str: str = "") -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        raw = player_id_str or (" ".join(context.args).strip() if context.args else "") or Config.PLAYER_ID
        if not raw or not raw.isdigit():
            self._pending_input[chat_id] = "player"
            await update.message.reply_text(t(lang, "ask_player_id"), parse_mode="HTML")
            return

        await update.message.reply_text(t(lang, "profile_fetching", player_id=raw), parse_mode="HTML")
        bundle = await self.opendota.get_player_bundle(raw)
        if not bundle:
            await update.message.reply_text(t(lang, "profile_fail", player_id=raw), parse_mode="HTML")
            return

        slides = await self.renderer.render_player_carousel(bundle)
        name = ((bundle.get("profile") or {}).get("profile") or {}).get("personaname") or f"Player {raw}"
        cap = (
            f"👤 {name} (ID: {raw})\n🖼 ۲ اسلاید: فرم ۲۰ بازی اخیر + هیروهای برتر و دوستان 👉"
            if lang == "fa"
            else f"👤 {name} (ID: {raw})\n🖼 2 slides: 20-Game Form + Top Heroes & Party Peers 👉"
        )
        await send_carousel(context.bot, chat_id, slides, cap)

    async def _send_meta_for_rank(self, bot: Bot, chat_id: int, lang: str, rank_key: str) -> None:
        hero_stats = await self.opendota.get_hero_stats()
        if not hero_stats and not self.stratz.enabled:
            await bot.send_message(chat_id=chat_id, text=t(lang, "meta_fail"))
            return

        if rank_key == "all":
            stratz_by_rank = {}
            if self.stratz.enabled:
                results = await asyncio.gather(
                    *(self.stratz.get_rank_position_meta(rk) for rk in ORDERED_PUB_RANKS)
                )
                stratz_by_rank = dict(zip(ORDERED_PUB_RANKS, results))
            slides = await self.renderer.render_all_ranks_meta_carousel(hero_stats or [], stratz_by_rank=stratz_by_rank)
            cap = (
                "📊 متای ۵ هیروی برتر هر پست در تمام رنک‌ها (Herald → Immortal)\n🖼 برای دیدن هر رنک ورق بزنید 👉"
                if lang == "fa"
                else "📊 Top 5 Meta Heroes per Position across All 8 Ranks (Herald → Immortal)\n🖼 Swipe through all brackets 👉"
            )
            await send_carousel(bot, chat_id, slides, cap)
            return

        rinfo = RANK_BRACKETS.get(rank_key, RANK_BRACKETS["immortal"])
        stratz_data = await self.stratz.get_rank_position_meta(rinfo["key"]) if rinfo["key"] != "pro" else None
        img = await self.renderer.render_rank_meta(
            hero_stats or [], rank_key=rinfo["key"], stratz_pos_data=stratz_data
        )
        src_tag = " (STRATZ)" if stratz_data else " (OpenDota)"
        cap = (
            f"{rinfo['icon']} متای رنک {rinfo['name']} — ۵ هیروی برتر هر پست (Pos 1 تا Pos 5){src_tag}"
            if lang == "fa"
            else f"{rinfo['icon']} {rinfo['name']} Meta — Top 5 Heroes in Every Position (Pos 1–5){src_tag}"
        )
        await send_carousel(bot, chat_id, [img], cap)

    async def patch_meta(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        arg = (" ".join(context.args).strip().lower() if context.args else "")
        if arg in RANK_BRACKETS or arg == "all":
            msg_key = "meta_rendering_all" if arg == "all" else "meta_fetching"
            await update.message.reply_text(t(lang, msg_key), parse_mode="HTML")
            await self._send_meta_for_rank(context.bot, chat_id, lang, arg)
            return

        await update.message.reply_text(
            t(lang, "meta_choose_rank"),
            parse_mode="HTML",
            reply_markup=build_meta_ranks_inline_keyboard(lang),
        )

    async def hero_build(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Shows live STRATZ Levels, Talents & Items for any hero: /build <hero> [1-5]."""
        import json
        from d2_tb.config import PROJECT_ROOT
        from d2_tb.rendering.hero_builds import analyze_hero_build

        chat_id = update.effective_message.chat_id
        args = context.args or []
        if not args:
            await update.message.reply_text(
                "⚔️ Usage: <code>/build sven</code> or <code>/build earthshaker 4</code>\n"
                "Shows live STRATZ <b>Levels, Talents &amp; Items</b>.",
                parse_mode="HTML",
            )
            return

        pos_arg = None
        if len(args) >= 2 and args[-1] in ("1", "2", "3", "4", "5"):
            pos_arg = int(args[-1])
            hero_query = " ".join(args[:-1]).strip().lower()
        else:
            hero_query = " ".join(args).strip().lower()

        consts_path = PROJECT_ROOT / "docs" / "data" / "constants.json"
        builds_path = PROJECT_ROOT / "docs" / "data" / "builds.json"
        hero_id = None
        hero_name = None

        if consts_path.exists():
            heroes_map = json.loads(consts_path.read_text(encoding="utf-8")).get("heroes", {})
            for hid_s, hm in heroes_map.items():
                nm = (hm.get("name") or "").lower()
                sh = (hm.get("short") or "").lower()
                if nm == hero_query or sh == hero_query:
                    hero_id, hero_name = int(hid_s), hm.get("name")
                    break
            if not hero_id:
                for hid_s, hm in heroes_map.items():
                    nm = (hm.get("name") or "").lower()
                    sh = (hm.get("short") or "").lower()
                    if hero_query in nm or hero_query in sh:
                        hero_id, hero_name = int(hid_s), hm.get("name")
                        break

        if not hero_id:
            await update.message.reply_text(
                f"❌ Hero <b>{html.escape(hero_query)}</b> not found. Try e.g. <code>/build sven</code>.",
                parse_mode="HTML",
            )
            return

        build_data = None
        other_lanes = []
        if builds_path.exists():
            bjson = json.loads(builds_path.read_text(encoding="utf-8"))
            avail = bjson.get("hero_positions", {}).get(str(hero_id), [])
            chosen_p = pos_arg if (pos_arg and f"{hero_id}_{pos_arg}" in bjson.get("builds", {})) else (avail[0] if avail else None)
            if chosen_p and f"{hero_id}_{chosen_p}" in bjson.get("builds", {}):
                build_data = bjson["builds"][f"{hero_id}_{chosen_p}"]
                other_lanes = [p for p in avail if p != chosen_p]

        if not build_data and self.stratz and self.stratz.enabled:
            await update.message.reply_text(f"🔍 Fetching live STRATZ build for <b>{html.escape(hero_name)}</b>...", parse_mode="HTML")
            p_req = pos_arg or 1
            bconsts = await self.stratz.get_build_constants()
            raw_map = await self.stratz.get_hero_builds_batch([(hero_id, p_req)], bracket_basic="DIVINE_IMMORTAL")
            if bconsts and hero_id in bconsts["heroes"]:
                build_data = analyze_hero_build(
                    hero_const=bconsts["heroes"][hero_id],
                    pos=p_req,
                    raw_stats=raw_map.get((hero_id, p_req)) or {},
                    ability_map=bconsts["abilities"],
                    stratz_items=bconsts["items"],
                    od_item_components={},
                )

        if not build_data:
            await update.message.reply_text(f"❌ Could not load build for <b>{html.escape(hero_name)}</b>.", parse_mode="HTML")
            return

        sk = build_data.get("skills") or {}
        max_str = " → ".join(f"<b>{html.escape(m['key'])}</b> ({html.escape(m['name'])})" for m in (sk.get("max_order") or []))
        lvl_str = " ".join(f"<code>{x['lvl']}:{x['key']}</code>" for x in (sk.get("levels") or [])[:16])

        tal_lines = []
        for t_row in reversed(build_data.get("talents") or []):
            win_side = t_row["left"] if t_row["left"].get("rec") else t_row["right"]
            tal_lines.append(
                f"• <b>Lv {t_row['level']}:</b> {html.escape(win_side['name'])} "
                f"(<i>{win_side['pr']}% pick · {win_side['wr']}% WR</i>)"
            )

        it = build_data.get("items") or {}
        start_str = ", ".join(html.escape(x["name"]) for x in (it.get("starting") or []))
        boots_str = " / ".join(f"{html.escape(x['name'])} ({x['avg_min']}m)" for x in (it.get("boots") or []))
        core_str = " → ".join(f"<b>{html.escape(x['name'])}</b> ({x['avg_min']}m, {x['wr']}%)" for x in (it.get("core") or []))
        late_str = ", ".join(f"{html.escape(x['name'])} ({x['wr']}%)" for x in (it.get("late") or []))

        role_wr = build_data.get("role_wr")
        wr_str = f" · <b>{role_wr}% WR</b>" if role_wr else ""
        alt_str = ""
        if other_lanes:
            alt_cmds = ", ".join(f"<code>/build {html.escape(hero_name.lower())} {p}</code>" for p in other_lanes)
            alt_str = f"\n🔀 <b>Other Viable Lanes:</b> {alt_cmds}"

        msg = (
            f"⚔️ <b>{html.escape(hero_name)} — POS {build_data['pos']}</b>{wr_str}\n"
            f"<i>{html.escape(build_data.get('bracket', ''))} · {build_data.get('sample_matches', 0):,} games</i>\n\n"
            f"⚡ <b>1. LEVELS</b>\n"
            f"Max First: {max_str}\n"
            f"Order: {lvl_str}\n\n"
            f"🌟 <b>2. TALENTS</b>\n"
            + ("\n".join(tal_lines) if tal_lines else "—")
            + "\n\n"
            f"🎒 <b>3. ITEMS</b>\n"
            f"• <b>Start:</b> {start_str or '—'}\n"
            f"• <b>Boots:</b> {boots_str or '—'}\n"
            f"• <b>Core:</b> {core_str or '—'}\n"
            + (f"• <b>Late:</b> {late_str}\n" if late_str else "")
            + alt_str
        )
        await update.message.reply_text(msg, parse_mode="HTML")

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        chat_id = query.message.chat_id
        lang = self._lang(chat_id)

        if query.data == "filter_add_team":
            self._pending_input[chat_id] = "team"
            await query.message.reply_text(t(lang, "ask_team"), parse_mode="HTML")
        elif query.data == "filter_add_tournament":
            self._pending_input[chat_id] = "tournament"
            await query.message.reply_text(t(lang, "ask_tournament"), parse_mode="HTML")
        elif query.data == "filter_clear":
            self.state.clear_filters()
            await query.message.reply_text(t(lang, "cleared_filters"), parse_mode="HTML")
        elif query.data and query.data.startswith("meta_rank:"):
            rank_key = query.data.split(":", 1)[1]
            msg_key = "meta_rendering_all" if rank_key == "all" else "meta_fetching"
            await query.message.reply_text(t(lang, msg_key), parse_mode="HTML")
            await self._send_meta_for_rank(context.bot, chat_id, lang, rank_key)

    async def handle_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.message or not update.message.text:
            return
        chat_id = update.effective_message.chat_id
        lang = self._lang(chat_id)
        text = update.message.text.strip()

        action = match_button_action(text)
        if action:
            self._pending_input.pop(chat_id, None)
            logger.info(f"Button tapped by {chat_id}: {action}")
            dispatch = {
                "pro_latest": self.pro_latest,
                "personal_latest": self.personal_test,
                "profile": self.player_profile,
                "analyze": self.analyze_match,
                "meta": self.patch_meta,
                "tournaments": self.list_tournaments,
                "pro_start": self.pro_start,
                "personal_start": self.start_monitoring,
                "pro_stop": self.pro_stop,
                "personal_stop": self.stop_monitoring,
                "filters": self.show_filters,
                "lang_switch": self.toggle_language,
            }
            handler = dispatch.get(action)
            if handler:
                await handler(update, context)
            return

        pending = self._pending_input.pop(chat_id, None)
        if pending == "team":
            self.state.add_team_filter(text)
            await update.message.reply_text(t(lang, "added_team", query=html.escape(text)), parse_mode="HTML")
            return
        if pending == "tournament":
            self.state.add_tournament_filter(text)
            await update.message.reply_text(t(lang, "added_tournament", query=html.escape(text)), parse_mode="HTML")
            return
        if pending == "analyze":
            await self.analyze_match(update, context, match_id_str=text)
            return
        if pending == "player":
            await self.player_profile(update, context, player_id_str=text)
            return

        await update.message.reply_text(
            t(lang, "unknown_input"), parse_mode="HTML", reply_markup=build_main_keyboard(lang)
        )
