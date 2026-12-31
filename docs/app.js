const I18N = {
  en: {
    tagline: "Pro Matches • STRATZ Meta • Analytics",
    tab_meta: "Patch Meta",
    tab_heroes: "Heroes",
    tab_pro: "Pro Scene",
    tab_profile: "Profile",
    tab_analyze: "Analyze",
    install_app: "Install App",
    meta_title: "Per-Rank Meta — Top 5 By Position",
    heroes_title: "All Heroes & Multi-Role Builds",
    hero_search_ph: "Search hero...",
    hn_attr: "Attribute",
    hn_type: "Type",
    hn_role: "Role",
    back_btn: "Back",
    back_pro: "Pro Scene",
    pro_title: "Pro Scene",
    pro_sub: "Tier 1 Tournaments • Live Radar • OpenDota • STRATZ • Liquipedia",
    live_btn: "Live",
    pro_filter_ph: "Search tournament or team...",
    td_bracket: "Elimination Bracket",
    td_groups: "Group Stage",
    td_series: "All Series",
    td_heroes: "Hero Stats",
    td_open_cta: "Bracket • Groups • Hero Stats →",
    td_upcoming_hdr: "Upcoming Tier 1 Schedule & Events",
    profile_title: "Player Profile & 20-Game Form",
    profile_sub: "Enter any Steam32 / Dota 2 Friend ID for live stats",
    steam_id_ph: "Steam32 ID...",
    load_btn: "Load",
    analyze_title: "Match Deep-Dive Analyzer",
    analyze_sub: "Scorecard, Gold/XP Graph, Laning, Benchmarks, Vision & Item Timings",
    match_id_ph: "Match ID (e.g. 9110755125)...",
    analyze_btn: "Analyze",
    lang_toggle: "🌐 فارسی",
    guest_login: "Login",
    sl_title: "Steam32 Login",
    most_picked: "Most Picked",
    top_hero: "#1 Bracket Hero",
    loading: "Loading live data...",
    meta_click_hint: "👆 Click any hero for Levels, Talents & Items",
    hb_levels: "1. Skill Build (Levels 1–16)",
    hb_max_first: "Max Priority",
    hb_talents: "2. Talent Tree",
    hb_items: "3. Suggested Items",
    hb_starting: "Starting Kit",
    hb_boots_early: "Boots & Early",
    hb_core: "Core Progression",
    hb_late: "Late / Situational",
    hb_rec: "★ Best",
  },
  fa: {
    tagline: "مسابقات پرو • متای STRATZ • آنالیز بازی",
    tab_meta: "متای پچ",
    tab_heroes: "همه هیروها",
    tab_pro: "صحنه پرو",
    tab_profile: "پروفایل",
    tab_analyze: "آنالیز",
    install_app: "نصب اپلیکیشن",
    meta_title: "متای هر رنک — ۵ هیروی برتر هر پست",
    heroes_title: "همه هیروها و بیلدهای هر لاین",
    hero_search_ph: "جستجوی هیرو...",
    hn_attr: "ویژگی",
    hn_type: "نوع",
    hn_role: "نقش",
    back_btn: "بازگشت",
    back_pro: "صحنه پرو",
    pro_title: "صحنه پرو",
    pro_sub: "تورنمنت‌های Tier 1 • رادار زنده • OpenDota • STRATZ • Liquipedia",
    live_btn: "زنده",
    pro_filter_ph: "جستجوی تورنمنت یا تیم...",
    td_bracket: "براکت حذفی",
    td_groups: "مرحله گروهی",
    td_series: "همه سری‌ها",
    td_heroes: "آمار هیروها",
    td_open_cta: "براکت • گروه‌ها • آمار هیروها ←",
    td_upcoming_hdr: "برنامه و تورنمنت‌های پیش‌روی Tier 1",
    profile_title: "پروفایل بازیکن و فرم ۲۰ بازی اخیر",
    profile_sub: "شناسه Steam32 / Friend ID خود یا هر بازیکن را وارد کنید",
    steam_id_ph: "شناسه Steam32...",
    load_btn: "دریافت",
    analyze_title: "آنالیز کامل مسابقه",
    analyze_sub: "اسکورکارد، نمودار گلد/XP، لاین‌ها، بنچمارک و تایمینگ آیتم‌ها",
    match_id_ph: "شناسه بازی (Match ID)...",
    analyze_btn: "آنالیز",
    lang_toggle: "🌐 English",
    guest_login: "ورود",
    sl_title: "ورود با Steam32",
    most_picked: "پراستفاده‌ترین‌ها",
    top_hero: "هیروی شماره ۱ رنک",
    loading: "در حال دریافت داده‌های زنده...",
    meta_click_hint: "👆 روی هر هیرو کلیک کنید: لول‌ها، تلنت‌ها و آیتم‌ها",
    hb_levels: "۱. ترتیب گرفتن لول‌ها (لول ۱ تا ۱۶)",
    hb_max_first: "اولویت مکس کردن",
    hb_talents: "۲. درخت تلنت‌ها",
    hb_items: "۳. آیتم‌های پیشنهادی",
    hb_starting: "آیتم‌های شروع",
    hb_boots_early: "بوت و اوایل بازی",
    hb_core: "آیتم‌های اصلی (Core)",
    hb_late: "آیتم‌های آخر بازی (Late)",
    hb_rec: "★ پیشنهادی",
  },
};

const STATE = {
  lang: localStorage.getItem("d2mt_lang") || "en",
  constants: null,
  meta: null,
  proFeed: null,
  tournamentsData: null,
  builds: null,
  selectedRank: "immortal",
  mobileMetaPos: 1,
  heroFilterRole: 0,
  heroFilterAttr: "all",
  heroFilterAtk: "all",
  heroSearch: "",
  liveProMatches: [],
  activeTourId: null,
  activeTourSubtab: "bracket",
  tourSeriesStage: "all",
  tourSelectedTeam: "",
  tourSeriesQuery: "",
  tourHeroSort: "contested",
  currentTab: "meta",
  prevTab: "heroes",
  activeBuildHero: null,
  activeBuildPos: null,
  activeMatchId: "",
  lastMatchData: null,
  lastProfileBundle: null,
  isRestoringRoute: false,
  historyDepth: 0,
  deferredPrompt: null,
};

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
}

function fmtTime(sec) {
  const s = Math.max(0, Number(sec || 0));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function fmtK(v) {
  const a = Math.abs(v);
  return a >= 1000 ? `${(a / 1000).toFixed(1)}K` : String(Math.round(a));
}

function heroInfo(id) {
  return (STATE.constants?.heroes || {})[String(id)] || { name: `Hero ${id}`, img: "" };
}

function itemImg(id) {
  if (!id) return "";
  const key = (STATE.constants?.items || {})[String(id)];
  return key ? `${STATE.constants.cdn_item_base}/${key}.png` : "";
}

function roleIconHtml(pos, cls = "") {
  if (!pos || pos < 1 || pos > 5) return "";
  return `<img class="role-icon ${cls}" src="./assets/roles/pos${pos}.svg" alt="POS ${pos}" />`;
}

function aghsHudHtml(hasScepter, hasShard, cls = "") {
  const s = Boolean(hasScepter);
  const sh = Boolean(hasShard);
  const state = s && sh ? "both" : s ? "scepter_only" : sh ? "shard_only" : "none";
  const tip = s && sh
    ? "Aghanim's Scepter + Aghanim's Shard"
    : s
    ? "Aghanim's Scepter"
    : sh
    ? "Aghanim's Shard"
    : "No Aghanim's Upgrade";
  return `<span class="aghs-hud ${state !== "none" ? "active" : ""} ${cls}" title="${tip}"><img src="./assets/aghs/${state}.png" alt="${tip}" /></span>`;
}

const TOUR_LOGO_RULES = [
  [/dreamleague/i, "dreamleague"],
  [/blast/i, "blast_slam"],
  [/1win/i, "1win"],
  [/fissure|pari universe/i, "fissure"],
  [/wallachia|pgl/i, "pgl_wallachia"],
  [/the international/i, "ti"],
  [/esports world cup/i, "ewc"],
  [/esl\b|esl one/i, "esl_one"],
  [/clavision|dota pit/i, "clavision"],
  [/betboom/i, "betboom"],
  [/riyadh/i, "riyadh"],
];

function tournamentLogoPath(name) {
  const s = String(name || "");
  for (const [re, slug] of TOUR_LOGO_RULES) {
    if (re.test(s)) return `./assets/tournaments/${slug}.png`;
  }
  return "";
}

function tourLogoHtml(name, sizeClass = "") {
  const src = tournamentLogoPath(name);
  if (src) {
    return `<span class="tour-logo-box ${sizeClass}"><img class="tour-logo" src="${src}" alt="${esc(name)}" /></span>`;
  }
  return `<span class="tour-logo-box fallback ${sizeClass}">🏆</span>`;
}

function teamLogoHtml(url, name, sizeClass = "") {
  const initials = (name || "T")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join("");
  if (url) {
    return `<img class="team-logo ${sizeClass}" src="${esc(url)}" alt="${esc(name)}" onerror="this.outerHTML='<span class=\\'team-mono ${sizeClass}\\'>${esc(initials)}</span>'" />`;
  }
  return `<span class="team-mono ${sizeClass}">${esc(initials)}</span>`;
}

const FA_POS_TITLES = {
  1: "سیف لین",
  2: "مید لین",
  3: "آف‌لین",
  4: "ساپورت ۴",
  5: "ساپورت ۵",
};

const FA_BRACKET_ROUND_NAMES = {
  "Upper Quarterfinals": "یک‌چهارم براکت بالایی",
  "Upper Semifinals": "نیمه‌نهایی براکت بالایی",
  "Upper Bracket Final": "فینال براکت بالایی",
  "Playoff Final": "فینال پلی‌آف",
  "Quarterfinals": "یک‌چهارم نهایی",
  "Semifinals": "نیمه‌نهایی",
  "Lower Round 1": "دور اول براکت پایینی",
  "Lower Quarterfinals": "یک‌چهارم براکت پایینی",
  "Lower Semifinal": "نیمه‌نهایی براکت پایینی",
  "Lower Semifinals": "نیمه‌نهایی براکت پایینی",
  "Lower Bracket Final": "فینال براکت پایینی",
  "Grand Final": "فینال بزرگ",
};

function trRound(title) {
  return STATE.lang === "fa" ? (FA_BRACKET_ROUND_NAMES[title] || title) : title;
}

function trRankName(r) {
  if (STATE.lang === "fa" && r.key === "pro") return "صحنه پرو";
  return r.name;
}

function trSource(src) {
  if (STATE.lang !== "fa") return src;
  if (/STRATZ/i.test(src)) return "آمار دقیق رول STRATZ (۷ روز اخیر)";
  if (/OpenDota/i.test(src)) return "آمار زنده پچ OpenDota";
  return src;
}

function applyLang() {
  const dict = I18N[STATE.lang] || I18N.en;
  document.documentElement.lang = STATE.lang;
  document.documentElement.dir = STATE.lang === "fa" ? "rtl" : "ltr";
  document.getElementById("langBtn").textContent = dict.lang_toggle;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (dict[k]) el.textContent = dict[k];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const k = el.getAttribute("data-i18n-placeholder");
    if (dict[k]) el.placeholder = dict[k];
  });
  if (STATE.meta) renderMetaTab();
  if (STATE.builds) renderHeroesExplorer();
  if (STATE.proFeed) renderProFeed(document.getElementById("proFilterInput")?.value || "");
  if (STATE.activeTourId && STATE.currentTab === "tournament-detail") {
    renderTournamentDetailPage(STATE.activeTourId);
  }
  updateHeaderAuthBtn();
  if (STATE.lastProfileBundle) {
    renderProfileData(STATE.lastProfileBundle);
  } else if (!localStorage.getItem("d2mt_player_id") && document.querySelector("#profileContent .profile-onboard")) {
    renderProfileEmptyState();
  }
  if (STATE.lastMatchData) {
    renderAnalyzedMatch(STATE.lastMatchData);
  }
  if (STATE.activeBuildHero && STATE.currentTab === "hero-detail") {
    renderHeroDetailPage(STATE.activeBuildHero, STATE.activeBuildPos);
  }
}

function buildPageRoute(tab = STATE.currentTab) {
  if (tab === "meta") {
    const rk = STATE.selectedRank || "immortal";
    const rName = STATE.meta?.ranks?.[rk]?.name || "Meta";
    return { hash: `#meta/${rk}`, title: `${rName} Meta — AGGRO` };
  }
  if (tab === "heroes") return { hash: "#heroes", title: "Heroes — AGGRO" };
  if (tab === "hero-detail" && STATE.activeBuildHero) {
    const hName = heroInfo(STATE.activeBuildHero)?.name || "Hero";
    const pos = STATE.activeBuildPos || 1;
    return { hash: `#hero/${STATE.activeBuildHero}/${pos}`, title: `${hName} Build — AGGRO` };
  }
  if (tab === "pro") return { hash: "#pro", title: "Pro Scene — AGGRO" };
  if (tab === "tournament-detail" && STATE.activeTourId) {
    const sub = STATE.activeTourSubtab || "bracket";
    const tObj = (STATE.proFeed?.tournaments || []).find((t) => String(t.league_id) === String(STATE.activeTourId));
    const tName = tObj?.name || "Tournament";
    return { hash: `#tournament/${STATE.activeTourId}/${sub}`, title: `${tName} — AGGRO` };
  }
  if (tab === "profile") {
    const pid = document.getElementById("playerIdInput")?.value.trim() || localStorage.getItem("d2mt_player_id") || "";
    return { hash: pid ? `#profile/${pid}` : "#profile", title: "Profile — AGGRO" };
  }
  if (tab === "analyze") {
    const mid = STATE.activeMatchId || document.getElementById("matchIdInput")?.value.trim() || "";
    return { hash: mid ? `#analyze/${mid}` : "#analyze", title: mid ? `Match ${mid} — AGGRO` : "Match Analyzer — AGGRO" };
  }
  return { hash: `#${tab}`, title: "AGGRO — Dota 2 Analytics" };
}

function syncRoute(replace = false) {
  const { hash, title } = buildPageRoute(STATE.currentTab);
  document.title = title;
  if (STATE.isRestoringRoute) return;
  if (window.location.hash === hash) return;
  try {
    if (replace) {
      history.replaceState({ hash }, "", hash);
    } else {
      history.pushState({ hash }, "", hash);
      STATE.historyDepth += 1;
    }
  } catch (_) {
    window.location.hash = hash;
  }
}

function switchTab(tab, keepNav = null, opts = {}) {
  STATE.currentTab = tab;
  document.querySelectorAll(".tab-view").forEach((s) => s.classList.remove("active"));
  document.getElementById(`tab-${tab}`)?.classList.add("active");
  const navKey = keepNav || tab;
  document.querySelectorAll(".nav-btn, .m-nav-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === navKey);
  });
  if (!opts.skipRoute) syncRoute(Boolean(opts.replace));
  window.scrollTo({ top: 0, behavior: "instant" });
}

function goBackOr(fallbackTab) {
  if (STATE.historyDepth > 0) {
    STATE.historyDepth = Math.max(0, STATE.historyDepth - 1);
    history.back();
  } else {
    switchTab(fallbackTab);
  }
}

async function applyRouteFromHash(rawHash = window.location.hash) {
  const clean = String(rawHash || "").replace(/^#\/?/, "").trim();
  const parts = clean ? clean.split("/").map(decodeURIComponent) : ["meta"];
  const page = parts[0] || "meta";

  STATE.isRestoringRoute = true;
  closeTeamPickerModal();
  try {
    if (page === "meta") {
      const rk = parts[1];
      if (rk && STATE.meta?.ranks?.[rk]) {
        STATE.selectedRank = rk;
        document.querySelectorAll("#rankSelector .rank-pill").forEach((x) => {
          x.classList.toggle("active", x.dataset.rank === rk);
        });
        renderMetaRank(rk);
      }
      switchTab("meta", "meta", { skipRoute: true });
    } else if (page === "heroes") {
      switchTab("heroes", "heroes", { skipRoute: true });
    } else if (page === "hero" && parts[1]) {
      const hid = Number(parts[1]);
      const pos = parts[2] ? Number(parts[2]) : null;
      if (hid) {
        const avail = STATE.builds?.hero_positions?.[String(hid)] || [];
        const chosen = pos && STATE.builds?.builds?.[`${hid}_${pos}`] ? pos : (avail[0] || pos || 1);
        STATE.activeBuildHero = hid;
        STATE.activeBuildPos = chosen;
        renderHeroDetailPage(hid, chosen);
        switchTab("hero-detail", STATE.prevTab || "heroes", { skipRoute: true });
      } else {
        switchTab("heroes", "heroes", { skipRoute: true });
      }
    } else if (page === "pro") {
      switchTab("pro", "pro", { skipRoute: true });
    } else if (page === "tournament" && parts[1]) {
      const lid = String(parts[1]);
      const sub = ["bracket", "groups", "series", "heroes"].includes(parts[2]) ? parts[2] : "bracket";
      STATE.activeTourId = lid;
      STATE.activeTourSubtab = sub;
      switchTab("tournament-detail", "pro", { skipRoute: true });
      await ensureTournamentsData();
      renderTournamentDetailPage(lid);
    } else if (page === "profile") {
      const pid = parts[1] || localStorage.getItem("d2mt_player_id") || "";
      switchTab("profile", "profile", { skipRoute: true });
      if (pid && /^\d+$/.test(pid)) {
        const curInp = document.getElementById("playerIdInput");
        if (curInp && curInp.value.trim() !== pid) {
          curInp.value = pid;
          loadProfile(pid);
        }
      }
    } else if (page === "analyze") {
      const mid = parts[1] || "";
      switchTab("analyze", "analyze", { skipRoute: true });
      if (mid && /^\d+$/.test(mid) && STATE.activeMatchId !== mid) {
        document.getElementById("matchIdInput").value = mid;
        analyzeMatch(mid);
      }
    } else {
      switchTab("meta", "meta", { skipRoute: true });
    }
    const { title } = buildPageRoute(STATE.currentTab);
    document.title = title;
  } finally {
    STATE.isRestoringRoute = false;
  }
}

/* ================= META TAB ================= */

function renderMetaTab() {
  if (!STATE.meta) return;
  const order = STATE.meta.order || Object.keys(STATE.meta.ranks);
  const pillsEl = document.getElementById("rankSelector");
  pillsEl.innerHTML = order
    .map((rk) => {
      const r = STATE.meta.ranks[rk];
      return `<button class="rank-pill ${rk === STATE.selectedRank ? "active" : ""}" style="--r-accent:${r.accent}" data-rank="${rk}"><img class="rank-medal-sm" src="./assets/ranks/${rk}.png" alt="${esc(r.name)}"/><span>${esc(trRankName(r))}</span></button>`;
    })
    .join("");
  pillsEl.querySelectorAll(".rank-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      STATE.selectedRank = btn.dataset.rank;
      pillsEl.querySelectorAll(".rank-pill").forEach((x) => x.classList.toggle("active", x.dataset.rank === STATE.selectedRank));
      btn.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
      renderMetaRank(STATE.selectedRank);
      if (STATE.currentTab === "meta") syncRoute(false);
    });
  });
  pillsEl.querySelector(".rank-pill.active")?.scrollIntoView({ inline: "center", block: "nearest" });

  const upd = STATE.meta.updated_at
    ? new Date(STATE.meta.updated_at * 1000).toLocaleString(STATE.lang === "fa" ? "fa-IR" : "en-US")
    : "";
  document.getElementById("metaUpdated").textContent = STATE.lang === "fa" ? `بروزرسانی: ${upd}` : `Updated: ${upd}`;
  renderMetaRank(STATE.selectedRank);
}

function renderMetaRank(rankKey) {
  const r = STATE.meta?.ranks?.[rankKey];
  if (!r) return;
  const dict = I18N[STATE.lang] || I18N.en;
  const isFa = STATE.lang === "fa";
  const rDisplayName = trRankName(r);

  const mvpHtml = r.mvp
    ? `<div class="mvp-banner hero-clickable" data-hid="${r.mvp.id}" data-pos="">
        <div class="mvp-left">
          <img class="rank-medal-lg" src="./assets/ranks/${rankKey}.png" alt="${esc(r.name)}" />
          <img class="mvp-hero-img" src="${esc(r.mvp.img)}" alt="${esc(r.mvp.name)}" />
          <div style="min-width:0">
            <div class="mvp-tag">👑 ${dict.top_hero} (${esc(rDisplayName)})</div>
            <div class="mvp-hero tabular-nums">${esc(r.mvp.name)} &mdash; <span style="color:var(--radiant)">${r.mvp.wr}%</span> <span class="muted">(${fmtK(r.mvp.picks)})</span></div>
          </div>
        </div>
        <div class="source-pill">${esc(trSource(r.source))}</div>
      </div>`
    : "";
  document.getElementById("metaMvpBar").innerHTML = mvpHtml;

  // Mobile single-screen Pos 1-5 tabs
  const mobPosEl = document.getElementById("metaMobilePosTabs");
  if (mobPosEl) {
    mobPosEl.innerHTML = (r.positions || [])
      .map((col) => `<button class="mob-pos-btn ${col.pos === STATE.mobileMetaPos ? "active" : ""}" style="--col-accent:${col.accent}" data-mpos="${col.pos}">${roleIconHtml(col.pos, "sm")}<span>${esc(col.code)}</span></button>`)
      .join("");
    mobPosEl.querySelectorAll(".mob-pos-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.mobileMetaPos = Number(btn.dataset.mpos);
        mobPosEl.querySelectorAll(".mob-pos-btn").forEach((x) => x.classList.toggle("active", Number(x.dataset.mpos) === STATE.mobileMetaPos));
        document.querySelectorAll("#metaGrid .pos-col").forEach((colEl) => {
          colEl.classList.toggle("mob-active", Number(colEl.dataset.mpos) === STATE.mobileMetaPos);
        });
      });
    });
  }

  const gridEl = document.getElementById("metaGrid");
  gridEl.innerHTML = (r.positions || [])
    .map((col) => {
      const heroes = col.heroes || [];
      const top1 = heroes[0];
      const rest = heroes.slice(1, 5);
      const colTitle = isFa ? (FA_POS_TITLES[col.pos] || col.title) : col.title;
      const fmtSub = (h) => (r.key === "pro" ? `${h.picks}p / ${h.bans || 0}b` : h.pr ? `${fmtK(h.picks)} • ${h.pr}% PR` : `${fmtK(h.picks)} ${isFa ? "پیک" : "picks"}`);
      const wrColor = (w) => (w >= 54 ? "var(--radiant)" : w >= 51 ? "var(--gold)" : "var(--text-muted)");
      const barPct = (w) => Math.max(12, Math.min(100, ((w - 44) / 16) * 100)).toFixed(1);

      return `<div class="pos-col ${col.pos === STATE.mobileMetaPos ? "mob-active" : ""}" data-mpos="${col.pos}" style="--col-accent:${col.accent}">
        <div class="pos-head">
          <span class="pos-tag">${esc(col.code)}</span>
          <span class="pos-title">${esc(colTitle)}</span>
          ${roleIconHtml(col.pos, "lg")}
        </div>
        ${top1 ? `<div class="top1-card hero-clickable" data-hid="${top1.id}" data-pos="${col.pos}">
          <div class="top1-img-box"><img src="${esc(top1.img)}" alt="${esc(top1.name)}" /></div>
          <div class="top1-ov">
            <div class="top1-top"><span class="crown-tag">👑 #1</span><span class="wr-tag tabular-nums">${top1.wr}%</span></div>
            <div class="top1-bot"><span class="top1-name">${esc(top1.name)}</span><span class="top1-picks tabular-nums">${fmtSub(top1)}</span></div>
          </div>
        </div>` : ""}
        ${rest.map((h, i) => `
          <div class="hero-row hero-clickable" data-hid="${h.id}" data-pos="${col.pos}">
            <div class="hr-main">
              <div class="hr-rank tabular-nums">#${i + 2}</div>
              <img src="${esc(h.img)}" alt="${esc(h.name)}" />
              <div style="min-width:0">
                <div class="hr-name">${esc(h.name)}</div>
                <div class="hr-sub tabular-nums">${fmtSub(h)}</div>
              </div>
              <div class="hr-wr tabular-nums" style="color:${wrColor(h.wr)}">${h.wr}%</div>
            </div>
            <div class="bar-track"><div class="bar-fill" style="width:${barPct(h.wr)}%;background:${wrColor(h.wr)}"></div></div>
          </div>`).join("")}
      </div>`;
    })
    .join("");

  document.getElementById("metaMostPicked").innerHTML = `
    <div class="mp-label">🔥 ${dict.most_picked} (${esc(rDisplayName)})</div>
    <div class="mp-chips">
      ${(r.most_picked || []).map((mp) => `
        <div class="mp-chip hero-clickable" data-hid="${mp.id}" data-pos="">
          <img src="${esc(mp.img)}" alt="${esc(mp.name)}" />
          <div style="min-width:0">
            <div class="mp-name">${esc(mp.name)}</div>
            <div class="mp-sub tabular-nums">${fmtK(mp.picks)} • <span style="color:${mp.wr >= 50 ? "var(--radiant)" : "var(--dire)"}">${mp.wr}%</span></div>
          </div>
        </div>`).join("")}
    </div>`;

  // Wire click handler on every hero card in Patch Meta -> Single Hero Page
  document.querySelectorAll("#tab-meta .hero-clickable").forEach((card) => {
    card.addEventListener("click", () => {
      const hid = Number(card.dataset.hid);
      const pos = card.dataset.pos ? Number(card.dataset.pos) : null;
      if (hid) openHeroPage(hid, pos, "meta");
    });
  });
}

/* ================= SINGLE HERO PAGE (LEVELS, TALENTS, ITEMS) ================= */

const POS_NAMES = { 1: "POS 1 Safe Lane", 2: "POS 2 Mid", 3: "POS 3 Offlane", 4: "POS 4 Soft Supp", 5: "POS 5 Hard Supp" };
const POS_NAMES_FA = { 1: "پست ۱ سیف لین", 2: "پست ۲ مید", 3: "پست ۳ آف‌لین", 4: "پست ۴ ساپورت", 5: "پست ۵ هارد ساپورت" };

function openHeroPage(heroId, preferredPos = null, fromTab = "heroes") {
  const availPositions = STATE.builds?.hero_positions?.[String(heroId)] || [];
  let chosenPos = preferredPos;
  if (!chosenPos || !STATE.builds?.builds?.[`${heroId}_${chosenPos}`]) {
    chosenPos = availPositions[0] || preferredPos || 1;
  }
  STATE.prevTab = fromTab || "heroes";
  STATE.activeBuildHero = heroId;
  STATE.activeBuildPos = chosenPos;
  renderHeroDetailPage(heroId, chosenPos);
  switchTab("hero-detail", STATE.prevTab);
}

function renderHeroDetailPage(heroId, pos) {
  const dict = I18N[STATE.lang] || I18N.en;
  const hInfo = heroInfo(heroId);
  const availPositions = STATE.builds?.hero_positions?.[String(heroId)] || [pos];
  const build = STATE.builds?.builds?.[`${heroId}_${pos}`];
  const hIdx = (STATE.builds?.heroes_index || []).find((x) => x.id === heroId);
  const roleMap = {};
  (hIdx?.roles || []).forEach((r) => { roleMap[r.pos] = r; });

  const isFa = STATE.lang === "fa";
  const patchPill = document.getElementById("hdPatchPill");
  if (patchPill) {
    patchPill.textContent = build
      ? `${build.bracket || "STRATZ Live"} • ${fmtK(build.sample_matches)} ${isFa ? "بازی" : "games"}`
      : "STRATZ Live";
  }

  const attrKey = hIdx?.attr || "uni";
  const atkLabel = hIdx?.atk === "ranged" ? (isFa ? "دورزن" : "Ranged") : (isFa ? "نزدیک‌زن" : "Melee");
  const curRole = roleMap[pos];
  const wrVal = build?.role_wr || curRole?.wr || hIdx?.wr || 0;
  const wrClr = (w) => (w >= 54 ? "var(--radiant)" : w >= 50 ? "var(--gold)" : "var(--dire)");
  const buildAllItems = [
    ...(build?.items?.boots || []),
    ...(build?.items?.early || []),
    ...(build?.items?.core || []),
    ...(build?.items?.late || []),
  ];
  const recAghs = buildAllItems.some((x) => /ultimate_scepter|scepter/i.test(`${x.key || ""} ${x.name || ""}`));
  const recShard = buildAllItems.some((x) => /aghanims_shard|shard/i.test(`${x.key || ""} ${x.name || ""}`));

  const headerEl = document.getElementById("heroDetailHeader");
  headerEl.innerHTML = `
    <div class="hd-hero-top">
      <div class="hd-portrait-box"><img src="${esc(hInfo.img || "")}" alt="${esc(hInfo.name)}" /></div>
      <div class="hd-hero-info">
        <div class="hd-name-line">
          <img class="hd-attr-icon" src="./assets/attrs/${attrKey}.png" alt="${attrKey}" />
          <h1>${esc(hInfo.name)}</h1>
          <span class="hd-atk-chip">${atkLabel}</span>
          ${recAghs || recShard ? `<span class="hd-aghs-badge">${aghsHudHtml(recAghs, recShard, "sm")}</span>` : ""}
        </div>
        <div class="hd-kpis tabular-nums">
          ${wrVal ? `<span class="hd-kpi" style="color:${wrClr(wrVal)}"><b>${wrVal}%</b> WR</span>` : ""}
          ${build?.sample_matches ? `<span class="hd-kpi"><b>${fmtK(build.sample_matches)}</b> ${isFa ? "بازی" : "games"}</span>` : ""}
          ${hIdx && hIdx.pro_pick > 0 ? `<span class="hd-kpi pro">🏆 ${isFa ? "پرو:" : "Pro:"} <b>${hIdx.pro_pick}p</b>/${hIdx.pro_ban || 0}b (${hIdx.pro_wr}%)</span>` : ""}
        </div>
        <div id="hdPosPills" class="hb-pos-pills">
          ${availPositions
            .map((p) => {
              const rm = roleMap[p];
              const extra = rm ? ` • ${rm.wr}% (${Math.round(rm.share)}%)` : "";
              const pLabel = isFa ? (POS_NAMES_FA[p] || `پست ${p}`) : (POS_NAMES[p] || `POS ${p}`);
              return `<button class="hb-pos-btn tabular-nums ${p === pos ? "active" : ""}" data-p="${p}">${roleIconHtml(p, "sm")}<span>${pLabel}${extra}</span></button>`;
            })
            .join("")}
        </div>
      </div>
    </div>`;

  headerEl.querySelectorAll(".hb-pos-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const nextPos = Number(btn.dataset.p);
      STATE.activeBuildPos = nextPos;
      renderHeroDetailPage(heroId, nextPos);
      syncRoute(false);
    });
  });

  const bodyEl = document.getElementById("heroDetailBody");
  if (!build) {
    bodyEl.innerHTML = `<div class="loading">Build data is refreshing on the next hourly sync.</div>`;
    return;
  }

  // 1. SKILL BUILD (LEVELS 1-16)
  const sk = build.skills || {};
  const abilities = sk.abilities || [];
  const levels = sk.levels || [];
  const maxOrder = sk.max_order || [];
  const lvlByNum = {};
  levels.forEach((x) => { lvlByNum[x.lvl] = x; });

  const maxOrderHtml = maxOrder.length
    ? `<div class="hb-max-order">
        <span class="hb-max-lbl">${dict.hb_max_first}:</span>
        ${maxOrder
          .map((m, idx) => `${idx > 0 ? `<span class="hb-arrow">→</span>` : ""}<span class="hb-max-chip"><img src="${esc(m.img)}" alt="${esc(m.name)}" /><span class="hb-key-badge">${esc(m.key)}</span><span class="hb-max-name">${esc(m.name)}</span></span>`)
          .join("")}
      </div>`
    : "";

  const matrixHeaders = `<div></div>` + Array.from({ length: 16 }, (_, i) => {
    const n = i + 1;
    const isTal = lvlByNum[n]?.type === "talent";
    return `<div class="hb-m-hdr tabular-nums ${isTal ? "tal" : ""}">${n}</div>`;
  }).join("");

  const matrixRows = abilities.map((ab) => {
    const cells = Array.from({ length: 16 }, (_, i) => {
      const n = i + 1;
      const hit = lvlByNum[n] && lvlByNum[n].id === ab.id;
      const cls = hit ? (ab.is_ult ? "hb-cell ult" : "hb-cell on") : "hb-cell";
      return `<div class="${cls} tabular-nums">${hit ? n : ""}</div>`;
    }).join("");
    return `<div class="hb-m-skill"><img src="${esc(ab.img)}" alt="${esc(ab.name)}" /><span class="hb-key-badge">${esc(ab.key)}</span><span class="hb-m-sname" title="${esc(ab.name)}">${esc(ab.name)}</span></div>${cells}`;
  }).join("");

  const hasTalRow = levels.some((x) => x.type === "talent");
  const talMatrixRow = hasTalRow
    ? `<div class="hb-m-skill"><span class="hb-key-badge" style="background:var(--gold)">★</span><span class="hb-m-sname">Talent</span></div>` +
      Array.from({ length: 16 }, (_, i) => {
        const n = i + 1;
        const hit = lvlByNum[n]?.type === "talent";
        return `<div class="hb-cell tabular-nums ${hit ? "tal-on" : ""}">${hit ? `L${n}` : ""}</div>`;
      }).join("")
    : "";

  const levelsSection = `
    <div class="hb-sec">
      <div class="hb-sec-head"><span>⚡ ${dict.hb_levels}</span><span class="hb-swipe-hint">← Lv 1–16 →</span></div>
      ${maxOrderHtml}
      <div class="hb-matrix-wrap ltr-lock">
        <div class="hb-matrix">
          ${matrixHeaders}
          ${matrixRows}
          ${talMatrixRow}
        </div>
      </div>
    </div>`;

  // 2. TALENT TREE (LV 25 / 20 / 15 / 10)
  const talents = build.talents || [];
  const talentsSection = `
    <div class="hb-sec">
      <div class="hb-sec-head"><span>🌟 ${dict.hb_talents}</span></div>
      <div class="hb-tal-tree ltr-lock">
        ${talents.map((t) => `
          <div class="hb-tal-row">
            <div class="hb-tal-card left ${t.left.rec ? "rec" : ""}">
              <div class="hb-tal-name">${esc(t.left.name)}</div>
              <div class="hb-tal-stats tabular-nums">
                ${t.left.rec ? `<span class="hb-tal-rec-tag">${dict.hb_rec}</span>` : ""}
                <span>${t.left.pr}%</span>
                <span style="color:${wrClr(t.left.wr)};font-weight:800">${t.left.wr}% WR</span>
              </div>
            </div>
            <div class="hb-tal-lvl tabular-nums">${t.level}</div>
            <div class="hb-tal-card right ${t.right.rec ? "rec" : ""}">
              <div class="hb-tal-name">${esc(t.right.name)}</div>
              <div class="hb-tal-stats tabular-nums">
                <span style="color:${wrClr(t.right.wr)};font-weight:800">${t.right.wr}% WR</span>
                <span>${t.right.pr}%</span>
                ${t.right.rec ? `<span class="hb-tal-rec-tag">${dict.hb_rec}</span>` : ""}
              </div>
            </div>
          </div>`).join("")}
      </div>
    </div>`;

  // 3. ITEM BUILD (STARTING -> BOOTS & EARLY -> CORE -> LATE)
  const it = build.items || {};
  const renderItemCard = (item, cls = "", showMeta = true) => `
    <div class="hb-item-card ${cls}">
      <div class="hb-item-img-box"><img src="${esc(item.img)}" alt="${esc(item.name)}" /></div>
      <div class="hb-item-info">
        <div class="hb-item-name">${esc(item.name)}</div>
        ${showMeta ? `<div class="hb-item-sub tabular-nums">
          ${item.avg_min ? `<span class="hb-item-time">⏱ ${item.avg_min}m</span>` : ""}
          ${item.wr ? `<span class="hb-item-wr" style="color:${wrClr(item.wr)}">${item.wr}%</span>` : ""}
        </div>` : `<div class="hb-item-sub tabular-nums"><span>${item.cost ? `${item.cost}g` : ""}</span></div>`}
      </div>
    </div>`;

  const startingHtml = (it.starting || []).length
    ? `<div><div class="hb-item-group-title">${dict.hb_starting}</div><div class="hb-item-strip">${it.starting.map((x) => renderItemCard(x, "start", false)).join("")}</div></div>`
    : "";
  const bootsEarly = [...(it.boots || []), ...(it.early || [])];
  const bootsEarlyHtml = bootsEarly.length
    ? `<div><div class="hb-item-group-title">${dict.hb_boots_early}</div><div class="hb-item-strip">${bootsEarly.map((x) => renderItemCard(x, "", true)).join("")}</div></div>`
    : "";
  const coreHtml = (it.core || []).length
    ? `<div><div class="hb-item-group-title">${dict.hb_core}</div><div class="hb-item-strip">${it.core.map((x, idx) => `${idx > 0 ? `<span class="hb-item-arrow">→</span>` : ""}${renderItemCard(x, "core", true)}`).join("")}</div></div>`
    : "";
  const lateHtml = (it.late || []).length
    ? `<div><div class="hb-item-group-title">${dict.hb_late}</div><div class="hb-item-strip">${it.late.map((x) => renderItemCard(x, "", true)).join("")}</div></div>`
    : "";

  const itemsSection = `
    <div class="hb-sec">
      <div class="hb-sec-head"><span>🎒 ${dict.hb_items}</span></div>
      <div class="hb-items-grid">
        ${startingHtml}
        ${bootsEarlyHtml}
        ${coreHtml}
        ${lateHtml}
      </div>
    </div>`;

  bodyEl.innerHTML = levelsSection + talentsSection + itemsSection;
}

/* ================= OFFICIAL DOTA 2 HEROES PORTRAIT WALL ================= */

const DOTA_ROLE_SVGS = {
  0: `<svg viewBox="0 0 16 16" fill="currentColor"><rect x="2" y="2" width="5" height="5" rx="1"/><rect x="9" y="2" width="5" height="5" rx="1"/><rect x="2" y="9" width="5" height="5" rx="1"/><rect x="9" y="9" width="5" height="5" rx="1"/></svg>`,
  1: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12.5 2.5L6.5 8.5M4 11l-1.5 2.5L5 12l2-2-1-1-2 2zM10.5 2.5h2v2"/></svg>`,
  2: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 13L13 3"/><circle cx="8" cy="8" r="2.2" fill="currentColor"/></svg>`,
  3: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 2L3 4v4c0 3 2 5 5 6 3-1 5-3 5-6V4L8 2z"/></svg>`,
  4: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="8" cy="8" r="5"/><circle cx="8" cy="8" r="1.8" fill="currentColor"/></svg>`,
  5: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 13.5s-5-3-5-7a3 3 0 0 1 5-2.2A3 3 0 0 1 13 6.5c0 4-5 7-5 7z"/></svg>`,
};

const DOTA_ATK_SVGS = {
  melee: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M13 3L5 11M3 13l2-2M4 9l3 3"/></svg>`,
  ranged: `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 12c0-4.5 3.5-8 8-8"/><path d="M3 13L13 3M10 3h3v3"/></svg>`,
};

const ROLE_FILTER_DEFS = [
  { pos: 0, label: "All", fa: "همه" },
  { pos: 1, label: "Carry", fa: "کری" },
  { pos: 2, label: "Mid", fa: "مید" },
  { pos: 3, label: "Offlane", fa: "آفلاین" },
  { pos: 4, label: "Soft Supp", fa: "ساپ ۴" },
  { pos: 5, label: "Hard Supp", fa: "ساپ ۵" },
];

const ATTR_ORDER = ["str", "agi", "int", "uni"];

function renderHeroesExplorer() {
  const bData = STATE.builds;
  const gridEl = document.getElementById("heroesExplorerGrid");
  if (!bData || !bData.heroes_index || !gridEl) return;

  const isFa = STATE.lang === "fa";
  const allHeroes = bData.heroes_index;

  // 1. Official Valve Dota 2 Attribute Icons ONLY (click to toggle)
  const attrEl = document.getElementById("heroAttrFilters");
  attrEl.innerHTML = ATTR_ORDER.map(
    (ak) => `<button class="hn-attr-btn ${STATE.heroFilterAttr === ak ? "active" : ""}" data-attr="${ak}" title="${ak.toUpperCase()}"><img src="./assets/attrs/${ak}.png" alt="${ak}" /></button>`
  ).join("");
  attrEl.querySelectorAll(".hn-attr-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const ak = btn.dataset.attr;
      STATE.heroFilterAttr = STATE.heroFilterAttr === ak ? "all" : ak;
      renderHeroesExplorer();
    });
  });

  // 2. Attack Type (Melee / Ranged)
  const atkEl = document.getElementById("heroAtkFilters");
  atkEl.innerHTML = [
    { key: "melee", label: isFa ? "نزدیک‌زن" : "Melee" },
    { key: "ranged", label: isFa ? "دورزن" : "Ranged" },
  ]
    .map(
      (a) => `<button class="hn-pill ${STATE.heroFilterAtk === a.key ? "active" : ""}" data-atk="${a.key}">${DOTA_ATK_SVGS[a.key]}<span>${a.label}</span></button>`
    )
    .join("");
  atkEl.querySelectorAll(".hn-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.atk;
      STATE.heroFilterAtk = STATE.heroFilterAtk === k ? "all" : k;
      renderHeroesExplorer();
    });
  });

  // 3. Dota 2 Roles (All + Pos 1-5 with official role icons)
  const roleEl = document.getElementById("heroRoleFilters");
  roleEl.innerHTML = ROLE_FILTER_DEFS.map(
    (rf) => `<button class="hn-pill ${STATE.heroFilterRole === rf.pos ? "active" : ""}" data-rpos="${rf.pos}">${rf.pos === 0 ? DOTA_ROLE_SVGS[0] : roleIconHtml(rf.pos, "sm")}<span>${isFa ? rf.fa : rf.label}</span></button>`
  ).join("");
  roleEl.querySelectorAll(".hn-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      STATE.heroFilterRole = Number(btn.dataset.rpos);
      renderHeroesExplorer();
    });
  });

  // Filter heroes cleanly
  const q = STATE.heroSearch.trim().toLowerCase();
  const rFilter = STATE.heroFilterRole;
  const aFilter = STATE.heroFilterAttr;
  const kFilter = STATE.heroFilterAtk;

  const filtered = allHeroes.filter((h) => {
    if (q && !h.name.toLowerCase().includes(q)) return false;
    if (aFilter !== "all" && h.attr !== aFilter) return false;
    if (kFilter !== "all" && h.atk !== kFilter) return false;
    if (rFilter > 0 && !(h.roles || []).some((r) => r.pos === rFilter)) return false;
    return true;
  });

  if (!filtered.length) {
    gridEl.innerHTML = `<div class="loading">${isFa ? "هیرویی با فیلترهای انتخاب‌شده پیدا نشد." : "No heroes match the active filters."}</div>`;
    return;
  }

  // Group into the 4 official Valve Attribute sections (ONLY the exact attribute PNG icon, zero text/percentage clutter!)
  const attrsToRender = aFilter === "all" ? ATTR_ORDER : [aFilter];
  const renderTile = (h) => {
    const targetPos = rFilter > 0 ? rFilter : (h.roles?.[0]?.pos || 1);
    return `<button class="hero-tile" data-hid="${h.id}" data-pos="${targetPos}" aria-label="${esc(h.name)}">
      <img src="${esc(h.img)}" alt="${esc(h.name)}" loading="lazy" />
      <span class="hero-tile-hover">${esc(h.name)}</span>
    </button>`;
  };

  const ATTR_LABELS = {
    str: { en: "Strength", fa: "قدرتی (Strength)" },
    agi: { en: "Agility", fa: "چابکی (Agility)" },
    int: { en: "Intelligence", fa: "هوش (Intelligence)" },
    uni: { en: "Universal", fa: "یونیورسال (Universal)" },
  };

  gridEl.innerHTML = attrsToRender
    .map((ak) => {
      const group = filtered
        .filter((h) => h.attr === ak)
        .sort((a, b) => a.name.localeCompare(b.name));
      if (!group.length) return "";
      const aLbl = ATTR_LABELS[ak] ? (isFa ? ATTR_LABELS[ak].fa : ATTR_LABELS[ak].en) : ak.toUpperCase();
      return `<div class="attr-section">
        <div class="attr-sec-head attr-${ak}"><img src="./assets/attrs/${ak}.png" alt="${esc(aLbl)}" /><span class="attr-sec-title">${esc(aLbl)}</span></div>
        <div class="heroes-portrait-grid">${group.map(renderTile).join("")}</div>
      </div>`;
    })
    .join("");

  gridEl.querySelectorAll(".hero-tile").forEach((tile) => {
    tile.addEventListener("click", () => {
      openHeroPage(Number(tile.dataset.hid), Number(tile.dataset.pos), "heroes");
    });
  });
}

/* ================= PRO SCENE — CHOOSE A TOURNAMENT & LIQUIPEDIA DETAIL ================= */

function fmtShortDate(ts) {
  if (!ts) return "";
  try {
    return new Date(ts * 1000).toLocaleDateString(STATE.lang === "fa" ? "fa-IR" : "en-US", {
      month: "short",
      day: "numeric",
    });
  } catch (_) {
    return "";
  }
}

async function ensureTournamentsData() {
  if (STATE.tournamentsData) return STATE.tournamentsData;
  try {
    const res = await fetch("./data/tournaments.json");
    if (res.ok) STATE.tournamentsData = await res.json();
  } catch (_) {}
  return STATE.tournamentsData;
}

async function refreshLiveProMatches() {
  try {
    const res = await fetch("https://api.opendota.com/api/live");
    if (!res.ok) return;
    const raw = await res.json();
    if (!Array.isArray(raw)) return;
    const livePro = [];
    for (const m of raw) {
      const lid = Number(m.league_id || 0);
      const rn = (m.team_name_radiant || "").trim();
      const dn = (m.team_name_dire || "").trim();
      if (lid > 0 && (rn || dn)) {
        livePro.push({
          match_id: m.match_id || null,
          league_id: lid,
          league_name: m.league_name || "Live Pro League",
          radiant_name: rn || "Radiant",
          dire_name: dn || "Dire",
          radiant_logo: "",
          dire_logo: "",
          status: "live",
          source: "OpenDota Live",
        });
      }
    }
    STATE.liveProMatches = livePro;
    if (STATE.proFeed) renderProFeed(document.getElementById("proFilterInput")?.value || "");
  } catch (_) {}
}

function renderProFeed(filter = "") {
  if (!STATE.proFeed) return;
  const isFa = STATE.lang === "fa";
  const dict = I18N[STATE.lang] || I18N.en;
  const q = filter.trim().toLowerCase();

  // Merge live matches from OpenDota real-time + STRATZ/Liquipedia snapshot
  const mergedLive = [];
  const seenLive = new Set();
  for (const m of [...(STATE.liveProMatches || []), ...(STATE.proFeed.live_matches || [])]) {
    const k = `${(m.radiant_name || "").toLowerCase()}|${(m.dire_name || "").toLowerCase()}`;
    if (!seenLive.has(k)) {
      seenLive.add(k);
      mergedLive.push({ ...m, status: "live" });
    }
  }
  const upcomingMatches = (STATE.proFeed.upcoming_matches || []).slice(0, 8);
  const upcomingTours = (STATE.proFeed.upcoming || []).slice(0, 8);

  // 1. Compact Live Radar Banner (expands cleanly when Tier 1 matches are live)
  const liveEl = document.getElementById("proLiveBanner");
  if (liveEl) {
    if (mergedLive.length > 0) {
      liveEl.innerHTML = `
        <div class="pro-live-box active">
          <div class="pro-live-head">
            <span class="lp-tour-status live">● LIVE NOW (${mergedLive.length})</span>
            <span class="lp-sources-tag">OpenDota • STRATZ • Liquipedia</span>
          </div>
          <div class="pro-live-rows">
            ${mergedLive
              .map(
                (m) => `<div class="lp-match-row">
                  <div class="lp-team-side left">${teamLogoHtml(m.radiant_logo, m.radiant_name)}<span class="lp-team-name">${esc(m.radiant_name)}</span></div>
                  <div class="lp-mid"><span class="lp-mid-live">● LIVE</span><div class="pro-live-lg">${tourLogoHtml(m.league_name, "xs")}<span>${esc(m.league_name)}</span></div></div>
                  <div class="lp-team-side right"><span class="lp-team-name">${esc(m.dire_name)}</span>${teamLogoHtml(m.dire_logo, m.dire_name)}</div>
                </div>`
              )
              .join("")}
          </div>
        </div>`;
    } else {
      const nextMatch = upcomingMatches[0];
      liveEl.innerHTML = `
        <div class="pro-radar-bar">
          <span class="radar-dot"></span>
          <span class="radar-txt">${isFa ? "رادار زنده: مسابقه Tier 1 در حال اجرا نیست" : "Live Radar: 0 Tier 1 matches live right now"}</span>
          ${nextMatch ? `<span class="radar-next">${isFa ? "بعدی:" : "Next:"} <b>${esc(nextMatch.radiant_name)}</b> vs <b>${esc(nextMatch.dire_name)}</b></span>` : ""}
        </div>`;
    }
  }

  // 2. Choose-a-Tournament Selector Grid (Clean, NO dump of all matches!)
  const gridEl = document.getElementById("proTournamentsGrid");
  const allTours = STATE.proFeed.tournaments || [];
  const filteredTours = allTours.filter(
    (t) =>
      !q ||
      (t.name || "").toLowerCase().includes(q) ||
      (t.champion || "").toLowerCase().includes(q) ||
      (t.runner_up || "").toLowerCase().includes(q)
  );

  if (gridEl) {
    if (!filteredTours.length) {
      gridEl.innerHTML = `<div class="loading" style="grid-column:1/-1">${isFa ? "تورنمنتی با این جستجو پیدا نشد." : `No tournaments matching "${esc(filter)}".`}</div>`;
    } else {
      gridEl.innerHTML = filteredTours
        .map((t) => {
          const isLive = t.status === "live";
          const dateRange =
            t.start_time && t.latest_start_time
              ? `${fmtShortDate(t.start_time)} – ${fmtShortDate(t.latest_start_time)}`
              : fmtShortDate(t.latest_start_time);
          const finalRow =
            t.champion && t.runner_up
              ? `<div class="ts-final-box">
                  <div class="ts-final-side win">
                    <span class="ts-trophy">🏆</span>
                    ${teamLogoHtml(t.champion_logo, t.champion, "sm")}
                    <span class="ts-tname">${esc(t.champion)}</span>
                  </div>
                  <span class="ts-gf-score tabular-nums">${esc(t.gf_score || "Final")}</span>
                  <div class="ts-final-side right">
                    <span class="ts-tname muted">${esc(t.runner_up)}</span>
                    ${teamLogoHtml(t.runner_up_logo, t.runner_up, "sm")}
                  </div>
                </div>`
              : `<div class="ts-final-box pending"><span class="muted">${isFa ? "در حال برگزاری — برای مشاهده براکت و گروه‌ها کلیک کنید" : "In progress — open for live bracket & standings"}</span></div>`;

          return `<article class="ts-card" data-lid="${t.league_id}" role="button" tabindex="0">
            <div class="ts-card-top">
              <span class="lp-tour-status ${isLive ? "live" : "t1"}">${isLive ? "● LIVE" : "TIER 1"}</span>
              <span class="ts-date tabular-nums">${esc(dateRange)}</span>
            </div>
            <div class="ts-title-row">
              ${tourLogoHtml(t.name, "md")}
              <h3 class="ts-title">${esc(t.name)}</h3>
            </div>
            ${finalRow}
            <div class="ts-metrics tabular-nums">
              <span><b>${t.team_count || "—"}</b> ${isFa ? "تیم" : "Teams"}</span>
              <span><b>${t.series_count || "—"}</b> ${isFa ? "سری" : "Series"}</span>
              <span><b>${t.match_count || "—"}</b> ${isFa ? "بازی" : "Games"}</span>
              ${t.unique_heroes ? `<span><b>${t.unique_heroes}</b> ${isFa ? "هیرو" : "Heroes"}</span>` : ""}
            </div>
            <div class="ts-cta">${dict.td_open_cta}</div>
          </article>`;
        })
        .join("");

      gridEl.querySelectorAll(".ts-card").forEach((card) => {
        const open = () => openTournamentPage(card.dataset.lid);
        card.addEventListener("click", open);
        card.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            open();
          }
        });
      });
    }
  }

  // 3. Compact Upcoming Tier 1 Events & Matches Section
  const upEl = document.getElementById("proUpcomingSection");
  if (upEl) {
    if (!upcomingTours.length && !upcomingMatches.length) {
      upEl.innerHTML = "";
    } else {
      upEl.innerHTML = `
        <div class="pro-upcoming-wrap">
          <div class="lp-tours-head">
            <span>📅 ${dict.td_upcoming_hdr}</span>
            <span class="lp-sources-tag">Liquipedia</span>
          </div>
          ${upcomingTours.length ? `<div class="lp-tours-strip" style="margin-bottom:${upcomingMatches.length ? "10px" : "0"}">
            ${upcomingTours
              .map(
                (u) => `<a class="lp-tour-card upcoming" href="https://liquipedia.net/dota2/${encodeURI(u.href || "")}" target="_blank" rel="noopener">
                  ${tourLogoHtml(u.name, "xs")}
                  <span class="lp-tour-name">${esc(u.name)}</span>
                  <span class="lp-tour-status up">UPCOMING</span>
                </a>`
              )
              .join("")}
          </div>` : ""}
          ${upcomingMatches.length ? `<div class="lp-rows pro-up-rows">
            ${upcomingMatches
              .map(
                (m) => `<div class="lp-match-row">
                  <div class="lp-team-side left">${teamLogoHtml(m.radiant_logo, m.radiant_name)}<span class="lp-team-name">${esc(m.radiant_name)}</span></div>
                  <div class="lp-mid"><span class="lp-mid-vs">vs</span><div class="pro-live-lg">${tourLogoHtml(m.league_name, "xs")}<span>${esc(m.league_name)}</span></div></div>
                  <div class="lp-team-side right"><span class="lp-team-name">${esc(m.dire_name)}</span>${teamLogoHtml(m.dire_logo, m.dire_name)}</div>
                </div>`
              )
              .join("")}
          </div>` : ""}
        </div>`;
    }
  }
}

/* ================= DEDICATED TOURNAMENT DETAIL PAGE (LIQUIPEDIA STYLE) ================= */

async function openTournamentPage(leagueId, subtab = "bracket") {
  STATE.activeTourId = String(leagueId);
  STATE.activeTourSubtab = subtab;
  STATE.tourSeriesStage = "all";
  STATE.tourSelectedTeam = "";
  STATE.tourSeriesQuery = "";
  switchTab("tournament-detail", "pro");

  const bodyEl = document.getElementById("tourDetailBody");
  if (!STATE.tournamentsData && bodyEl) {
    bodyEl.innerHTML = `<div class="loading">🏆 Loading tournament bracket, standings &amp; hero statistics...</div>`;
  }
  await ensureTournamentsData();
  renderTournamentDetailPage(STATE.activeTourId);
}

function renderSeriesGamesPills(games) {
  if (!games || !games.length) return "";
  return `<div class="bm-games">
    ${games
      .map(
        (g) => `<button class="bm-game-pill" data-mid="${g.match_id}" title="Analyze Game ${g.num} (${g.rad_score}-${g.dire_score} • ${fmtTime(g.duration)})">G${g.num}</button>`
      )
      .join("")}
  </div>`;
}

function renderBracketMatchCard(s, isGrandFinal = false) {
  if (!s) return "";
  const isFa = STATE.lang === "fa";
  const aWin = s.winner === "a";
  const bWin = s.winner === "b";
  return `<div class="bm-card ${isGrandFinal ? "gf" : ""}">
    <div class="bm-meta">
      <span>${isGrandFinal ? (isFa ? "🏆 فینال بزرگ" : "🏆 GRAND FINAL") : esc(s.format || "Bo3")}</span>
      ${renderSeriesGamesPills(s.games)}
    </div>
    <div class="bm-team ${aWin ? "win" : bWin ? "loss" : ""}">
      <div class="bm-t-left">${teamLogoHtml(s.team_a?.logo, s.team_a?.name, "sm")}<span class="bm-t-name">${esc(s.team_a?.name || "TBD")}</span></div>
      <span class="bm-score tabular-nums">${s.score_a}</span>
    </div>
    <div class="bm-team ${bWin ? "win" : aWin ? "loss" : ""}">
      <div class="bm-t-left">${teamLogoHtml(s.team_b?.logo, s.team_b?.name, "sm")}<span class="bm-t-name">${esc(s.team_b?.name || "TBD")}</span></div>
      <span class="bm-score tabular-nums">${s.score_b}</span>
    </div>
  </div>`;
}

function renderSeriesRowCard(s) {
  const isFa = STATE.lang === "fa";
  const aWin = s.winner === "a";
  const bWin = s.winner === "b";
  const stageMap = isFa
    ? { grand_final: "فینال بزرگ", playoffs: "پلی‌آف", group: "مرحله گروهی" }
    : { grand_final: "GRAND FINAL", playoffs: "PLAYOFFS", group: "GROUP STAGE" };
  const stageCls = s.stage === "grand_final" ? "gf" : s.stage === "playoffs" ? "po" : "gs";
  return `<div class="ts-series-row">
    <div class="ts-sr-top">
      <span class="ts-stage-pill ${stageCls}">${stageMap[s.stage] || (isFa ? "سری" : "SERIES")}</span>
      <span class="ts-fmt-tag">${esc(s.format || "Bo3")} &bull; ${fmtShortDate(s.start_time)}</span>
      ${renderSeriesGamesPills(s.games)}
    </div>
    <div class="ts-sr-main">
      <div class="lp-team-side left">
        ${teamLogoHtml(s.team_a?.logo, s.team_a?.name)}
        <span class="lp-team-name ${aWin ? "win" : ""}">${esc(s.team_a?.name)}</span>
      </div>
      <div class="ts-sr-score tabular-nums">
        <span class="${aWin ? "win" : ""}">${s.score_a}</span>
        <span class="sep">–</span>
        <span class="${bWin ? "win" : ""}">${s.score_b}</span>
      </div>
      <div class="lp-team-side right">
        <span class="lp-team-name ${bWin ? "win" : ""}">${esc(s.team_b?.name)}</span>
        ${teamLogoHtml(s.team_b?.logo, s.team_b?.name)}
      </div>
    </div>
  </div>`;
}

function renderTournamentDetailPage(leagueId) {
  const data = STATE.tournamentsData?.tournaments?.[String(leagueId)];
  const dict = I18N[STATE.lang] || I18N.en;
  const isFa = STATE.lang === "fa";

  const bodyEl = document.getElementById("tourDetailBody");
  if (!data) {
    if (bodyEl) bodyEl.innerHTML = `<div class="loading">Tournament details are syncing. Please refresh in a moment.</div>`;
    return;
  }

  const s = data.summary;

  // Quick tournament switcher pills with official logos
  const swEl = document.getElementById("tdQuickSwitch");
  if (swEl && STATE.proFeed?.tournaments) {
    swEl.innerHTML = STATE.proFeed.tournaments
      .map(
        (t) => `<button class="td-sw-pill ${String(t.league_id) === String(leagueId) ? "active" : ""}" data-lid="${t.league_id}">${tourLogoHtml(t.name, "xs")}<span>${esc(t.name)}</span></button>`
      )
      .join("");
    swEl.querySelectorAll(".td-sw-pill").forEach((b) => {
      b.addEventListener("click", () => openTournamentPage(b.dataset.lid, STATE.activeTourSubtab));
    });
  }

  // Hero Header Card — Centered & Symmetrical with Official Tournament Logo
  const hdrEl = document.getElementById("tourDetailHeader");
  if (hdrEl) {
    const champHtml = s.champion
      ? `<div class="td-champ-strip">
          <div class="td-champ-side win">
            <span class="td-champ-lbl">🏆 ${isFa ? "قهرمان" : "CHAMPION"}</span>
            <div class="td-champ-team">${teamLogoHtml(s.champion_logo, s.champion, "lg")}<span>${esc(s.champion)}</span></div>
          </div>
          <div class="td-gf-mid tabular-nums">
            <div class="td-gf-score">${esc(s.gf_score || (isFa ? "فینال" : "Final"))}</div>
            <div class="td-gf-sub">${isFa ? "فینال بزرگ" : "GRAND FINAL"}</div>
          </div>
          <div class="td-champ-side right">
            <span class="td-champ-lbl">${isFa ? "نایب‌قهرمان" : "RUNNER-UP"}</span>
            <div class="td-champ-team"><span>${esc(s.runner_up)}</span>${teamLogoHtml(s.runner_up_logo, s.runner_up, "lg")}</div>
          </div>
        </div>`
      : "";

    hdrEl.innerHTML = `
      <div class="td-head-centered">
        ${tourLogoHtml(s.name, "lg")}
        <div class="td-head-meta">
          <div class="td-title-wrap">
            <span class="lp-tour-status ${s.status === "live" ? "live" : "t1"}">${s.status === "live" ? "● LIVE" : "TIER 1"}</span>
            <span class="ts-date tabular-nums">${fmtShortDate(s.start_time)} – ${fmtShortDate(s.latest_start_time)}</span>
          </div>
          <h1>${esc(s.name)}</h1>
        </div>
      </div>
      ${champHtml}
      <div class="td-kpi-bar tabular-nums">
        <div class="td-kpi"><span>${isFa ? "تیم‌ها" : "Teams"}</span><b>${s.team_count}</b></div>
        <div class="td-kpi"><span>${isFa ? "سری‌ها" : "Series"}</span><b>${s.series_count}</b></div>
        <div class="td-kpi"><span>${isFa ? "بازی‌ها" : "Games"}</span><b>${s.match_count}</b></div>
        <div class="td-kpi"><span>${isFa ? "هیروهای یونیک" : "Unique Heroes"}</span><b>${s.unique_heroes || "—"}</b></div>
        <div class="td-kpi"><span>${isFa ? "برد Radiant" : "Radiant WR"}</span><b style="color:${s.radiant_wr >= 50 ? "var(--radiant)" : "var(--dire)"}">${s.radiant_wr}%</b></div>
        <div class="td-kpi"><span>${isFa ? "میانگین زمان" : "Avg Duration"}</span><b>${fmtTime(s.avg_duration)}</b></div>
      </div>`;
  }

  // 4 Sub-tabs
  const tabsEl = document.getElementById("tourDetailTabs");
  if (tabsEl) {
    const tabs = [
      { key: "bracket", icon: "🏆", label: dict.td_bracket },
      { key: "groups", icon: "📊", label: dict.td_groups },
      { key: "series", icon: "⚔️", label: `${dict.td_series} (${(data.all_series || []).length})` },
      { key: "heroes", icon: "📈", label: dict.td_heroes },
    ];
    tabsEl.innerHTML = tabs
      .map(
        (tb) => `<button class="subtab-btn ${STATE.activeTourSubtab === tb.key ? "active" : ""}" data-tst="${tb.key}">${tb.icon} ${tb.label}</button>`
      )
      .join("");
    tabsEl.querySelectorAll(".subtab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.activeTourSubtab = btn.dataset.tst;
        syncRoute(false);
        renderTournamentDetailPage(leagueId);
      });
    });
  }

  // Render active subtab
  if (STATE.activeTourSubtab === "bracket") {
    const br = data.bracket || {};
    const ubRounds = br.upper_rounds || [];
    const lbRounds = br.lower_rounds || [];
    const gf = br.grand_final;

    const renderTrack = (rounds, trackTitle, trackCls, includeGf = false) => {
      if (!rounds.length && !includeGf) return "";
      const colsHtml = rounds
        .map(
          (r, rIdx) => `<div class="br-col ${rIdx < rounds.length - 1 || includeGf ? "has-next" : ""}">
            <div class="br-col-head">${esc(trRound(r.title))}</div>
            <div class="br-col-matches">${(r.series || []).map((sr) => `<div class="br-node">${renderBracketMatchCard(sr, false)}</div>`).join("")}</div>
          </div>`
        )
        .join("");
      const gfCol =
        includeGf && gf
          ? `<div class="br-col gf-col">
              <div class="br-col-head gf">🏆 ${isFa ? "فینال بزرگ" : "Grand Final"}</div>
              <div class="br-col-matches"><div class="br-node">${renderBracketMatchCard(gf, true)}</div></div>
            </div>`
          : "";
      return `<div class="br-section ${trackCls}">
        <div class="br-sec-title"><span>${trackTitle}</span><span class="br-hint">${isFa ? "برای آنالیز هر بازی روی G1/G2/G3 بزنید" : "← Scroll diagram • Tap G1/G2/G3 to analyze →"}</span></div>
        <div class="br-scroll ltr-lock">
          <div class="br-grid">${colsHtml}${gfCol}</div>
        </div>
      </div>`;
    };

    bodyEl.innerHTML =
      renderTrack(ubRounds, isFa ? "🏆 براکت بالایی و فینال بزرگ" : "🏆 Upper Bracket & Grand Final", "upper", true) +
      renderTrack(lbRounds, isFa ? "🔥 براکت حذفی (Lower Bracket)" : "🔥 Lower Bracket (Elimination)", "lower", false);
  } else if (STATE.activeTourSubtab === "groups") {
    const standings = data.standings || [];
    const gsSeries = data.group_series || [];

    const standingsHtml = `
      <div class="panel">
        <div class="panel-title">
          <span>📊 ${isFa ? "جدول رده‌بندی مرحله گروهی" : "Group Stage Standings"}</span>
          <div class="gs-legend">
            <span class="gsl-item upper">■ ${isFa ? "براکت بالایی" : "Upper"}</span>
            <span class="gsl-item lower">■ ${isFa ? "براکت پایینی" : "Lower"}</span>
            <span class="gsl-item elim">■ ${isFa ? "حذف‌شده" : "Eliminated"}</span>
          </div>
        </div>
        <div class="gs-table-wrap">
          <table class="gs-table">
            <thead>
              <tr>
                <th>#</th>
                <th>${isFa ? "تیم" : "Team"}</th>
                <th>${isFa ? "سری (W-D-L)" : "Series"}</th>
                <th>${isFa ? "مپ (W-L)" : "Maps"}</th>
                <th>${isFa ? "برد %" : "Win %"}</th>
              </tr>
            </thead>
            <tbody>
              ${standings
                .map(
                  (r) => `<tr class="zone-${r.zone}">
                    <td class="gs-rank tabular-nums">${r.rank}</td>
                    <td class="gs-team">${teamLogoHtml(r.logo, r.name, "sm")}<span>${esc(r.name)}</span></td>
                    <td class="tabular-nums"><b>${r.sw}</b>-${r.sd}-${r.sl}</td>
                    <td class="tabular-nums">${r.mw}-${r.ml}</td>
                    <td class="gs-wr tabular-nums">
                      <div class="gs-wr-cell">
                        <span style="color:${r.win_pct >= 55 ? "var(--radiant)" : r.win_pct >= 45 ? "var(--gold)" : "var(--dire)"}">${r.win_pct}%</span>
                        <div class="bar-track" style="width:54px"><div class="bar-fill" style="width:${r.win_pct}%;background:${r.win_pct >= 55 ? "var(--radiant)" : r.win_pct >= 45 ? "var(--gold)" : "var(--dire)"}"></div></div>
                      </div>
                    </td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>`;

    const gsMatchesHtml = gsSeries.length
      ? `<div class="panel">
          <div class="panel-title"><span>⚔️ ${isFa ? "نتایج دورهای گروهی" : "Group Stage Roundups & Results"} (${gsSeries.length})</span></div>
          <div class="ts-series-grid">${gsSeries.map(renderSeriesRowCard).join("")}</div>
        </div>`
      : "";

    bodyEl.innerHTML = standingsHtml + gsMatchesHtml;
  } else if (STATE.activeTourSubtab === "series") {
    const allS = data.all_series || [];
    const stFilter = STATE.tourSeriesStage;
    const selTeam = STATE.tourSelectedTeam;

    // Build complete roster of teams participating in this tournament with series counts & records
    const teamRosterMap = new Map();
    for (const sr of allS) {
      for (const side of ["a", "b"]) {
        const tm = side === "a" ? sr.team_a : sr.team_b;
        if (!tm?.name) continue;
        const k = tm.name.toLowerCase();
        if (!teamRosterMap.has(k)) {
          teamRosterMap.set(k, { key: k, name: tm.name, logo: tm.logo || "", series: 0, wins: 0, losses: 0 });
        }
        const entry = teamRosterMap.get(k);
        if (!entry.logo && tm.logo) entry.logo = tm.logo;
        entry.series += 1;
        if (sr.winner === side) entry.wins += 1;
        else if (sr.winner !== "draw") entry.losses += 1;
      }
    }
    const teamRoster = Array.from(teamRosterMap.values()).sort(
      (a, b) => b.wins - a.wins || b.series - a.series || a.name.localeCompare(b.name)
    );
    const activeTeamObj = selTeam ? teamRoster.find((t) => t.key === selTeam) : null;

    const list = allS.filter((sr) => {
      if (stFilter !== "all" && sr.stage !== stFilter) return false;
      if (selTeam) {
        const aK = (sr.team_a?.name || "").toLowerCase();
        const bK = (sr.team_b?.name || "").toLowerCase();
        if (aK !== selTeam && bK !== selTeam) return false;
      }
      return true;
    });

    bodyEl.innerHTML = `
      <div class="td-series-controls">
        <div class="td-stage-pills">
          ${[
            ["all", isFa ? "همه مراحل" : "All Stages"],
            ["grand_final", isFa ? "فینال بزرگ" : "Grand Final"],
            ["playoffs", isFa ? "پلی‌آف" : "Playoffs"],
            ["group", isFa ? "گروهی" : "Group Stage"],
          ]
            .map(([k, lbl]) => `<button class="lp-st-btn ${stFilter === k ? "active" : ""}" data-sst="${k}">${lbl}</button>`)
            .join("")}
        </div>
        <div class="td-team-filter-actions">
          <button id="openTeamPickerBtn" class="td-team-picker-btn ${activeTeamObj ? "active" : ""}" type="button">
            ${
              activeTeamObj
                ? `${teamLogoHtml(activeTeamObj.logo, activeTeamObj.name, "sm")}<span>${esc(activeTeamObj.name)}</span><span class="lp-st-cnt tabular-nums">${list.length}</span><span class="tp-caret">▾</span>`
                : `<span>🛡️ ${isFa ? "انتخاب تیم" : "Select Team"} (${teamRoster.length})</span><span class="tp-caret">▾</span>`
            }
          </button>
          ${
            activeTeamObj
              ? `<button id="clearSelectedTeamBtn" class="pill-btn" type="button" title="Show all teams">✕</button>`
              : ""
          }
        </div>
      </div>

      <div class="td-team-strip">
        <button class="td-team-chip ${!selTeam ? "active" : ""}" data-tkey="">
          <span>${isFa ? "همه تیم‌ها" : "All Teams"}</span>
          <span class="lp-st-cnt tabular-nums">${allS.length}</span>
        </button>
        ${teamRoster
          .map(
            (tm) => `<button class="td-team-chip ${selTeam === tm.key ? "active" : ""}" data-tkey="${esc(tm.key)}">
              ${teamLogoHtml(tm.logo, tm.name, "sm")}
              <span>${esc(tm.name)}</span>
              <span class="lp-st-cnt tabular-nums">${tm.series}</span>
            </button>`
          )
          .join("")}
      </div>

      <div class="ts-series-grid">
        ${list.length ? list.map(renderSeriesRowCard).join("") : `<div class="loading" style="grid-column:1/-1">${isFa ? "مسابقه‌ای برای این فیلتر پیدا نشد." : "No series match the selected stage & team."}</div>`}
      </div>`;

    bodyEl.querySelectorAll(".td-stage-pills .lp-st-btn").forEach((b) => {
      b.addEventListener("click", () => {
        STATE.tourSeriesStage = b.dataset.sst;
        renderTournamentDetailPage(leagueId);
      });
    });
    bodyEl.querySelectorAll(".td-team-chip").forEach((b) => {
      b.addEventListener("click", () => {
        STATE.tourSelectedTeam = b.dataset.tkey;
        renderTournamentDetailPage(leagueId);
      });
    });
    bodyEl.querySelector("#clearSelectedTeamBtn")?.addEventListener("click", () => {
      STATE.tourSelectedTeam = "";
      renderTournamentDetailPage(leagueId);
    });
    bodyEl.querySelector("#openTeamPickerBtn")?.addEventListener("click", () => {
      openTeamPickerModal(s.name, teamRoster, leagueId);
    });
  } else if (STATE.activeTourSubtab === "heroes") {
    const hs = data.hero_stats || {};
    const rawHeroes = (hs.heroes || []).slice();
    if (!rawHeroes.length) {
      bodyEl.innerHTML = `<div class="loading">Hero draft statistics are syncing for this tournament.</div>`;
    } else {
      const mostContested = rawHeroes.slice().sort((a, b) => b.contested - a.contested)[0];
      const mostPicked = rawHeroes.slice().sort((a, b) => b.picks - a.picks)[0];
      const mostBanned = rawHeroes.slice().sort((a, b) => b.bans - a.bans)[0];
      const minPicksWr = Math.max(5, Math.round((hs.total_games || 50) * 0.06));
      const bestWr = rawHeroes
        .filter((h) => h.picks >= minPicksWr)
        .sort((a, b) => b.wr - a.wr || b.picks - a.picks)[0] || rawHeroes[0];

      const sortKey = STATE.tourHeroSort;
      const sorted = rawHeroes.slice().sort((a, b) => {
        if (sortKey === "picks") return b.picks - a.picks || b.wr - a.wr;
        if (sortKey === "bans") return b.bans - a.bans || b.contested - a.contested;
        if (sortKey === "wr") return (b.picks >= 5 ? b.wr : -1) - (a.picks >= 5 ? a.wr : -1) || b.picks - a.picks;
        return b.contested - a.contested || b.picks - a.picks;
      });

      const spotCard = (lbl, h, metric) =>
        h
          ? `<div class="th-spot hero-clickable" data-hid="${h.id}">
              <img src="${esc(h.img)}" alt="${esc(h.name)}" />
              <div style="min-width:0">
                <div class="th-spot-lbl">${lbl}</div>
                <div class="th-spot-name">${esc(h.name)}</div>
                <div class="th-spot-val tabular-nums">${metric}</div>
              </div>
            </div>`
          : "";

      bodyEl.innerHTML = `
        <div class="th-spots-grid">
          ${spotCard(isFa ? "🔥 پرتقاضاترین" : "🔥 Most Contested", mostContested, `${mostContested.contest_pct}% (${mostContested.picks}p / ${mostContested.bans}b)`)}
          ${spotCard(isFa ? "⚔️ بیشترین پیک" : "⚔️ Most Picked", mostPicked, `${mostPicked.picks} ${isFa ? "پیک" : "picks"} • ${mostPicked.wr}% WR`)}
          ${spotCard(isFa ? "🚫 بیشترین بن" : "🚫 Most Banned", mostBanned, `${mostBanned.bans} ${isFa ? "بن" : "bans"} (${mostBanned.ban_pct}%)`)}
          ${spotCard(isFa ? "👑 بیشترین درصد برد" : "👑 Highest Win Rate", bestWr, `${bestWr.wr}% WR (${bestWr.picks} ${isFa ? "بازی" : "games"})`)}
        </div>

        <div class="panel">
          <div class="panel-title">
            <span>📈 ${isFa ? "آمار کامل پیک و بن هیروها" : "Liquipedia Draft Hero Statistics"} (${hs.total_games} ${isFa ? "بازی" : "Games"})</span>
            <div class="th-sort-pills">
              ${[
                ["contested", isFa ? "حضور P+B%" : "P+B %"],
                ["picks", isFa ? "بیشترین پیک" : "Most Picked"],
                ["bans", isFa ? "بیشترین بن" : "Most Banned"],
                ["wr", isFa ? "درصد برد" : "Win Rate"],
              ]
                .map(([k, lbl]) => `<button class="lp-st-btn ${sortKey === k ? "active" : ""}" data-hsort="${k}">${lbl}</button>`)
                .join("")}
            </div>
          </div>
          <div class="gs-table-wrap">
            <table class="gs-table th-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>${isFa ? "هیرو" : "Hero"}</th>
                  <th>${isFa ? "حضور %" : "P+B %"}</th>
                  <th>${isFa ? "پیک" : "Picks"}</th>
                  <th>${isFa ? "برد %" : "Win %"}</th>
                  <th>${isFa ? "بن" : "Bans"}</th>
                </tr>
              </thead>
              <tbody>
                ${sorted
                  .slice(0, 40)
                  .map(
                    (h, idx) => `<tr class="th-row hero-clickable" data-hid="${h.id}">
                      <td class="gs-rank tabular-nums">${idx + 1}</td>
                      <td class="th-hero-cell"><img src="${esc(h.img)}" alt="${esc(h.name)}" loading="lazy" /><span>${esc(h.name)}</span></td>
                      <td class="tabular-nums">
                        <div class="gs-wr-cell">
                          <b>${h.contest_pct}%</b>
                          <div class="bar-track" style="width:54px"><div class="bar-fill" style="width:${h.contest_pct}%;background:var(--brand-cerulean)"></div></div>
                        </div>
                      </td>
                      <td class="tabular-nums">${h.picks} <span class="muted">(${h.pick_pct}%)</span></td>
                      <td class="tabular-nums" style="font-weight:800;color:${h.picks ? (h.wr >= 55 ? "var(--radiant)" : h.wr >= 48 ? "var(--gold)" : "var(--dire)") : "var(--text-muted)"}">${h.picks ? `${h.wr}%` : "—"}</td>
                      <td class="tabular-nums">${h.bans} <span class="muted">(${h.ban_pct}%)</span></td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>`;

      bodyEl.querySelectorAll(".th-sort-pills .lp-st-btn").forEach((b) => {
        b.addEventListener("click", () => {
          STATE.tourHeroSort = b.dataset.hsort;
          renderTournamentDetailPage(leagueId);
        });
      });
      bodyEl.querySelectorAll(".hero-clickable").forEach((el) => {
        el.addEventListener("click", () => openHeroPage(Number(el.dataset.hid), null, "tournament-detail"));
      });
    }
  }

  // Wire all G1/G2/G3 game pills -> 4-Page Match Analyzer
  bodyEl.querySelectorAll(".bm-game-pill").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      openMatchAnalyzer(btn.dataset.mid);
    });
  });
}

function closeTeamPickerModal() {
  document.getElementById("teamPickerModal")?.classList.add("hidden");
  document.body.style.overflow = "";
}

function openTeamPickerModal(tourName, teamRoster, leagueId) {
  const modal = document.getElementById("teamPickerModal");
  const titleEl = document.getElementById("tpModalTitle");
  const gridEl = document.getElementById("tpTeamGrid");
  const searchEl = document.getElementById("tpSearchInput");
  const clearBtn = document.getElementById("tpClearTeamBtn");
  if (!modal || !gridEl) return;

  const isFa = STATE.lang === "fa";
  titleEl.innerHTML = `${tourLogoHtml(tourName, "sm")}<span>${isFa ? "انتخاب تیم در" : "Filter Matches by Team —"} ${esc(tourName)}</span>`;
  if (searchEl) {
    searchEl.value = "";
    searchEl.placeholder = isFa ? "جستجوی نام تیم..." : "Search participating team...";
  }
  if (clearBtn) clearBtn.textContent = isFa ? "نمایش همه تیم‌ها" : "All Teams";

  const renderCards = (qStr = "") => {
    const q = qStr.trim().toLowerCase();
    const filtered = teamRoster.filter((t) => !q || t.name.toLowerCase().includes(q));
    if (!filtered.length) {
      gridEl.innerHTML = `<div class="loading" style="grid-column:1/-1">${isFa ? "تیمی پیدا نشد." : "No team found."}</div>`;
      return;
    }
    gridEl.innerHTML = filtered
      .map(
        (t) => `<button class="tp-card ${STATE.tourSelectedTeam === t.key ? "active" : ""}" data-tkey="${esc(t.key)}" type="button">
          ${teamLogoHtml(t.logo, t.name)}
          <div class="tp-card-info">
            <div class="tp-card-name">${esc(t.name)}</div>
            <div class="tp-card-sub tabular-nums">${t.series} ${isFa ? "سری" : "series"} &bull; <span style="color:var(--radiant)">${t.wins}W</span>-<span style="color:var(--dire)">${t.losses}L</span></div>
          </div>
        </button>`
      )
      .join("");
    gridEl.querySelectorAll(".tp-card").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.tourSelectedTeam = btn.dataset.tkey;
        closeTeamPickerModal();
        renderTournamentDetailPage(leagueId);
      });
    });
  };

  renderCards("");
  if (searchEl) {
    searchEl.oninput = (e) => renderCards(e.target.value);
  }
  if (clearBtn) {
    clearBtn.onclick = () => {
      STATE.tourSelectedTeam = "";
      closeTeamPickerModal();
      renderTournamentDetailPage(leagueId);
    };
  }
  modal.classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

/* ================= OPTIONAL STEAM32 LOGIN & GUEST MODE ================= */

function getStoredUser() {
  const id = localStorage.getItem("d2mt_player_id") || "";
  if (!id) return null;
  let meta = {};
  try {
    meta = JSON.parse(localStorage.getItem("d2mt_player_meta") || "{}");
  } catch (_) {}
  return { id, name: meta.name || `Steam ${id}`, avatar: meta.avatar || "" };
}

function updateHeaderAuthBtn() {
  const btn = document.getElementById("steamAuthBtn");
  if (!btn) return;
  const isFa = STATE.lang === "fa";
  const user = getStoredUser();
  if (user) {
    btn.classList.add("signed-in");
    btn.innerHTML = `${user.avatar ? `<img class="sa-avatar" src="${esc(user.avatar)}" alt="" />` : `<span class="sa-dot on"></span>`}<span class="sa-name">${esc(user.name)}</span>`;
    btn.title = `${user.name} (Steam32: ${user.id})`;
  } else {
    btn.classList.remove("signed-in");
    btn.innerHTML = `<span class="sa-dot"></span><span class="sa-name">${isFa ? "ورود / مهمان" : "Login • Guest"}</span>`;
    btn.title = isFa ? "ورود اختیاری با Steam32 یا ادامه به عنوان مهمان" : "Optional Steam32 Login or browse as Guest";
  }
}

function closeSteamLoginModal() {
  document.getElementById("steamLoginModal")?.classList.add("hidden");
  document.body.style.overflow = "";
}

function openSteamLoginModal() {
  const modal = document.getElementById("steamLoginModal");
  const body = document.getElementById("slBody");
  if (!modal || !body) return;
  const isFa = STATE.lang === "fa";
  const user = getStoredUser();

  body.innerHTML = `
    ${
      user
        ? `<div class="sl-current">
            ${user.avatar ? `<img class="sl-cur-av" src="${esc(user.avatar)}" alt="" />` : `<div class="sl-cur-av mono">👤</div>`}
            <div style="min-width:0;flex:1">
              <div class="sl-cur-name">${esc(user.name)}</div>
              <div class="muted tabular-nums">Steam32 ID: ${esc(user.id)}</div>
            </div>
            <button id="slGoProfileBtn" class="pill-btn accent" type="button">${isFa ? "پروفایل من" : "My Profile"}</button>
          </div>`
        : `<div class="sl-guest-badge"><span>👤 ${isFa ? "حالت فعلی: مهمان (Guest)" : "Current Mode: Guest"}</span></div>`
    }
    <p class="sl-desc">${
      isFa
        ? "ورود کاملاً اختیاری است و فقط برای نمایش تب پروفایل خودتان استفاده می‌شود. شناسه Steam32 شما فقط روی مرورگر دستگاه خودتان ذخیره می‌شود و هیچ تداخلی با کاربران دیگر ندارد."
        : "Optional sign-in strictly for your Profile tab. Your Steam32 ID is saved privately in this browser only — other visitors never see it and accounts never collide."
    }</p>
    <form id="slForm" class="sl-form">
      <input id="slInput" type="text" inputmode="numeric" value="${esc(user?.id || "")}" placeholder="${isFa ? "شناسه Steam32 / Friend ID..." : "Enter Steam32 / Friend ID..."}" />
      <button type="submit" class="action-btn">${user ? (isFa ? "تغییر حساب" : "Switch Steam ID") : (isFa ? "ورود با Steam32" : "Sign In")}</button>
    </form>
    <div class="sl-footer-actions">
      ${
        user
          ? `<button id="slSignOutBtn" class="pill-btn sl-guest-btn" type="button">${isFa ? "خروج و ادامه به عنوان مهمان" : "Sign Out → Continue as Guest"}</button>`
          : `<button id="slGuestContinueBtn" class="pill-btn sl-guest-btn" type="button">${isFa ? "ادامه به عنوان مهمان (بدون ورود)" : "Continue as Guest"}</button>`
      }
    </div>
    <div class="sl-tip">💡 ${
      isFa
        ? "شناسه Friend ID همان عددی است که در پروفایل بازی Dota 2 زیر نام شما نمایش داده می‌شود."
        : "Find your Friend ID in Dota 2 → Profile right under your display name (make sure Expose Public Match Data is enabled)."
    }</div>`;

  body.querySelector("#slForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = body.querySelector("#slInput")?.value.trim() || "";
    if (!val || !/^\d+$/.test(val)) return;
    document.getElementById("playerIdInput").value = val;
    closeSteamLoginModal();
    switchTab("profile");
    loadProfile(val);
    syncRoute(false);
  });
  body.querySelector("#slGoProfileBtn")?.addEventListener("click", () => {
    closeSteamLoginModal();
    switchTab("profile");
  });
  body.querySelector("#slGuestContinueBtn")?.addEventListener("click", () => {
    closeSteamLoginModal();
  });
  body.querySelector("#slSignOutBtn")?.addEventListener("click", () => {
    localStorage.removeItem("d2mt_player_id");
    localStorage.removeItem("d2mt_player_meta");
    const inp = document.getElementById("playerIdInput");
    if (inp) inp.value = "";
    updateHeaderAuthBtn();
    renderProfileEmptyState();
    closeSteamLoginModal();
    if (STATE.currentTab === "profile") syncRoute(true);
  });

  modal.classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

/* ================= PROFILE TAB ================= */

function renderProfileEmptyState() {
  const el = document.getElementById("profileContent");
  if (!el) return;
  const isFa = STATE.lang === "fa";
  el.innerHTML = `
    <div class="profile-onboard">
      <div class="po-icon">🎮</div>
      <h2>${isFa ? "ورود اختیاری با Steam32" : "Sign In with Your Steam32 ID"}</h2>
      <p class="po-desc">${
        isFa
          ? "شناسه Steam32 (Friend ID) خود را وارد کنید تا آمار ۲۰ بازی اخیر، فرم برد/باخت، بهترین هیروها و هم‌تیمی‌های شما نمایش داده شود — یا بدون ورود به عنوان مهمان از بقیه بخش‌ها استفاده کنید."
          : "Enter your Dota 2 Friend ID (Steam32) to view your 20-game form, win/loss streak, signature heroes, and party peers — or continue browsing as a Guest."
      }</p>
      <form id="profileOnboardForm" class="po-form">
        <input id="poInput" type="text" inputmode="numeric" placeholder="${isFa ? "مثلاً 123456789" : "Enter your Steam32 / Friend ID..."}" />
        <button type="submit" class="action-btn">${isFa ? "ورود و نمایش پروفایل" : "Sign In & Load Profile"}</button>
      </form>
      <button id="poGuestBtn" class="pill-btn" type="button">${isFa ? "ادامه به عنوان مهمان ← بازگشت به متا" : "Continue as Guest → Browse Meta"}</button>
      <div class="po-tips">
        <span>💡 ${
          isFa
            ? "در بازی دوتا ۲ روی پروفایل خود کلیک کنید؛ عدد زیر نام کاربری شما (Friend ID) همان شناسه شماست."
            : "In Dota 2, open your Profile — the number under your name (Friend ID) is your Steam32 ID."
        }</span>
        <span>🔒 ${
          isFa
            ? "شناسه شما فقط روی مرورگر دستگاه خودتان ذخیره می‌شود — هر کاربر حساب جداگانه خودش را می‌بیند."
            : "Stored privately in your browser only — every visitor has their own isolated session."
        }</span>
      </div>
    </div>`;

  document.getElementById("profileOnboardForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = document.getElementById("poInput")?.value.trim() || "";
    if (val) {
      document.getElementById("playerIdInput").value = val;
      loadProfile(val);
      syncRoute(false);
    }
  });
  document.getElementById("poGuestBtn")?.addEventListener("click", () => switchTab("meta"));
}

async function loadProfile(playerId) {
  const el = document.getElementById("profileContent");
  if (!playerId || !/^\d+$/.test(playerId)) {
    renderProfileEmptyState();
    return;
  }
  localStorage.setItem("d2mt_player_id", playerId);
  el.innerHTML = `<div class="loading">${STATE.lang === "fa" ? "🔍 در حال دریافت پروفایل و آمار ۲۰ بازی اخیر از OpenDota..." : "🔍 Loading live profile &amp; 20-game stats from OpenDota..."}</div>`;

  try {
    const [prof, recent, heroes, peers] = await Promise.all([
      fetch(`https://api.opendota.com/api/players/${playerId}`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/recentMatches`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/heroes`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/peers`).then((r) => r.json()),
    ]);

    const pInfo = prof?.profile || {};
    localStorage.setItem(
      "d2mt_player_meta",
      JSON.stringify({ name: pInfo.personaname || `Steam ${playerId}`, avatar: pInfo.avatarfull || "" })
    );
    updateHeaderAuthBtn();
    STATE.lastProfileBundle = { playerId, prof, recent, heroes, peers };
    renderProfileData(STATE.lastProfileBundle);
  } catch (err) {
    el.innerHTML = `<div class="loading">${STATE.lang === "fa" ? "خطا در دریافت پروفایل:" : "Error loading profile:"} ${esc(err.message)}</div>`;
  }
}

function renderProfileData(bundle) {
  const el = document.getElementById("profileContent");
  if (!el || !bundle) return;
  const isFa = STATE.lang === "fa";
  const { playerId, prof, recent, heroes, peers } = bundle;
  const pInfo = prof?.profile || {};
  const list = Array.isArray(recent) ? recent.slice(0, 20) : [];
  let w = 0, rw = 0, rg = 0, dw = 0, dg = 0, sk = 0, sd = 0, sa = 0, sgpm = 0, sxpm = 0;
  const strip = list.map((m) => {
    const isRad = m.player_slot < 128;
    const won = (isRad && m.radiant_win) || (!isRad && !m.radiant_win);
    if (won) w++;
    if (isRad) { rg++; if (won) rw++; } else { dg++; if (won) dw++; }
    sk += m.kills; sd += m.deaths; sa += m.assists; sgpm += m.gold_per_min; sxpm += m.xp_per_min;
    return won;
  });
  const n = Math.max(list.length, 1);
  let streak = 0;
  const sWin = strip[0] ?? true;
  for (const r of strip) { if (r === sWin) streak++; else break; }

  el.innerHTML = `
    <div class="mvp-banner">
      <div class="mvp-left">
        ${pInfo.avatarfull ? `<img src="${esc(pInfo.avatarfull)}" style="width:48px;height:48px;border-radius:8px" />` : ""}
        <div>
          <div class="mvp-tag">Steam32 ID: ${esc(playerId)}</div>
          <div class="mvp-hero">${esc(pInfo.personaname || `Player ${playerId}`)}</div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
        <div class="source-pill" style="color:${sWin ? "var(--green)" : "var(--red)"};font-weight:900">
          ${sWin ? (isFa ? `🔥 ${streak} برد پیاپی` : `🔥 ${streak} WIN STREAK`) : (isFa ? `❄️ ${streak} باخت پیاپی` : `❄️ ${streak} LOSS STREAK`)}
        </div>
        <button id="clearProfileBtn" class="pill-btn" style="font-size:11px;padding:5px 9px">${isFa ? "تغییر شناسه" : "Switch ID"}</button>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-box"><div class="kpi-lbl">${isFa ? "درصد برد ۲۰ بازی" : "Last 20 WR"}</div><div class="kpi-val" style="color:${w/n>=0.5?"var(--green)":"var(--red)"}">${((w/n)*100).toFixed(1)}%</div><div class="muted">${w}W - ${list.length-w}L</div></div>
      <div class="kpi-box"><div class="kpi-lbl">${isFa ? "میانگین K/D/A" : "Avg K/D/A"}</div><div class="kpi-val">${(sk/n).toFixed(1)}/${(sd/n).toFixed(1)}/${(sa/n).toFixed(1)}</div><div class="muted">${isFa ? "نسبت" : "Ratio"} ${((sk+sa)/Math.max(sd,1)).toFixed(2)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">${isFa ? "میانگین GPM / XPM" : "Avg GPM / XPM"}</div><div class="kpi-val" style="color:var(--gold)">${Math.round(sgpm/n)} / ${Math.round(sxpm/n)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">${isFa ? "برد Radiant" : "Radiant WR"}</div><div class="kpi-val" style="color:var(--green)">${((rw/Math.max(rg,1))*100).toFixed(1)}%</div><div class="muted">${rw}W - ${rg-rw}L</div></div>
      <div class="kpi-box"><div class="kpi-lbl">${isFa ? "برد Dire" : "Dire WR"}</div><div class="kpi-val" style="color:var(--red)">${((dw/Math.max(dg,1))*100).toFixed(1)}%</div><div class="muted">${dw}W - ${dg-dw}L</div></div>
    </div>

    <div class="panel">
      <div class="panel-title"><span>${isFa ? "فرم ۲۰ بازی اخیر (جدیدترین به قدیمی‌ترین)" : "20-Match Form Strip (Newest → Oldest)"}</span></div>
      <div class="wl-strip">${strip.map((won) => `<div class="wl-pill ${won ? "w" : "l"}">${won ? "W" : "L"}</div>`).join("")}</div>
    </div>

    <div class="panel">
      <div class="panel-title"><span>${isFa ? "۱۰ بازی اخیر (برای آنالیز کلیک کنید)" : "Last 10 Matches (Tap to Analyze)"}</span></div>
      <div class="two-col">
        ${list.slice(0, 10).map((m, i) => {
          const h = heroInfo(m.hero_id);
          const won = strip[i];
          return `<div class="list-row clickable" data-mid="${m.match_id}" style="border-inline-start:3px solid ${won?"var(--green)":"var(--red)"}">
            <div class="list-left">
              <img src="${esc(h.img)}" />
              <div><div style="font-size:13px;font-weight:800">${esc(h.name)}</div><div class="muted">⏱ ${fmtTime(m.duration)} • ${m.match_id}</div></div>
            </div>
            <div style="text-align:end">
              <div style="font-size:13px;font-weight:900">${m.kills}/${m.deaths}/${m.assists}</div>
              <div style="font-size:10.5px;color:var(--gold)">${m.gold_per_min} / ${m.xp_per_min}</div>
            </div>
          </div>`;
        }).join("")}
      </div>
    </div>

    <div class="two-col">
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "بهترین هیروهای شما" : "Top Signature Heroes"}</span></div>
        ${(Array.isArray(heroes) ? heroes.slice(0, 8) : []).map((x) => {
          const h = heroInfo(x.hero_id);
          const wr = ((x.win / Math.max(x.games, 1)) * 100).toFixed(1);
          return `<div class="list-row">
            <div class="list-left"><img src="${esc(h.img)}" /><div><div style="font-size:13px;font-weight:800">${esc(h.name)}</div><div class="muted">${x.games} ${isFa ? "بازی" : "games"}</div></div></div>
            <div style="font-weight:900;color:${wr>=50?"var(--green)":"var(--red)"}">${wr}%</div>
          </div>`;
        }).join("")}
      </div>
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "بهترین هم‌تیمی‌ها" : "Top Party Friends (Peers)"}</span></div>
        ${(Array.isArray(peers) ? peers.slice(0, 8) : []).map((pr) => {
          const g = pr.with_games || pr.games || 0;
          const pw = pr.with_win || pr.win || 0;
          const wr = ((pw / Math.max(g, 1)) * 100).toFixed(1);
          return `<div class="list-row">
            <div class="list-left">${pr.avatarfull ? `<img class="round" src="${esc(pr.avatarfull)}" />` : ""}<div><div style="font-size:13px;font-weight:800">${esc(pr.personaname || pr.account_id)}</div><div class="muted">${g} ${isFa ? "بازی مشترک" : "games together"}</div></div></div>
            <div style="font-weight:900;color:${wr>=50?"var(--green)":"var(--red)"}">${wr}%</div>
          </div>`;
        }).join("")}
      </div>
    </div>`;

  el.querySelectorAll(".list-row.clickable").forEach((r) => {
    r.addEventListener("click", () => openMatchAnalyzer(r.dataset.mid));
  });
  document.getElementById("clearProfileBtn")?.addEventListener("click", () => {
    localStorage.removeItem("d2mt_player_id");
    localStorage.removeItem("d2mt_player_meta");
    STATE.lastProfileBundle = null;
    document.getElementById("playerIdInput").value = "";
    updateHeaderAuthBtn();
    renderProfileEmptyState();
    if (STATE.currentTab === "profile") syncRoute(true);
  });
}

/* ================= MATCH ANALYZER TAB ================= */

function openMatchAnalyzer(matchId) {
  STATE.activeMatchId = String(matchId);
  document.getElementById("matchIdInput").value = matchId;
  switchTab("analyze");
  analyzeMatch(String(matchId));
}

function buildGoldSvg(goldAdv, xpAdv) {
  if (!Array.isArray(goldAdv) || goldAdv.length < 2) {
    return `<div class="muted" style="padding:18px;text-align:center">Gold/XP timeline not parsed yet by OpenDota.</div>`;
  }
  const maxAbs = Math.max(5000, ...goldAdv.map(Math.abs), ...(xpAdv || []).map(Math.abs));
  const scale = Math.ceil(maxAbs / 5000) * 5000;
  const x0 = 48, x1 = 980, yTop = 12, yMid = 105, yBot = 198;
  const n = goldAdv.length;
  const pt = (i, v) => `${(x0 + (i / (n - 1)) * (x1 - x0)).toFixed(1)},${Math.max(yTop, Math.min(yBot, yMid - (v / scale) * (yMid - yTop))).toFixed(1)}`;
  const gPts = goldAdv.map((v, i) => pt(i, v)).join(" ");
  const xPts = Array.isArray(xpAdv) && xpAdv.length >= 2 ? xpAdv.slice(0, n).map((v, i) => pt(i, v)).join(" ") : "";

  return `<svg class="chart-svg" viewBox="0 0 1000 220" preserveAspectRatio="none">
    <rect x="${x0}" y="${yTop}" width="${x1-x0}" height="${yMid-yTop}" fill="rgba(74,222,128,0.06)"/>
    <rect x="${x0}" y="${yMid}" width="${x1-x0}" height="${yBot-yMid}" fill="rgba(248,113,113,0.06)"/>
    <line x1="${x0}" y1="${yMid}" x2="${x1}" y2="${yMid}" stroke="rgba(255,255,255,0.35)" stroke-width="1.5"/>
    <text x="42" y="${yTop+4}" fill="#9ca3af" font-size="11" text-anchor="end">+${scale/1000}K</text>
    <text x="42" y="${yMid+4}" fill="#9ca3af" font-size="11" text-anchor="end">0</text>
    <text x="42" y="${yBot+4}" fill="#9ca3af" font-size="11" text-anchor="end">-${scale/1000}K</text>
    <polygon points="${x0},${yMid} ${gPts} ${x1},${yMid}" fill="rgba(251,191,36,0.16)"/>
    ${xPts ? `<polyline points="${xPts}" fill="none" stroke="#38bdf8" stroke-width="2" stroke-dasharray="6,4"/>` : ""}
    <polyline points="${gPts}" fill="none" stroke="#fbbf24" stroke-width="3"/>
  </svg>`;
}

const IGNORED_TIMELINE_ITEMS = new Set([
  "tango","tango_single","flask","clarity","enchanted_mango","branches","faerie_fire",
  "ward_observer","ward_sentry","ward_dispenser","dust","smoke_of_deceit","tpscroll",
  "quelling_blade","circlet","gauntlets","slippers","mantle","ring_of_protection",
  "blight_stone","orb_of_venom","magic_stick","wind_lace","boots","infused_raindrop",
  "fluffy_hat","gloves","blades_of_attack","chainmail","cloak","sobi_mask","ring_of_regen",
  "ogre_axe","blade_of_alacrity","staff_of_wizardry","broadsword","claymore","mithril_hammer",
  "javelin","quarterstaff","helm_of_iron_will","morbid_mask","voodoo_mask","void_stone",
  "ring_of_health","energy_booster","vitality_booster","point_booster","platemail",
  "talisman_of_evasion","hyperstone","ultimate_orb","demon_edge","mystic_staff","reaver",
  "eagle","relic","crown","diadem","cornucopia","tiara_of_selemene","blood_grenade",
  "famango","great_famango","greater_famango","cheese","aegis","refresher_shard",
  "belt_of_strength","boots_of_elves","robe","shadow_amulet","ghost","ring_of_tarrasque",
  "blitz_knuckles","orb_of_frost","ring_of_basilius","headdress","buckler","magic_wand",
  "bracer","wraith_band","null_talisman","soul_ring","bottle","orb_of_corrosion",
]);

const RAD_TOWERS = [[24,78],[24,108],[22,138],[82,118],[62,136],[46,152],[160,174],[98,176],[58,174],[30,164],[37,170]];
const DIRE_TOWERS = [[40,24],[102,24],[138,28],[114,82],[138,62],[148,52],[174,122],[174,90],[170,62],[162,34],[169,41]];
const RAD_RAX = [[27,145],[18,145],[45,160],[40,155],[50,169],[50,178]];
const DIRE_RAX = [[146,24],[146,33],[152,43],[157,48],[166,54],[175,54]];

function buildMinimapSvg(m, wardDots = null) {
  let shapes = "";
  if (wardDots) {
    shapes = wardDots.map((w) => {
      const wx = Number(w.x);
      const wy = Number(w.y);
      if (w.kind === "sen") {
        const src = w.side === "rad" ? "./assets/wards/sen_rad.png" : "./assets/wards/sen_dire.png";
        return `<image href="${src}" x="${(wx - 6).toFixed(1)}" y="${(wy - 6).toFixed(1)}" width="12" height="12" opacity="0.96"/>`;
      }
      const src = w.side === "rad" ? "./assets/wards/obs_rad.png" : "./assets/wards/obs_dire.png";
      return `<circle cx="${wx}" cy="${wy}" r="10.5" fill="${w.color}" opacity="0.18"/><image href="${src}" x="${(wx - 7).toFixed(1)}" y="${(wy - 7).toFixed(1)}" width="14" height="14" opacity="0.98"/>`;
    }).join("");
  } else {
    const tr = m.tower_status_radiant || 0, td = m.tower_status_dire || 0;
    const rr = m.barracks_status_radiant || 0, rd = m.barracks_status_dire || 0;
    shapes += `<rect x="17" y="167" width="14" height="14" rx="2.5" fill="${m.radiant_win ? "#4ade80" : "#374151"}" stroke="#000" stroke-width="1.8"/>`;
    shapes += `<rect x="165" y="21" width="14" height="14" rx="2.5" fill="${!m.radiant_win ? "#f87171" : "#374151"}" stroke="#000" stroke-width="1.8"/>`;
    RAD_TOWERS.forEach(([x,y], i) => { shapes += `<circle cx="${x}" cy="${y}" r="4.6" fill="${(tr>>i)&1 ? "#4ade80" : "#2b3038"}" stroke="#000" stroke-width="1.4"/>`; });
    DIRE_TOWERS.forEach(([x,y], i) => { shapes += `<circle cx="${x}" cy="${y}" r="4.6" fill="${(td>>i)&1 ? "#f87171" : "#2b3038"}" stroke="#000" stroke-width="1.4"/>`; });
    RAD_RAX.forEach(([x,y], i) => { shapes += `<rect x="${x-3.2}" y="${y-3.2}" width="6.4" height="6.4" rx="1" fill="${(rr>>i)&1 ? "#22c55e" : "#2b3038"}" stroke="#000" stroke-width="1.2"/>`; });
    DIRE_RAX.forEach(([x,y], i) => { shapes += `<rect x="${x-3.2}" y="${y-3.2}" width="6.4" height="6.4" rx="1" fill="${(rd>>i)&1 ? "#ef4444" : "#2b3038"}" stroke="#000" stroke-width="1.2"/>`; });
  }
  return `<svg viewBox="0 0 200 200">
    <image href="./assets/minimap_742.png" x="0" y="0" width="200" height="200" preserveAspectRatio="none"/>
    <rect width="200" height="200" fill="${wardDots ? "rgba(0,0,0,0.22)" : "rgba(0,0,0,0.16)"}"/>
    ${shapes}
  </svg>`;
}

function itemImgByKey(key) {
  const clean = (key || "").replace(/^item_/, "").trim();
  return clean && STATE.constants ? `${STATE.constants.cdn_item_base}/${clean}.png` : "";
}

async function analyzeMatch(matchId) {
  const el = document.getElementById("analyzeContent");
  if (!matchId || !/^\d+$/.test(matchId)) {
    el.innerHTML = `<div class="loading">Enter a valid numeric Dota 2 Match ID.</div>`;
    return;
  }
  STATE.activeMatchId = String(matchId);
  if (STATE.currentTab === "analyze") syncRoute(false);
  el.innerHTML = `<div class="loading">🔎 Fetching full match ${esc(matchId)} from OpenDota...</div>`;

  try {
    const m = await fetch(`https://api.opendota.com/api/matches/${matchId}`).then((r) => r.json());
    if (!m || !m.players) {
      el.innerHTML = `<div class="loading">${STATE.lang === "fa" ? `مسابقه ${esc(matchId)} پیدا نشد.` : `Match ${esc(matchId)} not found.`}</div>`;
      return;
    }
    STATE.lastMatchData = m;
    renderAnalyzedMatch(m);
  } catch (err) {
    el.innerHTML = `<div class="loading">${STATE.lang === "fa" ? "خطا در آنالیز مسابقه:" : "Failed to analyze match:"} ${esc(err.message)}</div>`;
  }
}

function renderAnalyzedMatch(m) {
  const el = document.getElementById("analyzeContent");
  if (!el || !m || !m.players) return;
  const isFa = STATE.lang === "fa";
  const matchId = m.match_id;
  const prevPanel = el.querySelector(".subtab-btn.active")?.dataset.mp || "1";

  const radName = m.radiant_team?.name || m.radiant_name || "RADIANT";
  const direName = m.dire_team?.name || m.dire_name || "DIRE";
  const radLogo = m.radiant_team?.logo_url || "";
  const direLogo = m.dire_team?.logo_url || "";
  const radPlayers = m.players.filter((p) => p.player_slot < 128);
  const direPlayers = m.players.filter((p) => p.player_slot >= 128);

  // ---- PAGE 1: MAIN SCORECARD ----
  const renderTeam = (players, isDire) => `
    <div class="players-grid">
      ${players.map((p) => {
        const h = heroInfo(p.hero_id);
        const items = [0,1,2,3,4,5].map((i) => itemImg(p[`item_${i}`]));
        const neutral = itemImg(p.item_neutral);
        const hasScepter = Boolean(p.aghanims_scepter) || [0,1,2,3,4,5].some((i) => Number(p[`item_${i}`]) === 108);
        const hasShard = Boolean(p.aghanims_shard);
        return `<div class="p-card ${isDire ? "dire" : ""}">
          <div class="p-card-head"><span class="p-lvl">${p.level || 1}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(p.name || p.personaname || "Anonymous")}</span></div>
          <img class="hero" src="${esc(h.img)}" alt="${esc(h.name)}" />
          <div class="p-stats"><span style="color:var(--gold)">🪙 ${fmtK(p.net_worth || p.total_gold || 0)}</span><span>${p.kills}/${p.deaths}/${p.assists}</span></div>
          <div class="p-substats"><span>GPM <b>${p.gold_per_min}</b> / XPM <b>${p.xp_per_min}</b></span><span>LH ${p.last_hits}/${p.denies}</span></div>
          <div class="items-6">${items.map((src) => src ? `<img src="${esc(src)}" />` : `<div class="item-empty"></div>`).join("")}</div>
          <div class="p-extras">
            ${aghsHudHtml(hasScepter, hasShard)}
            <div class="neutral-orb">${neutral ? `<img src="${esc(neutral)}" />` : ""}</div>
          </div>
        </div>`;
      }).join("")}
    </div>`;

  const radByTower = radPlayers.slice().sort((a,b) => (b.tower_damage||0) - (a.tower_damage||0));
  const direByTower = direPlayers.slice().sort((a,b) => (b.tower_damage||0) - (a.tower_damage||0));
  const radByDmg = radPlayers.slice().sort((a,b) => (b.hero_damage||0) - (a.hero_damage||0));
  const direByDmg = direPlayers.slice().sort((a,b) => (b.hero_damage||0) - (a.hero_damage||0));
  const radGold = radPlayers.reduce((s,p) => s + (p.total_gold || p.net_worth || 0), 0);
  const direGold = direPlayers.reduce((s,p) => s + (p.total_gold || p.net_worth || 0), 0);
  const radGoldPct = ((radGold / Math.max(radGold + direGold, 1)) * 100).toFixed(1);

  const pb = (m.picks_bans || []).slice().sort((a, b) => (a.order || 0) - (b.order || 0));
  const radPicks = pb.filter((x) => x.is_pick && x.team === 0);
  const direPicks = pb.filter((x) => x.is_pick && x.team === 1);
  const bans = pb.filter((x) => !x.is_pick);
  const draftHtml = pb.length
    ? `<div class="panel">
        <div class="panel-title"><span>${isFa ? "درفت پیک و بن" : "Picks &amp; Bans Draft"}</span><span>${bans.length} ${isFa ? "بن" : "Bans"}</span></div>
        <div class="draft-wrap">
          <div>
            <div class="muted" style="margin-bottom:6px;color:var(--green);font-weight:800">${isFa ? `پیک‌های ${esc(radName)}` : `${esc(radName)} Picks`}</div>
            <div class="draft-team-row">${radPicks.map((x) => `<div class="draft-pick"><img src="${esc(heroInfo(x.hero_id).img)}" /><div class="draft-ord">#${(x.order || 0) + 1}</div></div>`).join("")}</div>
          </div>
          <div>
            <div class="muted" style="margin-bottom:6px;color:var(--red);font-weight:800">${isFa ? `پیک‌های ${esc(direName)}` : `${esc(direName)} Picks`}</div>
            <div class="draft-team-row">${direPicks.map((x) => `<div class="draft-pick"><img src="${esc(heroInfo(x.hero_id).img)}" /><div class="draft-ord">#${(x.order || 0) + 1}</div></div>`).join("")}</div>
          </div>
        </div>
        ${bans.length ? `<div class="bans-strip">${bans.map((x) => `<div class="ban-chip" title="${esc(heroInfo(x.hero_id).name)}"><img src="${esc(heroInfo(x.hero_id).img)}" /></div>`).join("")}</div>` : ""}
      </div>`
    : "";

  const page1Html = `
    <div class="panel">
      <div class="panel-title">
        <span class="team-head-title" style="color:var(--green)">${teamLogoHtml(radLogo, radName, "sm")} ${esc(radName)}</span>
        <span>${m.radiant_score} ${isFa ? "کیل" : "Kills"}</span>
      </div>
      ${renderTeam(radPlayers, false)}
      <div class="panel-title" style="margin-top:14px">
        <span class="team-head-title" style="color:var(--red)">${teamLogoHtml(direLogo, direName, "sm")} ${esc(direName)}</span>
        <span>${m.dire_score} ${isFa ? "کیل" : "Kills"}</span>
      </div>
      ${renderTeam(direPlayers, true)}
    </div>

    <div class="p1-bottom">
      <div class="panel" style="margin-bottom:0">
        <div class="panel-title"><span>${isFa ? "دمیج تاور و وضعیت نقشه" : "Tower Damage &amp; Map State"}</span></div>
        <div class="tower-grid">
          <div class="dmg-col">${radByTower.map((p) => `<div class="dmg-mini"><img src="${esc(heroInfo(p.hero_id).img)}"/><span>${p.tower_damage||0}</span></div>`).join("")}</div>
          <div class="minimap-wrap">${buildMinimapSvg(m)}</div>
          <div class="dmg-col">${direByTower.map((p) => `<div class="dmg-mini"><img src="${esc(heroInfo(p.hero_id).img)}"/><span>${p.tower_damage||0}</span></div>`).join("")}</div>
        </div>
      </div>
      <div class="panel" style="margin-bottom:0">
        <div class="panel-title"><span>${isFa ? "مجموع گلد • دمیج هیرو • K/D/A" : "Total Gold • Hero Damage • K/D/A"}</span></div>
        <div class="gold-compare">
          <span style="color:var(--green)">${Math.round(radGold/1000)}K</span>
          <div class="gold-track"><div class="gold-fill" style="width:${radGoldPct}%"></div></div>
          <span style="color:var(--red)">${Math.round(direGold/1000)}K</span>
        </div>
        ${[0,1,2,3,4].map((i) => {
          const rp = radByDmg[i], dp = direByDmg[i];
          if (!rp || !dp) return "";
          return `<div class="kda-row-web">
            <div class="dmg-mini"><img src="${esc(heroInfo(rp.hero_id).img)}"/><span>${rp.hero_damage||0}</span></div>
            <div class="kda-nums ltr-lock">
              <span style="color:#86efac">${rp.kills}</span><span style="color:#fca5a5">${rp.deaths}</span><span class="kda-div">${rp.assists}</span>
              <span style="color:#86efac">${dp.kills}</span><span style="color:#fca5a5">${dp.deaths}</span><span>${dp.assists}</span>
            </div>
            <div class="dmg-mini"><img src="${esc(heroInfo(dp.hero_id).img)}"/><span>${dp.hero_damage||0}</span></div>
          </div>`;
        }).join("")}
      </div>
    </div>
    ${draftHtml}`;

  // ---- PAGE 2: MOMENTUM, OBJECTIVES & HIGHLIGHTS ----
  const gAdv = m.radiant_gold_adv || [];
  const maxRadG = gAdv.length ? Math.max(...gAdv) : 0;
  const minDireG = gAdv.length ? Math.min(...gAdv) : 0;
  const peakRadStr = maxRadG > 0 ? `+${fmtK(maxRadG)} (${gAdv.indexOf(maxRadG)}m)` : "0";
  const peakDireStr = minDireG < 0 ? `+${fmtK(Math.abs(minDireG))} (${gAdv.indexOf(minDireG)}m)` : "0";
  const lastG = gAdv.length ? gAdv[gAdv.length - 1] : 0;
  const finalSwing = lastG > 0 ? `${radName} +${fmtK(lastG)}` : lastG < 0 ? `${direName} +${fmtK(Math.abs(lastG))}` : (isFa ? "برابر" : "Even");

  const objs = [];
  for (const ob of (m.objectives || [])) {
    const tp = ob.type || "", ts = fmtTime(ob.time || 0);
    if (tp === "CHAT_MESSAGE_FIRSTBLOOD") objs.push({ ts, icon: "🩸", text: isFa ? "فرست بلاد" : "First Blood", side: (ob.player_slot||0) < 128 ? "rad" : "dire" });
    else if (tp === "CHAT_MESSAGE_ROSHAN_KILL") {
      const s = ob.team === 2 ? "rad" : "dire";
      objs.push({ ts, icon: "🐉", text: isFa ? `کشتن Roshan (${s==="rad"?radName:direName})` : `Roshan slain (${s==="rad"?radName:direName})`, side: s });
    } else if (tp === "CHAT_MESSAGE_AEGIS") objs.push({ ts, icon: "🛡️", text: isFa ? "برداشتن Aegis" : "Aegis Picked Up", side: (ob.player_slot||0) < 128 ? "rad" : "dire" });
    else if (tp === "building_kill" && /rax|tower3|fort/.test(ob.key || "")) {
      const destRad = (ob.key || "").includes("goodguys");
      const nice = (ob.key || "").replace("npc_dota_goodguys_", "Rad ").replace("npc_dota_badguys_", "Dire ").replace(/_/g, " ");
      objs.push({ ts, icon: "🏰", text: nice, side: destRad ? "dire" : "rad" });
    }
  }

  const highlights = [];
  for (const p of m.players) {
    if (p.multi_kills?.["5"]) highlights.push({ lbl: "🔥 RAMPAGE!", val: `${p.multi_kills["5"]}x Rampage`, p });
    else if (p.multi_kills?.["4"]) highlights.push({ lbl: "⚡ ULTRA KILL", val: `${p.multi_kills["4"]}x Ultra Kill`, p });
  }
  const topDmg = m.players.reduce((a,b) => (b.hero_damage||0) > (a.hero_damage||0) ? b : a, m.players[0]);
  const topGpm = m.players.reduce((a,b) => (b.gold_per_min||0) > (a.gold_per_min||0) ? b : a, m.players[0]);
  const topTow = m.players.reduce((a,b) => (b.tower_damage||0) > (a.tower_damage||0) ? b : a, m.players[0]);
  const topKda = m.players.reduce((a,b) => ((b.kills+b.assists)/Math.max(b.deaths,1)) > ((a.kills+a.assists)/Math.max(a.deaths,1)) ? b : a, m.players[0]);
  for (const item of [
    { lbl: isFa ? "⚔️ بیشترین دمیج هیرو" : "⚔️ Top Hero Damage", val: (topDmg.hero_damage||0).toLocaleString(), p: topDmg },
    { lbl: isFa ? "💰 بالاترین GPM" : "💰 Highest GPM", val: `${topGpm.gold_per_min||0} GPM`, p: topGpm },
    { lbl: isFa ? "🏰 بیشترین دمیج تاور" : "🏰 Top Tower Damage", val: (topTow.tower_damage||0).toLocaleString(), p: topTow },
    { lbl: isFa ? "👑 بهترین K/D/A" : "👑 Best K/D/A", val: `${topKda.kills}/${topKda.deaths}/${topKda.assists}`, p: topKda },
  ]) { if (highlights.length < 4) highlights.push(item); }

  const parseBtn = !gAdv.length
    ? `<button class="pill-btn accent" id="reqParseBtn" style="margin-top:8px">${isFa ? "🔄 درخواست آنالیز ریپلی از OpenDota" : "🔄 Request OpenDota Replay Parse"}</button>`
    : "";

  const page2Html = `
    <div class="panel">
      <div class="panel-title"><span>${isFa ? "برتری گلد (طلایی) و XP (آبی) در طول بازی" : "Net Worth (Gold) &amp; XP (Blue) Advantage Over Time"}</span><span>▲ ${esc(radName)} / ▼ ${esc(direName)}</span></div>
      ${buildGoldSvg(m.radiant_gold_adv, m.radiant_xp_adv)}
      ${gAdv.length ? `<div class="peak-row">
        <span class="peak-tag rad">${isFa ? "اوج" : "Peak"} ${esc(radName)}: ${peakRadStr}</span>
        <span class="peak-tag">${isFa ? "اختلاف نهایی:" : "Final Swing:"} ${esc(finalSwing)}</span>
        <span class="peak-tag dire">${isFa ? "اوج" : "Peak"} ${esc(direName)}: ${peakDireStr}</span>
      </div>` : `<div style="text-align:center">${parseBtn}</div>`}
    </div>
    <div class="two-col">
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "آبجکتیوها و رویدادهای کلیدی" : "Key Objectives &amp; Milestones"}</span></div>
        ${objs.length ? `<div class="obj-grid">${objs.slice(0, 12).map((o) => `<div class="obj-item ${o.side}"><span class="obj-t">${o.ts}</span><span>${o.icon}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(o.text)}</span></div>`).join("")}</div>`
          : `<div class="muted" style="padding:18px;text-align:center">${isFa ? "آبجکتیوها پس از آنالیز ریپلی در OpenDota نمایش داده می‌شوند." : "Objectives available after OpenDota replay parse."}</div>`}
      </div>
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "برترین‌های مسابقه (MVPs)" : "Match Highlights &amp; MVPs"}</span></div>
        <div class="hl-grid">
          ${highlights.map((hl) => `<div class="hl-box">
            <img src="${esc(heroInfo(hl.p.hero_id).img)}"/>
            <div style="min-width:0"><div class="hl-lbl">${hl.lbl}</div><div class="hl-val">${esc(hl.val)}</div><div class="muted">${esc(hl.p.name || hl.p.personaname || "Anonymous")}</div></div>
          </div>`).join("")}
        </div>
      </div>
    </div>`;

  // ---- PAGE 3: LANING, BENCHMARKS & VISION ----
  const laneSpecs = [
    [isFa ? "تاپ لین" : "TOP LANE", 3, 1],
    [isFa ? "مید لین" : "MID LANE", 2, 2],
    [isFa ? "بات لین" : "BOT LANE", 1, 3],
  ];
  const lanesHtml = laneSpecs.map(([lname, rr, dr]) => {
    const rg = radPlayers.filter((p) => p.lane_role === rr);
    const dg = direPlayers.filter((p) => p.lane_role === dr);
    const rGold = rg.reduce((s,p) => s + (p.gold_t?.[10] || 0), 0);
    const dGold = dg.reduce((s,p) => s + (p.gold_t?.[10] || 0), 0);
    const rLh = rg.reduce((s,p) => s + (p.lh_t?.[10] || 0), 0);
    const dLh = dg.reduce((s,p) => s + (p.lh_t?.[10] || 0), 0);
    let cls = "even", wText = isFa ? "آنالیز نشده" : "UNPARSED";
    if (rGold || dGold) {
      const diff = rGold - dGold;
      if (diff > 500) { cls = "rad"; wText = `${radName.slice(0,12)} +${diff.toLocaleString()}`; }
      else if (diff < -500) { cls = "dire"; wText = `${direName.slice(0,12)} +${Math.abs(diff).toLocaleString()}`; }
      else { cls = "even"; wText = isFa ? "برابر" : "EVEN"; }
    }
    return `<div class="lane-box">
      <div class="lane-top"><span>${lname}</span><span class="lane-pill ${cls}">${esc(wText)}</span></div>
      <div class="lane-mid">
        <div class="lane-h">${rg.slice(0,3).map((p)=>`<img src="${esc(heroInfo(p.hero_id).img)}"/>`).join("")}</div>
        <div style="text-align:center;font-size:11px;font-weight:800">
          <div><span style="color:var(--green)">${rGold?fmtK(rGold):"—"}</span> vs <span style="color:var(--red)">${dGold?fmtK(dGold):"—"}</span></div>
          <div class="muted" style="font-size:10px">LH ${rLh} - ${dLh}</div>
        </div>
        <div class="lane-h">${dg.slice(0,3).map((p)=>`<img src="${esc(heroInfo(p.hero_id).img)}"/>`).join("")}</div>
      </div>
    </div>`;
  }).join("");

  const wardDots = [];
  for (const p of m.players) {
    const isRad = p.player_slot < 128;
    const side = isRad ? "rad" : "dire";
    const obsCol = isRad ? "#4ade80" : "#f87171";
    const senCol = isRad ? "#38bdf8" : "#f472b6";
    for (const w of (p.obs_log || []).slice(0, 15)) {
      if (w.x != null && w.y != null) {
        wardDots.push({
          x: Math.max(8, Math.min(192, ((w.x - 64) / 128) * 200)).toFixed(1),
          y: Math.max(8, Math.min(192, (1 - (w.y - 64) / 128) * 200)).toFixed(1),
          color: obsCol,
          kind: "obs",
          side,
        });
      }
    }
    for (const w of (p.sen_log || []).slice(0, 10)) {
      if (w.x != null && w.y != null) {
        wardDots.push({
          x: Math.max(8, Math.min(192, ((w.x - 64) / 128) * 200)).toFixed(1),
          y: Math.max(8, Math.min(192, (1 - (w.y - 64) / 128) * 200)).toFixed(1),
          color: senCol,
          kind: "sen",
          side,
        });
      }
    }
  }
  const sumF = (arr, fn) => arr.reduce((s,p) => s + (fn(p) || 0), 0);
  const supRows = m.players.slice().sort((a,b) =>
    ((b.obs_placed||0)*4 + (b.sen_placed||0)*2 + (b.hero_healing||0)/500 + (b.stuns||0)/10) -
    ((a.obs_placed||0)*4 + (a.sen_placed||0)*2 + (a.hero_healing||0)/500 + (a.stuns||0)/10)
  ).slice(0, 6);

  const page3Html = `
    <div class="panel">
      <div class="panel-title"><span>${isFa ? "تحلیل فاز لاینینگ (دقیقه ۱۰)" : "10-Minute Laning Phase Breakdown"}</span><span>${isFa ? "گلد و LH در دقیقه ۱۰" : "Gold @ 10m &amp; LH @ 10m"}</span></div>
      <div class="lanes-3">${lanesHtml}</div>
    </div>
    <div class="two-col">
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "بنچمارک عملکرد هیروها (صدک)" : "Hero Performance Benchmarks (Percentiles)"}</span><span>GPM • DMG • LH/m • KPM</span></div>
        ${m.players.map((p) => {
          const bm = p.benchmarks || {};
          const vals = [
            ["GPM", Math.round(bm.gold_per_min?.raw||0), Math.round((bm.gold_per_min?.pct||0)*100)],
            ["DMG", Math.round(bm.hero_damage_per_min?.raw||0), Math.round((bm.hero_damage_per_min?.pct||0)*100)],
            ["LH/m", (bm.last_hits_per_min?.raw||0).toFixed(1), Math.round((bm.last_hits_per_min?.pct||0)*100)],
            ["KPM", (bm.kills_per_min?.raw||0).toFixed(2), Math.round((bm.kills_per_min?.pct||0)*100)],
          ];
          const avg = Math.round(vals.reduce((s,v)=>s+v[2],0)/4);
          const barCol = (pct) => pct >= 85 ? "#fbbf24" : pct >= 60 ? "#4ade80" : "#64748b";
          return `<div class="bench-row-web ${p.player_slot>=128?"dire":""}">
            <div class="list-left"><img src="${esc(heroInfo(p.hero_id).img)}" style="width:36px;height:22px"/><span style="font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(p.name||p.personaname||"Anon")}</span></div>
            ${vals.map(([k,raw,pct]) => `<div><div style="display:flex;justify-content:space-between;font-size:10px"><span>${raw}</span><span style="color:${barCol(pct)};font-weight:800">${pct}%</span></div><div class="bar-track"><div class="bar-fill" style="width:${pct}%;background:${barCol(pct)}"></div></div></div>`).join("")}
            <div class="bench-avg">${avg}%</div>
          </div>`;
        }).join("")}
      </div>
      <div class="panel">
        <div class="panel-title"><span>${isFa ? "ساپورت، ویژن و نقشه واردها" : "Support, Vision &amp; Ward Map"}</span><span>${isFa ? "آبزرور / سنتری / دی‌وارد / استک" : "Obs / Sen / Dewards / Stacks"}</span></div>
        <div class="vision-top-grid">
          <div class="minimap-wrap" style="max-width:190px">${buildMinimapSvg(m, wardDots)}</div>
          <div class="vision-stats-4">
            <div class="v-card"><div class="muted" style="font-size:10px;font-weight:800">${isFa ? "وارد آبزرور" : "OBS PLACED"}</div><div style="font-size:15px;font-weight:900;margin-top:3px"><span style="color:var(--green)">${sumF(radPlayers,p=>p.obs_placed)}</span> / <span style="color:var(--red)">${sumF(direPlayers,p=>p.obs_placed)}</span></div></div>
            <div class="v-card"><div class="muted" style="font-size:10px;font-weight:800">${isFa ? "وارد سنتری" : "SENTRIES"}</div><div style="font-size:15px;font-weight:900;margin-top:3px"><span style="color:var(--green)">${sumF(radPlayers,p=>p.sen_placed)}</span> / <span style="color:var(--red)">${sumF(direPlayers,p=>p.sen_placed)}</span></div></div>
            <div class="v-card"><div class="muted" style="font-size:10px;font-weight:800">${isFa ? "دی‌وارد" : "DEWARDS"}</div><div style="font-size:15px;font-weight:900;margin-top:3px"><span style="color:var(--green)">${sumF(radPlayers,p=>(p.observer_kills||0)+(p.sentry_kills||0))}</span> / <span style="color:var(--red)">${sumF(direPlayers,p=>(p.observer_kills||0)+(p.sentry_kills||0))}</span></div></div>
            <div class="v-card"><div class="muted" style="font-size:10px;font-weight:800">${isFa ? "استک کمپ" : "STACKS"}</div><div style="font-size:15px;font-weight:900;margin-top:3px"><span style="color:var(--green)">${sumF(radPlayers,p=>p.camps_stacked)}</span> / <span style="color:var(--red)">${sumF(direPlayers,p=>p.camps_stacked)}</span></div></div>
          </div>
        </div>
        ${supRows.map((p) => `<div class="list-row" style="border-inline-start:3px solid ${p.player_slot<128?"var(--green)":"var(--red)"};font-size:11.5px">
          <div class="list-left"><img src="${esc(heroInfo(p.hero_id).img)}" style="width:34px;height:20px"/><span style="font-weight:800">${esc(p.name||p.personaname||"Anon")}</span></div>
          <div style="display:flex;gap:12px;font-weight:800">
            <span style="color:#fde047">${p.obs_placed||0}/${p.sen_placed||0}</span>
            <span style="color:var(--cyan)">${(p.observer_kills||0)+(p.sentry_kills||0)} ${isFa ? "دی‌وارد" : "dw"}</span>
            <span style="color:var(--green)">${fmtK(p.hero_healing||0)} ${isFa ? "هیل" : "heal"}</span>
            <span>${Math.round(p.stuns||0)}s</span>
          </div>
        </div>`).join("")}
      </div>
    </div>`;

  // ---- PAGE 4: MAJOR ITEM TIMINGS ----
  const renderTimings = (group, isDire) => group.map((p) => {
    const seen = new Set(), items = [];
    for (const entry of (p.purchase_log || [])) {
      const k = (entry.key || "").trim();
      if (!k || k.startsWith("recipe_") || IGNORED_TIMELINE_ITEMS.has(k) || seen.has(k)) continue;
      seen.add(k);
      const src = itemImgByKey(k);
      if (src) items.push({ src, min: Math.max(0, Math.floor((entry.time || 0) / 60)) });
      if (items.length >= 12) break;
    }
    return `<div class="timing-row ${isDire ? "dire" : ""}">
      <div class="list-left">
        <img src="${esc(heroInfo(p.hero_id).img)}"/>
        <div style="min-width:0"><div style="font-size:12.5px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(p.name||p.personaname||"Anon")}</div><div class="muted">NW ${fmtK(p.net_worth||p.total_gold||0)} • GPM ${p.gold_per_min}</div></div>
      </div>
      <div class="timing-strip ltr-lock">
        ${items.length ? items.map((it, idx) => `<div class="t-node"><img src="${esc(it.src)}"/><span>${it.min}m</span></div>${idx < items.length - 1 ? '<span class="t-arrow">›</span>' : ""}`).join("")
          : `<span class="muted">${isFa ? "تایمینگ آیتم‌ها پس از آنالیز ریپلی در OpenDota در دسترس است." : "Purchase log available after OpenDota replay parse"}</span>`}
      </div>
    </div>`;
  }).join("");

  const page4Html = `
    <div class="panel">
      <div class="panel-title"><span class="team-head-title" style="color:var(--green)">${teamLogoHtml(radLogo, radName, "sm")} ${esc(radName)} — ${isFa ? "تایمینگ آیتم‌های اصلی" : "Major Item Timings"}</span></div>
      ${renderTimings(radPlayers, false)}
      <div class="panel-title" style="margin-top:14px"><span class="team-head-title" style="color:var(--red)">${teamLogoHtml(direLogo, direName, "sm")} ${esc(direName)} — ${isFa ? "تایمینگ آیتم‌های اصلی" : "Major Item Timings"}</span></div>
      ${renderTimings(direPlayers, true)}
    </div>`;

  el.innerHTML = `
    <div class="match-banner">
      <div class="mb-side">
        <div class="mb-score rad">${m.radiant_score}</div>
        ${teamLogoHtml(radLogo, radName, "lg")}
        <div class="mb-name rad">${esc(radName)}</div>
      </div>
      <div class="mb-center">
        <div class="mb-league">${tourLogoHtml(m.league?.name || "", "xs")}<span>${esc(m.league?.name || (isFa ? "مسابقه Dota 2" : "DOTA 2 MATCH"))}</span></div>
        <div class="mb-dur">⏱ ${fmtTime(m.duration)}</div>
        <div class="mb-win">🏆 ${isFa ? "برنده:" : "WINNER:"} ${esc(m.radiant_win ? radName : direName)} &bull; ID ${m.match_id}</div>
      </div>
      <div class="mb-side dire">
        <div class="mb-name dire">${esc(direName)}</div>
        ${teamLogoHtml(direLogo, direName, "lg")}
        <div class="mb-score dire">${m.dire_score}</div>
      </div>
    </div>

    <div class="match-subtabs">
      <button class="subtab-btn ${prevPanel === "1" ? "active" : ""}" data-mp="1">${isFa ? "۱. 📋 اسکورکارد" : "1. 📋 Scorecard"}</button>
      <button class="subtab-btn ${prevPanel === "2" ? "active" : ""}" data-mp="2">${isFa ? "۲. 📈 نمودار و آبجکتیوها" : "2. 📈 Momentum &amp; Objectives"}</button>
      <button class="subtab-btn ${prevPanel === "3" ? "active" : ""}" data-mp="3">${isFa ? "۳. 🎯 لاین‌ها، بنچمارک و ویژن" : "3. 🎯 Laning, Benchmarks &amp; Vision"}</button>
      <button class="subtab-btn ${prevPanel === "4" ? "active" : ""}" data-mp="4">${isFa ? "۴. ⏱️ تایمینگ آیتم‌ها" : "4. ⏱️ Item Timings"}</button>
      <button class="subtab-btn ${prevPanel === "all" ? "active" : ""}" data-mp="all">${isFa ? "📚 هر ۴ صفحه" : "📚 All 4 Pages"}</button>
    </div>

    <div class="match-page ${prevPanel === "1" || prevPanel === "all" ? "active" : ""}" data-mp-panel="1">${page1Html}</div>
    <div class="match-page ${prevPanel === "2" || prevPanel === "all" ? "active" : ""}" data-mp-panel="2">${page2Html}</div>
    <div class="match-page ${prevPanel === "3" || prevPanel === "all" ? "active" : ""}" data-mp-panel="3">${page3Html}</div>
    <div class="match-page ${prevPanel === "4" || prevPanel === "all" ? "active" : ""}" data-mp-panel="4">${page4Html}</div>`;

  el.querySelectorAll(".subtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.mp;
      el.querySelectorAll(".subtab-btn").forEach((b) => b.classList.toggle("active", b === btn));
      el.querySelectorAll(".match-page").forEach((p) => {
        p.classList.toggle("active", target === "all" || p.dataset.mpPanel === target);
      });
    });
  });

  const parseTrigger = el.querySelector("#reqParseBtn");
  if (parseTrigger) {
    parseTrigger.addEventListener("click", async () => {
      parseTrigger.textContent = isFa ? "⏳ درخواست آنالیز ثبت شد... حدود ۱ دقیقه بعد بروزرسانی کنید" : "⏳ Parse requested on OpenDota... refresh in ~1 min";
      parseTrigger.disabled = true;
      fetch(`https://api.opendota.com/api/request/${matchId}`, { method: "POST" }).catch(() => {});
    });
  }
}

/* ================= MOBILE TOUCH-HOVER (ZERO STICKY HOVER!) ================= */

function initMobileTouchHover() {
  const INTERACTIVE_SEL =
    ".hero-tile, .hero-clickable, .ts-card, .tp-card, .list-row.clickable, .lp-match-row.clickable, .rank-pill, .hn-pill, .subtab-btn, .td-team-chip, .bm-game-pill";
  let activeEl = null;

  const clearHover = () => {
    if (activeEl) {
      activeEl.classList.remove("touch-hover");
      activeEl = null;
    }
  };

  document.addEventListener(
    "touchstart",
    (e) => {
      clearHover();
      const target = e.target?.closest?.(INTERACTIVE_SEL);
      if (target) {
        activeEl = target;
        activeEl.classList.add("touch-hover");
      }
    },
    { passive: true }
  );
  document.addEventListener("touchmove", clearHover, { passive: true });
  document.addEventListener("touchend", () => setTimeout(clearHover, 120), { passive: true });
  document.addEventListener("touchcancel", clearHover, { passive: true });
}

/* ================= BOOTSTRAP ================= */

async function init() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    STATE.deferredPrompt = e;
    document.getElementById("installBtn").classList.remove("hidden");
  });
  document.getElementById("installBtn").addEventListener("click", async () => {
    if (!STATE.deferredPrompt) return;
    STATE.deferredPrompt.prompt();
    await STATE.deferredPrompt.userChoice;
    STATE.deferredPrompt = null;
    document.getElementById("installBtn").classList.add("hidden");
  });

  document.querySelectorAll(".nav-btn, .m-nav-btn").forEach((b) => {
    b.addEventListener("click", () => switchTab(b.dataset.tab));
  });
  document.getElementById("langBtn").addEventListener("click", () => {
    STATE.lang = STATE.lang === "en" ? "fa" : "en";
    localStorage.setItem("d2mt_lang", STATE.lang);
    initMobileTouchHover();
  applyLang();
  });
  document.getElementById("brandHome")?.addEventListener("click", () => switchTab("meta"));
  document.getElementById("heroDetailBackBtn")?.addEventListener("click", () => {
    goBackOr(STATE.prevTab === "tournament-detail" ? "pro" : (STATE.prevTab || "heroes"));
  });
  document.getElementById("tourDetailBackBtn")?.addEventListener("click", () => goBackOr("pro"));
  window.addEventListener("popstate", () => applyRouteFromHash(window.location.hash));
  window.addEventListener("hashchange", () => {
    if (!STATE.isRestoringRoute) applyRouteFromHash(window.location.hash);
  });
  document.getElementById("tpCloseBtn")?.addEventListener("click", closeTeamPickerModal);
  document.getElementById("teamPickerModal")?.addEventListener("click", (e) => {
    if (e.target.id === "teamPickerModal") closeTeamPickerModal();
  });
  document.getElementById("steamAuthBtn")?.addEventListener("click", openSteamLoginModal);
  document.getElementById("slCloseBtn")?.addEventListener("click", closeSteamLoginModal);
  document.getElementById("steamLoginModal")?.addEventListener("click", (e) => {
    if (e.target.id === "steamLoginModal") closeSteamLoginModal();
  });
  document.getElementById("proFilterInput").addEventListener("input", (e) => renderProFeed(e.target.value));
  document.getElementById("proLiveRefreshBtn")?.addEventListener("click", () => refreshLiveProMatches());
  document.getElementById("heroSearchInput")?.addEventListener("input", (e) => {
    STATE.heroSearch = e.target.value;
    renderHeroesExplorer();
  });
  document.getElementById("profileForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const pid = document.getElementById("playerIdInput").value.trim();
    loadProfile(pid);
    if (pid) syncRoute(false);
  });
  document.getElementById("analyzeForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const mid = document.getElementById("matchIdInput").value.trim();
    analyzeMatch(mid);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      const slModal = document.getElementById("steamLoginModal");
      if (slModal && !slModal.classList.contains("hidden")) {
        closeSteamLoginModal();
        return;
      }
      const tpModal = document.getElementById("teamPickerModal");
      if (tpModal && !tpModal.classList.contains("hidden")) {
        closeTeamPickerModal();
        return;
      }
      if (STATE.currentTab === "hero-detail") {
        goBackOr(STATE.prevTab === "tournament-detail" ? "pro" : (STATE.prevTab || "heroes"));
      } else if (STATE.currentTab === "tournament-detail") {
        goBackOr("pro");
      }
    }
  });

  initMobileTouchHover();
  applyLang();

  try {
    const [constants, meta, proFeed, builds] = await Promise.all([
      fetch("./data/constants.json").then((r) => r.json()),
      fetch("./data/meta.json").then((r) => r.json()),
      fetch("./data/pro_feed.json").then((r) => r.json()),
      fetch("./data/builds.json").then((r) => (r.ok ? r.json() : null)).catch(() => null),
    ]);
    STATE.constants = constants;
    STATE.meta = meta;
    STATE.proFeed = proFeed;
    STATE.builds = builds;

    renderMetaTab();
    renderHeroesExplorer();
    renderProFeed();
    refreshLiveProMatches();

    const savedPid = localStorage.getItem("d2mt_player_id") || "";
    if (savedPid) {
      document.getElementById("playerIdInput").value = savedPid;
      loadProfile(savedPid);
    } else {
      renderProfileEmptyState();
    }
    const firstProId = proFeed?.matches?.[0]?.match_id;
    if (firstProId && !window.location.hash.startsWith("#analyze/")) {
      STATE.activeMatchId = String(firstProId);
      document.getElementById("matchIdInput").value = firstProId;
      analyzeMatch(String(firstProId));
    }

    // Hydrate initial URL route cleanly (supports direct deep links + browser Back/Forward!)
    if (window.location.hash && window.location.hash !== "#") {
      await applyRouteFromHash(window.location.hash);
    } else {
      syncRoute(true);
    }
  } catch (err) {
    document.getElementById("metaUpdated").textContent = "Run publish_web_data or wait for GitHub Actions deploy to populate data.";
  }
}

init();
