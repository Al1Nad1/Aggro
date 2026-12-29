import re
from typing import Dict, Any
from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton

BUTTONS: Dict[str, Dict[str, str]] = {
    "en": {
        "pro_latest": "🏆 Latest Pro Match",
        "personal_latest": "🎮 My Latest Match",
        "profile": "👤 My Profile",
        "analyze": "🔎 Analyze Match",
        "meta": "📊 Patch Meta",
        "tournaments": "📅 Tier 1 Events",
        "pro_start": "▶️ Start Pro Alerts",
        "personal_start": "▶️ Start My Alerts",
        "pro_stop": "⏹ Stop Pro Alerts",
        "personal_stop": "⏹ Stop My Alerts",
        "filters": "🎯 Filters",
        "lang_switch": "🌐 فارسی / English",
    },
    "fa": {
        "pro_latest": "🏆 آخرین بازی پرو",
        "personal_latest": "🎮 آخرین بازی من",
        "profile": "👤 پروفایل من",
        "analyze": "🔎 آنالیز بازی",
        "meta": "📊 متای پچ",
        "tournaments": "📅 تورنمنت‌های Tier 1",
        "pro_start": "▶️ شروع اعلان پرو",
        "personal_start": "▶️ شروع اعلان من",
        "pro_stop": "⏹ توقف اعلان پرو",
        "personal_stop": "⏹ توقف اعلان من",
        "filters": "🎯 فیلترها",
        "lang_switch": "🌐 فارسی / English",
    },
}

TEXTS: Dict[str, Dict[str, str]] = {
    "en": {
        "welcome": (
            "🎮 <b>Dota 2 Tracker Online</b>\n\n"
            "Tap any menu button below to get swipeable multi-slide match carousels, player profiles, and patch meta.\n"
            "Commands: <code>/pro_latest</code>, <code>/test</code>, <code>/profile</code>, <code>/player &lt;id&gt;</code>, <code>/analyze &lt;match_id&gt;</code>, <code>/meta</code>\n"
            "🌐 <b>24/7 Web &amp; Mobile App:</b> https://al1nad1.github.io/D2-MegaTracker/\n\n"
            "Switch language anytime with <b>🌐 فارسی / English</b>."
        ),
        "lang_changed": "🌐 Language switched to <b>English</b>.",
        "pro_started": "✅ Subscribed to Tier 1 Tournament alerts (every 60s). New finished matches will be sent as swipeable carousels.",
        "pro_stopped": "🛑 Unsubscribed from Tier 1 Tournament alerts.",
        "pro_fetching": "🔍 Fetching latest Tier 1 match and building carousel slides...",
        "pro_none": "No recent Tier 1 match found matching your current filters.",
        "pro_fail": "Failed to fetch details for match {match_id}.",
        "tournaments_fail": "Could not fetch Tier 1 tournaments from Liquipedia right now.",
        "tournaments_header": "🏆 <b>Liquipedia Tier 1 Tournaments:</b>",
        "filters_status": "🎯 <b>Active Filters:</b>\n• Tournaments: {tournaments}\n• Teams: {teams}",
        "all_teams": "All teams",
        "all_tournaments": "All Tier 1 tournaments",
        "btn_add_team": "➕ Filter Team",
        "btn_add_tournament": "➕ Filter Tournament",
        "btn_clear_filters": "🧹 Clear Filters",
        "ask_team": "✍️ Send the <b>team name</b> you want to filter (e.g. <code>Liquid</code>):",
        "ask_tournament": "✍️ Send the <b>tournament name</b> you want to filter (e.g. <code>BLAST</code>):",
        "ask_match_id": "🔎 Send any <b>Dota 2 Match ID</b> to analyze (e.g. <code>9110755125</code>):",
        "ask_player_id": "👤 Send any <b>Steam32 Player ID</b> to inspect:",
        "invalid_id": "⚠️ Please send numbers only (e.g. <code>9110755125</code>).",
        "added_team": "✅ Added team filter: <code>{query}</code>",
        "added_tournament": "✅ Added tournament filter: <code>{query}</code>",
        "cleared_filters": "🧹 All filters cleared. Tracking all Tier 1 tournaments &amp; teams.",
        "personal_no_id": "TARGET_PLAYER_ID is not configured in .env.",
        "personal_fetching": "🔍 Fetching your latest match and building carousel slides...",
        "personal_conn_err": "Could not fetch match list (Connection Timeout or Busy).",
        "personal_fail": "Failed to get match details.",
        "personal_started": "✅ Personal match monitoring started for player <code>{player_id}</code> (every {interval}s).",
        "personal_stopped": "🛑 Personal match monitoring stopped.",
        "analyze_fetching": "🔎 Analyzing match <code>{match_id}</code> and building carousel slides...",
        "profile_fetching": "👤 Loading profile, 20-game form, heroes &amp; peers for <code>{player_id}</code>...",
        "profile_fail": "Could not fetch player profile for ID <code>{player_id}</code>.",
        "meta_fetching": "📊 Loading current Patch Meta (Top 5 per Position)...",
        "meta_choose_rank": "📊 <b>Choose a Rank Bracket</b> for <b>STRATZ Exact Top 5 Heroes</b> in every position (Pos 1–5), or get all 8 ranks as a swipeable carousel:",
        "meta_rendering_all": "📚 Rendering all 8 Rank Meta slides (Herald → Immortal) with exact Role-Queue stats...",
        "meta_fail": "Could not fetch hero meta stats from OpenDota right now.",
        "unknown_input": "Tap any button from the menu below, or send a Match ID via <b>🔎 Analyze Match</b>.",
    },
    "fa": {
        "welcome": (
            "🎮 <b>ربات دوتا ۲ آماده است</b>\n\n"
            "از دکمه‌های منوی پایین برای دریافت اسلایدهای کاروسل بازی‌ها، پروفایل بازیکن و متای پچ استفاده کنید.\n"
            "دستورات: <code>/pro_latest</code>، <code>/test</code>، <code>/profile</code>، <code>/analyze &lt;match_id&gt;</code>، <code>/meta</code>\n"
            "🌐 <b>وب‌اپ ۲۴ ساعته موبایل و مرورگر:</b> https://al1nad1.github.io/D2-MegaTracker/\n\n"
            "برای تغییر زبان دکمه <b>🌐 فارسی / English</b> را بزنید."
        ),
        "lang_changed": "🌐 زبان ربات به <b>فارسی</b> تغییر کرد.",
        "pro_started": "✅ اعلان خودکار مسابقات Tier 1 فعال شد (هر ۶۰ ثانیه). بازی‌های جدید به صورت کاروسل ارسال می‌شوند.",
        "pro_stopped": "🛑 اعلان خودکار مسابقات Tier 1 متوقف شد.",
        "pro_fetching": "🔍 در حال دریافت آخرین بازی Tier 1 و ساخت اسلایدها...",
        "pro_none": "هیچ بازی Tier 1 جدیدی مطابق فیلترهای شما پیدا نشد.",
        "pro_fail": "دریافت جزئیات بازی {match_id} ناموفق بود.",
        "tournaments_fail": "دریافت لیست تورنمنت‌های Tier 1 از Liquipedia انجام نشد.",
        "tournaments_header": "🏆 <b>تورنمنت‌های Tier 1 در Liquipedia:</b>",
        "filters_status": "🎯 <b>فیلترهای فعال:</b>\n• تورنمنت‌ها: {tournaments}\n• تیم‌ها: {teams}",
        "all_teams": "همه تیم‌ها",
        "all_tournaments": "همه تورنمنت‌های Tier 1",
        "btn_add_team": "➕ افزودن فیلتر تیم",
        "btn_add_tournament": "➕ افزودن فیلتر تورنمنت",
        "btn_clear_filters": "🧹 پاک کردن فیلترها",
        "ask_team": "✍️ نام <b>تیم</b> مورد نظر را بنویسید (مثلاً <code>Liquid</code>):",
        "ask_tournament": "✍️ نام <b>تورنمنت</b> مورد نظر را بنویسید (مثلاً <code>BLAST</code>):",
        "ask_match_id": "🔎 شناسه <b>Match ID</b> مورد نظر را ارسال کنید (مثلاً <code>9110755125</code>):",
        "ask_player_id": "👤 شناسه <b>Steam32 ID</b> بازیکن را ارسال کنید:",
        "invalid_id": "⚠️ لطفاً فقط عدد ارسال کنید (مثلاً <code>9110755125</code>).",
        "added_team": "✅ فیلتر تیم اضافه شد: <code>{query}</code>",
        "added_tournament": "✅ فیلتر تورنمنت اضافه شد: <code>{query}</code>",
        "cleared_filters": "🧹 تمام فیلترها پاک شدند. همه تیم‌ها و تورنمنت‌های Tier 1 دنبال می‌شوند.",
        "personal_no_id": "شناسه TARGET_PLAYER_ID در فایل .env تنظیم نشده است.",
        "personal_fetching": "🔍 در حال دریافت آخرین بازی شما و ساخت اسلایدها...",
        "personal_conn_err": "دریافت لیست بازی‌ها ناموفق بود (تایم‌اوت یا شلوغی سرور).",
        "personal_fail": "دریافت جزئیات بازی ناموفق بود.",
        "personal_started": "✅ پایش خودکار بازی‌های شخصی برای شناسه <code>{player_id}</code> فعال شد (هر {interval} ثانیه).",
        "personal_stopped": "🛑 پایش خودکار بازی‌های شخصی متوقف شد.",
        "analyze_fetching": "🔎 در حال آنالیز بازی <code>{match_id}</code> و ساخت اسلایدها...",
        "profile_fetching": "👤 در حال دریافت پروفایل، فرم ۲۰ بازی اخیر و دوستان برای <code>{player_id}</code>...",
        "profile_fail": "دریافت پروفایل بازیکن <code>{player_id}</code> ناموفق بود.",
        "meta_fetching": "📊 در حال دریافت متای فعلی پچ (۵ هیروی برتر هر پست)...",
        "meta_choose_rank": "📊 <b>رنک مورد نظر را انتخاب کنید</b> تا ۵ هیروی برتر هر پست (Pos 1 تا Pos 5) با آمار دقیق STRATZ نمایش داده شود، یا همه ۸ رنک را به صورت کاروسل دریافت کنید:",
        "meta_rendering_all": "📚 در حال ساخت کاروسل ۸ اسلایدی تمام رنک‌ها (Herald تا Immortal)...",
        "meta_fail": "دریافت آمار متای هیروها از OpenDota انجام نشد.",
        "unknown_input": "لطفاً از دکمه‌های منوی پایین استفاده کنید یا از <b>🔎 آنالیز بازی</b> استفاده کنید.",
    },
}


def _normalize_btn(text: str) -> str:
    """Strips Unicode variation selectors & normalizes whitespace for reliable cross-client button matching."""
    cleaned = (text or "").replace("\ufe0f", "").replace("\u200d", "").strip()
    return re.sub(r"\s+", " ", cleaned).lower()


def t(lang: str, key: str, **kwargs: Any) -> str:
    locale = lang if lang in TEXTS else "en"
    template = TEXTS[locale].get(key, TEXTS["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template


def build_main_keyboard(lang: str) -> ReplyKeyboardMarkup:
    b = BUTTONS[lang if lang in BUTTONS else "en"]
    keyboard = [
        [b["pro_latest"], b["personal_latest"]],
        [b["profile"], b["analyze"]],
        [b["meta"], b["tournaments"]],
        [b["pro_start"], b["personal_start"]],
        [b["pro_stop"], b["personal_stop"]],
        [b["filters"], b["lang_switch"]],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, is_persistent=True)


def build_filters_inline_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t(lang, "btn_add_team"), callback_data="filter_add_team"),
            InlineKeyboardButton(t(lang, "btn_add_tournament"), callback_data="filter_add_tournament"),
        ],
        [InlineKeyboardButton(t(lang, "btn_clear_filters"), callback_data="filter_clear")],
    ])


def build_meta_ranks_inline_keyboard(lang: str) -> InlineKeyboardMarkup:
    all_lbl = "📚 کاروسل همه رنک‌ها (۸ اسلاید)" if lang == "fa" else "📚 All 8 Ranks Carousel"
    pro_lbl = "🏆 مسابقات پرو" if lang == "fa" else "🏆 Pro Scene"
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🥉 Herald", callback_data="meta_rank:herald"),
            InlineKeyboardButton("🛡️ Guardian", callback_data="meta_rank:guardian"),
            InlineKeyboardButton("⚔️ Crusader", callback_data="meta_rank:crusader"),
            InlineKeyboardButton("🏛️ Archon", callback_data="meta_rank:archon"),
        ],
        [
            InlineKeyboardButton("🌟 Legend", callback_data="meta_rank:legend"),
            InlineKeyboardButton("💎 Ancient", callback_data="meta_rank:ancient"),
            InlineKeyboardButton("👑 Divine", callback_data="meta_rank:divine"),
            InlineKeyboardButton("🔥 Immortal", callback_data="meta_rank:immortal"),
        ],
        [
            InlineKeyboardButton(pro_lbl, callback_data="meta_rank:pro"),
            InlineKeyboardButton(all_lbl, callback_data="meta_rank:all"),
        ],
    ])


def match_button_action(text: str) -> str:
    """Maps either an English or Persian keyboard button label to an internal action key."""
    norm_in = _normalize_btn(text)
    if not norm_in:
        return ""
    for locale_buttons in BUTTONS.values():
        for action, label in locale_buttons.items():
            if norm_in == _normalize_btn(label):
                return action
    return ""
