const I18N = {
  en: {
    tagline: "Pro Matches • STRATZ Meta • Analytics",
    tab_meta: "Patch Meta",
    tab_pro: "Tier 1 Pro",
    tab_profile: "Profile",
    tab_analyze: "Analyze",
    install_app: "Install App",
    meta_title: "Per-Rank Meta — Top 5 By Position",
    pro_title: "Tier 1 Pro Tournament Feed",
    pro_filter_ph: "Filter team or tournament...",
    profile_title: "Player Profile & 20-Game Form",
    profile_sub: "Enter any Steam32 / Dota 2 Friend ID for live stats",
    load_btn: "Load",
    analyze_title: "Match Deep-Dive Analyzer",
    analyze_sub: "Scorecard, Gold/XP Graph, Laning, Benchmarks, Vision & Item Timings",
    analyze_btn: "Analyze",
    lang_toggle: "🌐 فارسی",
    most_picked: "Most Picked",
    top_hero: "#1 Bracket Hero",
    loading: "Loading live data...",
  },
  fa: {
    tagline: "مسابقات پرو • متای STRATZ • آنالیز بازی",
    tab_meta: "متای پچ",
    tab_pro: "پرو Tier 1",
    tab_profile: "پروفایل",
    tab_analyze: "آنالیز",
    install_app: "نصب اپلیکیشن",
    meta_title: "متای هر رنک — ۵ هیروی برتر هر پست",
    pro_title: "مسابقات تورنمنت‌های Tier 1",
    pro_filter_ph: "جستجوی تیم یا تورنمنت...",
    profile_title: "پروفایل بازیکن و فرم ۲۰ بازی اخیر",
    profile_sub: "شناسه Steam32 / Friend ID خود یا هر بازیکن را وارد کنید",
    load_btn: "دریافت",
    analyze_title: "آنالیز کامل مسابقه",
    analyze_sub: "اسکورکارد، نمودار گلد/XP، لاین‌ها، بنچمارک و تایمینگ آیتم‌ها",
    analyze_btn: "آنالیز",
    lang_toggle: "🌐 English",
    most_picked: "پراستفاده‌ترین‌ها",
    top_hero: "هیروی شماره ۱ رنک",
    loading: "در حال دریافت داده‌های زنده...",
  },
};

const STATE = {
  lang: localStorage.getItem("d2mt_lang") || "en",
  constants: null,
  meta: null,
  proFeed: null,
  selectedRank: "immortal",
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
  if (STATE.meta) renderMetaRank(STATE.selectedRank);
}

function switchTab(tab) {
  document.querySelectorAll(".tab-view").forEach((s) => s.classList.remove("active"));
  document.getElementById(`tab-${tab}`)?.classList.add("active");
  document.querySelectorAll(".nav-btn, .m-nav-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tab);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ================= META TAB ================= */

function renderMetaTab() {
  if (!STATE.meta) return;
  const order = STATE.meta.order || Object.keys(STATE.meta.ranks);
  const pillsEl = document.getElementById("rankSelector");
  pillsEl.innerHTML = order
    .map((rk) => {
      const r = STATE.meta.ranks[rk];
      return `<button class="rank-pill ${rk === STATE.selectedRank ? "active" : ""}" style="--r-accent:${r.accent}" data-rank="${rk}">${r.icon} ${esc(r.name)}</button>`;
    })
    .join("");
  pillsEl.querySelectorAll(".rank-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      STATE.selectedRank = btn.dataset.rank;
      pillsEl.querySelectorAll(".rank-pill").forEach((x) => x.classList.toggle("active", x.dataset.rank === STATE.selectedRank));
      renderMetaRank(STATE.selectedRank);
    });
  });

  const upd = STATE.meta.updated_at ? new Date(STATE.meta.updated_at * 1000).toLocaleString() : "";
  document.getElementById("metaUpdated").textContent = `Updated: ${upd}`;
  renderMetaRank(STATE.selectedRank);
}

function renderMetaRank(rankKey) {
  const r = STATE.meta?.ranks?.[rankKey];
  if (!r) return;
  const dict = I18N[STATE.lang] || I18N.en;

  const mvpHtml = r.mvp
    ? `<div class="mvp-banner">
        <div class="mvp-left">
          <img src="${esc(r.mvp.img)}" alt="${esc(r.mvp.name)}" />
          <div>
            <div class="mvp-tag">👑 ${dict.top_hero} (${esc(r.name)})</div>
            <div class="mvp-hero">${esc(r.mvp.name)} &mdash; <span style="color:var(--green)">${r.mvp.wr}% WR</span></div>
          </div>
        </div>
        <div class="source-pill">${esc(r.source)}</div>
      </div>`
    : "";
  document.getElementById("metaMvpBar").innerHTML = mvpHtml;

  const gridEl = document.getElementById("metaGrid");
  gridEl.innerHTML = (r.positions || [])
    .map((col) => {
      const heroes = col.heroes || [];
      const top1 = heroes[0];
      const rest = heroes.slice(1, 5);
      const fmtSub = (h) => (r.key === "pro" ? `${h.picks}p / ${h.bans || 0}b` : h.pr ? `${fmtK(h.picks)} • ${h.pr}% PR` : `${fmtK(h.picks)} picks`);
      const wrColor = (w) => (w >= 54 ? "#4ade80" : w >= 51 ? "#fbbf24" : "#94a3b8");
      const barPct = (w) => Math.max(12, Math.min(100, ((w - 44) / 16) * 100)).toFixed(1);

      return `<div class="pos-col" style="--col-accent:${col.accent}">
        <div class="pos-head">
          <span class="pos-tag">${esc(col.code)}</span>
          <span class="pos-title">${esc(col.title)}</span>
          <span>${col.icon}</span>
        </div>
        ${top1 ? `<div class="top1-card">
          <img src="${esc(top1.img)}" alt="${esc(top1.name)}" />
          <div class="top1-ov">
            <div class="top1-top"><span class="crown-tag">👑 #1</span><span class="wr-tag">${top1.wr}%</span></div>
            <div class="top1-bot"><span class="top1-name">${esc(top1.name)}</span><span class="top1-picks">${fmtSub(top1)}</span></div>
          </div>
        </div>` : ""}
        ${rest.map((h, i) => `
          <div class="hero-row">
            <div class="hr-main">
              <div class="hr-rank">#${i + 2}</div>
              <img src="${esc(h.img)}" alt="${esc(h.name)}" />
              <div style="min-width:0">
                <div class="hr-name">${esc(h.name)}</div>
                <div class="hr-sub">${fmtSub(h)}</div>
              </div>
              <div class="hr-wr" style="color:${wrColor(h.wr)}">${h.wr}%</div>
            </div>
            <div class="bar-track"><div class="bar-fill" style="width:${barPct(h.wr)}%;background:${wrColor(h.wr)}"></div></div>
          </div>`).join("")}
      </div>`;
    })
    .join("");

  document.getElementById("metaMostPicked").innerHTML = `
    <div class="mp-label">🔥 ${dict.most_picked} (${esc(r.name)})</div>
    <div class="mp-chips">
      ${(r.most_picked || []).map((mp) => `
        <div class="mp-chip">
          <img src="${esc(mp.img)}" alt="${esc(mp.name)}" />
          <div>
            <div style="font-size:11.5px;font-weight:800">${esc(mp.name)}</div>
            <div style="font-size:10px;color:var(--muted)">${fmtK(mp.picks)} • <span style="color:${mp.wr >= 50 ? "var(--green)" : "var(--red)"}">${mp.wr}%</span></div>
          </div>
        </div>`).join("")}
    </div>`;
}

/* ================= PRO FEED TAB ================= */

function renderProFeed(filter = "") {
  if (!STATE.proFeed) return;
  const chipsEl = document.getElementById("tournamentsChips");
  chipsEl.innerHTML = (STATE.proFeed.tournaments || [])
    .slice(0, 12)
    .map((t) => `<button class="t-chip" data-q="${esc(t.name)}">🏆 ${esc(t.name)}</button>`)
    .join("");
  chipsEl.querySelectorAll(".t-chip").forEach((c) => {
    c.addEventListener("click", () => {
      const inp = document.getElementById("proFilterInput");
      inp.value = inp.value === c.dataset.q ? "" : c.dataset.q;
      renderProFeed(inp.value);
    });
  });

  const q = filter.trim().toLowerCase();
  const matches = (STATE.proFeed.matches || []).filter((m) =>
    !q ||
    (m.league_name || "").toLowerCase().includes(q) ||
    (m.radiant_name || "").toLowerCase().includes(q) ||
    (m.dire_name || "").toLowerCase().includes(q)
  );

  const grid = document.getElementById("proMatchesGrid");
  if (!matches.length) {
    grid.innerHTML = `<div class="loading">No Tier 1 matches found for "${esc(filter)}".</div>`;
    return;
  }

  grid.innerHTML = matches
    .map((m) => `
      <div class="match-card" data-mid="${m.match_id}">
        <div class="mc-league">🏆 ${esc(m.league_name)}</div>
        <div class="mc-teams">
          <div class="mc-side">
            ${teamLogoHtml(m.radiant_logo, m.radiant_name)}
            <span class="mc-team ${m.radiant_win ? "win" : ""}">${esc(m.radiant_name)}</span>
          </div>
          <span class="mc-score">${m.radiant_score} - ${m.dire_score}</span>
          <div class="mc-side dire">
            <span class="mc-team ${!m.radiant_win ? "win" : ""}">${esc(m.dire_name)}</span>
            ${teamLogoHtml(m.dire_logo, m.dire_name)}
          </div>
        </div>
        <div class="mc-foot">
          <span>⏱ ${fmtTime(m.duration)}</span>
          <span>ID ${m.match_id} &rarr;</span>
        </div>
      </div>`)
    .join("");

  grid.querySelectorAll(".match-card").forEach((card) => {
    card.addEventListener("click", () => openMatchAnalyzer(card.dataset.mid));
  });
}

/* ================= PROFILE TAB ================= */

async function loadProfile(playerId) {
  const el = document.getElementById("profileContent");
  if (!playerId || !/^\d+$/.test(playerId)) {
    el.innerHTML = `<div class="loading">Enter a valid numeric Steam32 ID above.</div>`;
    return;
  }
  localStorage.setItem("d2mt_player_id", playerId);
  el.innerHTML = `<div class="loading">🔍 Loading live profile &amp; 20-game stats from OpenDota...</div>`;

  try {
    const [prof, recent, heroes, peers] = await Promise.all([
      fetch(`https://api.opendota.com/api/players/${playerId}`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/recentMatches`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/heroes`).then((r) => r.json()),
      fetch(`https://api.opendota.com/api/players/${playerId}/peers`).then((r) => r.json()),
    ]);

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
        <div class="source-pill" style="color:${sWin ? "var(--green)" : "var(--red)"};font-weight:900">
          ${sWin ? `🔥 ${streak} WIN STREAK` : `❄️ ${streak} LOSS STREAK`}
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi-box"><div class="kpi-lbl">Last 20 WR</div><div class="kpi-val" style="color:${w/n>=0.5?"var(--green)":"var(--red)"}">${((w/n)*100).toFixed(1)}%</div><div class="muted">${w}W - ${list.length-w}L</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Avg K/D/A</div><div class="kpi-val">${(sk/n).toFixed(1)}/${(sd/n).toFixed(1)}/${(sa/n).toFixed(1)}</div><div class="muted">Ratio ${((sk+sa)/Math.max(sd,1)).toFixed(2)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Avg GPM / XPM</div><div class="kpi-val" style="color:var(--gold)">${Math.round(sgpm/n)} / ${Math.round(sxpm/n)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Radiant WR</div><div class="kpi-val" style="color:var(--green)">${((rw/Math.max(rg,1))*100).toFixed(1)}%</div><div class="muted">${rw}W - ${rg-rw}L</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Dire WR</div><div class="kpi-val" style="color:var(--red)">${((dw/Math.max(dg,1))*100).toFixed(1)}%</div><div class="muted">${dw}W - ${dg-dw}L</div></div>
      </div>

      <div class="panel">
        <div class="panel-title"><span>20-Match Form Strip (Newest → Oldest)</span></div>
        <div class="wl-strip">${strip.map((won) => `<div class="wl-pill ${won ? "w" : "l"}">${won ? "W" : "L"}</div>`).join("")}</div>
      </div>

      <div class="panel">
        <div class="panel-title"><span>Last 10 Matches (Tap to Analyze)</span></div>
        <div class="two-col">
          ${list.slice(0, 10).map((m, i) => {
            const h = heroInfo(m.hero_id);
            const won = strip[i];
            return `<div class="list-row clickable" data-mid="${m.match_id}" style="border-left:3px solid ${won?"var(--green)":"var(--red)"}">
              <div class="list-left">
                <img src="${esc(h.img)}" />
                <div><div style="font-size:13px;font-weight:800">${esc(h.name)}</div><div class="muted">⏱ ${fmtTime(m.duration)} • ${m.match_id}</div></div>
              </div>
              <div style="text-align:right">
                <div style="font-size:13px;font-weight:900">${m.kills}/${m.deaths}/${m.assists}</div>
                <div style="font-size:10.5px;color:var(--gold)">${m.gold_per_min} / ${m.xp_per_min}</div>
              </div>
            </div>`;
          }).join("")}
        </div>
      </div>

      <div class="two-col">
        <div class="panel">
          <div class="panel-title"><span>Top Signature Heroes</span></div>
          ${(Array.isArray(heroes) ? heroes.slice(0, 8) : []).map((x) => {
            const h = heroInfo(x.hero_id);
            const wr = ((x.win / Math.max(x.games, 1)) * 100).toFixed(1);
            return `<div class="list-row">
              <div class="list-left"><img src="${esc(h.img)}" /><div><div style="font-size:13px;font-weight:800">${esc(h.name)}</div><div class="muted">${x.games} games</div></div></div>
              <div style="font-weight:900;color:${wr>=50?"var(--green)":"var(--red)"}">${wr}%</div>
            </div>`;
          }).join("")}
        </div>
        <div class="panel">
          <div class="panel-title"><span>Top Party Friends (Peers)</span></div>
          ${(Array.isArray(peers) ? peers.slice(0, 8) : []).map((pr) => {
            const g = pr.with_games || pr.games || 0;
            const pw = pr.with_win || pr.win || 0;
            const wr = ((pw / Math.max(g, 1)) * 100).toFixed(1);
            return `<div class="list-row">
              <div class="list-left">${pr.avatarfull ? `<img class="round" src="${esc(pr.avatarfull)}" />` : ""}<div><div style="font-size:13px;font-weight:800">${esc(pr.personaname || pr.account_id)}</div><div class="muted">${g} games together</div></div></div>
              <div style="font-weight:900;color:${wr>=50?"var(--green)":"var(--red)"}">${wr}%</div>
            </div>`;
          }).join("")}
        </div>
      </div>`;

    el.querySelectorAll(".list-row.clickable").forEach((r) => {
      r.addEventListener("click", () => openMatchAnalyzer(r.dataset.mid));
    });
  } catch (err) {
    el.innerHTML = `<div class="loading">Error loading profile: ${esc(err.message)}</div>`;
  }
}

/* ================= MATCH ANALYZER TAB ================= */

function openMatchAnalyzer(matchId) {
  switchTab("analyze");
  document.getElementById("matchIdInput").value = matchId;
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

async function analyzeMatch(matchId) {
  const el = document.getElementById("analyzeContent");
  if (!matchId || !/^\d+$/.test(matchId)) {
    el.innerHTML = `<div class="loading">Enter a valid numeric Dota 2 Match ID.</div>`;
    return;
  }
  el.innerHTML = `<div class="loading">🔎 Fetching full match ${esc(matchId)} from OpenDota...</div>`;

  try {
    const m = await fetch(`https://api.opendota.com/api/matches/${matchId}`).then((r) => r.json());
    if (!m || !m.players) {
      el.innerHTML = `<div class="loading">Match ${esc(matchId)} not found.</div>`;
      return;
    }

    const radName = m.radiant_team?.name || m.radiant_name || "RADIANT";
    const direName = m.dire_team?.name || m.dire_name || "DIRE";
    const radLogo = m.radiant_team?.logo_url || "";
    const direLogo = m.dire_team?.logo_url || "";
    const radPlayers = m.players.filter((p) => p.player_slot < 128);
    const direPlayers = m.players.filter((p) => p.player_slot >= 128);

    const renderTeam = (players, isDire) => `
      <div class="players-grid">
        ${players.map((p) => {
          const h = heroInfo(p.hero_id);
          const items = [0,1,2,3,4,5].map((i) => itemImg(p[`item_${i}`]));
          const neutral = itemImg(p.item_neutral);
          return `<div class="p-card ${isDire ? "dire" : ""}">
            <div class="p-card-head"><span class="p-lvl">${p.level || 1}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(p.name || p.personaname || "Anonymous")}</span></div>
            <img class="hero" src="${esc(h.img)}" alt="${esc(h.name)}" />
            <div class="p-stats"><span style="color:var(--gold)">🪙 ${fmtK(p.net_worth || p.total_gold || 0)}</span><span>${p.kills}/${p.deaths}/${p.assists}</span></div>
            <div class="p-substats"><span>GPM <b>${p.gold_per_min}</b> / XPM <b>${p.xp_per_min}</b></span><span>LH ${p.last_hits}/${p.denies}</span></div>
            <div class="items-6">${items.map((src) => src ? `<img src="${esc(src)}" />` : `<div class="item-empty"></div>`).join("")}</div>
            <div class="p-extras">
              <div class="aghs-row">
                <span class="aghs-chip ${p.aghanims_scepter ? "on-scepter" : ""}">★ AGHS</span>
                <span class="aghs-chip ${p.aghanims_shard ? "on-shard" : ""}">♦ SHARD</span>
              </div>
              <div class="neutral-orb">${neutral ? `<img src="${esc(neutral)}" />` : ""}</div>
            </div>
          </div>`;
        }).join("")}
      </div>`;

    const pb = (m.picks_bans || []).slice().sort((a, b) => (a.order || 0) - (b.order || 0));
    const radPicks = pb.filter((x) => x.is_pick && x.team === 0);
    const direPicks = pb.filter((x) => x.is_pick && x.team === 1);
    const bans = pb.filter((x) => !x.is_pick);
    const draftHtml = pb.length
      ? `<div class="panel">
          <div class="panel-title"><span>Picks &amp; Bans Draft</span><span>${bans.length} Bans</span></div>
          <div class="draft-wrap">
            <div>
              <div class="muted" style="margin-bottom:6px;color:var(--green);font-weight:800">${esc(radName)} Picks</div>
              <div class="draft-team-row">${radPicks.map((x) => `<div class="draft-pick"><img src="${esc(heroInfo(x.hero_id).img)}" /><div class="draft-ord">#${(x.order || 0) + 1}</div></div>`).join("")}</div>
            </div>
            <div>
              <div class="muted" style="margin-bottom:6px;color:var(--red);font-weight:800">${esc(direName)} Picks</div>
              <div class="draft-team-row">${direPicks.map((x) => `<div class="draft-pick"><img src="${esc(heroInfo(x.hero_id).img)}" /><div class="draft-ord">#${(x.order || 0) + 1}</div></div>`).join("")}</div>
            </div>
          </div>
          ${bans.length ? `<div class="bans-strip">${bans.map((x) => `<div class="ban-chip" title="${esc(heroInfo(x.hero_id).name)}"><img src="${esc(heroInfo(x.hero_id).img)}" /></div>`).join("")}</div>` : ""}
        </div>`
      : "";

    el.innerHTML = `
      <div class="match-banner">
        <div class="mb-side">
          <div class="mb-score rad">${m.radiant_score}</div>
          ${teamLogoHtml(radLogo, radName, "lg")}
          <div class="mb-name rad">${esc(radName)}</div>
        </div>
        <div class="mb-center">
          <div class="mb-league">${esc(m.league?.name || "DOTA 2 MATCH")}</div>
          <div class="mb-dur">⏱ ${fmtTime(m.duration)}</div>
          <div class="mb-win">🏆 WINNER: ${esc(m.radiant_win ? radName : direName)} &bull; ID ${m.match_id}</div>
        </div>
        <div class="mb-side dire">
          <div class="mb-name dire">${esc(direName)}</div>
          ${teamLogoHtml(direLogo, direName, "lg")}
          <div class="mb-score dire">${m.dire_score}</div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-title">
          <span class="team-head-title" style="color:var(--green)">${teamLogoHtml(radLogo, radName, "sm")} ${esc(radName)}</span>
          <span>${m.radiant_score} Kills</span>
        </div>
        ${renderTeam(radPlayers, false)}
        <div class="panel-title" style="margin-top:14px">
          <span class="team-head-title" style="color:var(--red)">${teamLogoHtml(direLogo, direName, "sm")} ${esc(direName)}</span>
          <span>${m.dire_score} Kills</span>
        </div>
        ${renderTeam(direPlayers, true)}
      </div>

      ${draftHtml}

      <div class="panel">
        <div class="panel-title"><span>Gold (Yellow) &amp; XP (Blue) Advantage</span><span>▲ ${esc(radName)} / ▼ ${esc(direName)}</span></div>
        ${buildGoldSvg(m.radiant_gold_adv, m.radiant_xp_adv)}
      </div>

      <div class="panel">
        <div class="panel-title"><span>Hero Performance Benchmarks (OpenDota Percentiles)</span></div>
        <div class="two-col">
          ${m.players.map((p) => {
            const h = heroInfo(p.hero_id);
            const bm = p.benchmarks || {};
            const gPct = Math.round((bm.gold_per_min?.pct || 0) * 100);
            const dPct = Math.round((bm.hero_damage_per_min?.pct || 0) * 100);
            const lPct = Math.round((bm.last_hits_per_min?.pct || 0) * 100);
            const avg = Math.round((gPct + dPct + lPct) / 3);
            return `<div class="list-row" style="border-left:3px solid ${p.player_slot < 128 ? "var(--green)" : "var(--red)"}">
              <div class="list-left"><img src="${esc(h.img)}" /><div><div style="font-size:12.5px;font-weight:800">${esc(p.name || p.personaname || "Anonymous")}</div><div class="muted">GPM ${gPct}% • Dmg ${dPct}% • LH ${lPct}%</div></div></div>
              <div style="font-weight:900;color:var(--gold)">${avg}%</div>
            </div>`;
          }).join("")}
        </div>
      </div>`;
  } catch (err) {
    el.innerHTML = `<div class="loading">Failed to analyze match: ${esc(err.message)}</div>`;
  }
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
    applyLang();
  });
  document.getElementById("proFilterInput").addEventListener("input", (e) => renderProFeed(e.target.value));
  document.getElementById("profileForm").addEventListener("submit", (e) => {
    e.preventDefault();
    loadProfile(document.getElementById("playerIdInput").value.trim());
  });
  document.getElementById("analyzeForm").addEventListener("submit", (e) => {
    e.preventDefault();
    analyzeMatch(document.getElementById("matchIdInput").value.trim());
  });

  applyLang();

  try {
    const [constants, meta, proFeed] = await Promise.all([
      fetch("./data/constants.json").then((r) => r.json()),
      fetch("./data/meta.json").then((r) => r.json()),
      fetch("./data/pro_feed.json").then((r) => r.json()),
    ]);
    STATE.constants = constants;
    STATE.meta = meta;
    STATE.proFeed = proFeed;

    renderMetaTab();
    renderProFeed();

    const savedPid = localStorage.getItem("d2mt_player_id") || constants.default_player_id || "";
    if (savedPid) {
      document.getElementById("playerIdInput").value = savedPid;
      loadProfile(savedPid);
    }
    const firstProId = proFeed?.matches?.[0]?.match_id;
    if (firstProId) {
      document.getElementById("matchIdInput").value = firstProId;
      analyzeMatch(String(firstProId));
    }
  } catch (err) {
    document.getElementById("metaUpdated").textContent = "Run publish_web_data or wait for GitHub Actions deploy to populate data.";
  }
}

init();
