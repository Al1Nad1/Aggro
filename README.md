<p align="center">
  <img src="docs/icon-512.png" alt="AGGRO Logo" width="118" />
</p>

<h1 align="center">AGGRO</h1>

<p align="center">
  <strong>Unified Dota 2 Analytics Suite — Web/Mobile PWA + 24/7 Telegram Match Bot</strong><br/>
  <em>Tier 1 Pro Tournaments • STRATZ Per-Rank Meta • All 128 Heroes Multi-Role Builds • Patch 7.42 Minimap • Bilingual EN / فارسی</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Dota%202-Patch%207.42a-0ea5e9?style=for-the-badge" alt="Patch 7.42a" />
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white" alt="Playwright" />
  <img src="https://img.shields.io/badge/PWA-iOS%20%26%20Android-38bdf8?style=for-the-badge" alt="PWA" />
  <img src="https://img.shields.io/badge/Telegram-Bot%20API-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram" />
  <img src="https://img.shields.io/badge/Hosting-100%25%20Free%20GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Hosted" />
</p>

<p align="center">
  <img src="docs/showcase/aggro_demo.gif" alt="AGGRO Live Product Walkthrough" width="100%" />
</p>

---

## Why AGGRO?

Named after Dota's iconic **Creep & Tower Aggro** mechanic, **AGGRO** combines a **24/7 Web & Mobile PWA** and an automated **Telegram Broadcast Bot** in one clean repository — powered entirely by live **STRATZ**, **OpenDota**, and **Liquipedia** data with **zero server costs**.

- **Privacy-First by Design:** No personal Steam IDs or tokens are ever committed or exposed on the public site. Every visitor enters **their own Steam32 Friend ID** (saved privately in their browser), and anyone who forks/clones enables **their own** `.env` or GitHub Secrets.
- **100% Live Patch Data:** Refreshed automatically every hour via GitHub Actions — combining Divine & Immortal role-queue statistics with live Tier 1 Pro tournament matches.

---

## Visual Showcase

### 1. Per-Rank Patch Meta & All 128 Heroes Multi-Role Explorer
Switch across all **8 Valve Ranks (`Herald` → `Immortal`) + Pro Scene** with official Valve Rank Medals, or search any of the **128 Dota 2 heroes** across all **256 viable lane roles** with live Divine/Immortal Win Rates, Tiers (`S+` to `C`), and Pro Scene picks/bans.

<table>
  <tr>
    <td width="50%">
      <img src="docs/showcase/web_meta.png" alt="AGGRO Patch Meta" width="100%" />
      <p align="center"><sub><b>Per-Rank Meta (Pos 1–5)</b> — Bayesian-ranked STRATZ Role-Queue</sub></p>
    </td>
    <td width="50%">
      <img src="docs/showcase/web_heroes.png" alt="AGGRO All 128 Heroes Explorer" width="100%" />
      <p align="center"><sub><b>All 128 Heroes Explorer</b> — Role filters, Tiers &amp; Pro stats</sub></p>
    </td>
  </tr>
</table>

### 2. Click Any Hero → Live Levels, Talents & Items + Official Patch 7.42 Minimap
Tap any hero (or lane badge like **Void Spirit Pos 1 / Pos 2 / Pos 3**) for live **Level 1–16 Skill Matrices**, **4-Tier Talent Trees**, and **Recipe-Deduplicated Item Timelines**. Inspect any pro or pub match across **4 synchronized pages** featuring the official **Patch 7.42 Dota 2 Minimap** for towers, barracks, ancients, and Observer/Sentry wards.

<table>
  <tr>
    <td width="50%">
      <img src="docs/showcase/web_build_modal.png" alt="AGGRO Hero Build Modal" width="100%" />
      <p align="center"><sub><b>Hero Build Modal</b> — Levels 1–16, Talent Tree &amp; Suggested Items</sub></p>
    </td>
    <td width="50%">
      <img src="docs/showcase/web_analyzer.png" alt="AGGRO Match Analyzer & Patch 7.42 Minimap" width="100%" />
      <p align="center"><sub><b>4-Page Match Analyzer</b> — Laning, Benchmarks &amp; Patch 7.42 Ward Map</sub></p>
    </td>
  </tr>
</table>

### 3. Installable Mobile PWA (iOS & Android)
Designed with a native bottom navigation bar, single-row swipeable pill strips, a native bottom-sheet Hero Build Modal, and a compact horizontal **5-player mobile scoreboard**.

<p align="center">
  <img src="docs/showcase/mobile_showcase.png" alt="AGGRO Mobile PWA Showcase" width="96%" />
</p>

### 4. Telegram Bot — 4-Slide Broadcast Match Carousels & Meta Cards
Automatically pushes finished Tier 1 pro matches and your personal matches to Telegram as **4-slide swipeable carousels** (Main HUD + Patch 7.42 Minimap, Gold/XP Momentum + Objectives, Laning + Benchmarks + Ward Map, and Item Timings) alongside on-demand `/meta` and `/build <hero>` commands.

<p align="center">
  <img src="docs/showcase/bot_carousel.jpg" alt="AGGRO Telegram 4-Slide Match Carousel" width="100%" />
</p>

<details>
<summary><b>Click to view Tier 1 Pro Tournament Feed &amp; Telegram Immortal Meta Card</b></summary>
<br/>
<table>
  <tr>
    <td width="50%"><img src="docs/showcase/web_pro.png" alt="Tier 1 Pro Tournament Feed" width="100%" /></td>
    <td width="50%"><img src="docs/showcase/bot_meta.jpg" alt="Telegram Immortal Meta Card" width="100%" /></td>
  </tr>
</table>
</details>

---

## Unified Architecture (Bot + Web/Mobile PWA)

```mermaid
flowchart TB
    subgraph DATA["Live Dota 2 Data Sources"]
        STRATZ["STRATZ GraphQL API<br/>Per-Rank Pos 1-5 Meta + 128-Hero Builds"]
        OD["OpenDota API<br/>Matches, Leagues, Teams & Player Profiles"]
        LP["Liquipedia API<br/>Tier 1 Tournaments + Patch 7.42 Minimap"]
    end

    subgraph CLOUD["24/7 Free GitHub Cloud"]
        GHP["deploy_pages.yml (Hourly)<br/>publish_web_data.py -> docs/data/*.json"]
        GHA["check_matches.yml (Every 30m)<br/>oneshot.py -> Playwright 4-Slide Carousels"]
    end

    subgraph CLIENTS["Unified User Experience"]
        PWA["AGGRO Web & Mobile PWA (GitHub Pages)<br/>Private Browser-Local Profile ID"]
        BOT["AGGRO Telegram Bot<br/>Bilingual EN / فارسی Menu + /build + /meta"]
    end

    STRATZ & OD & LP --> GHP --> PWA
    OD --> PWA
    STRATZ & OD & LP --> GHA --> BOT
    STRATZ & OD & LP -. "Local / Docker Interactive Mode" .-> BOT
```

### Repository Structure

```text
aggro/
├── docs/                                # Static Web & Mobile PWA (GitHub Pages)
│   ├── index.html                       # 5-tab SPA (Meta, Heroes, Pro, Profile, Analyze)
│   ├── app.js                           # Live OpenDota client, Hero Modal & Patch 7.42 SVG maps
│   ├── styles.css                       # Responsive desktop + mobile bottom-sheet design
│   ├── manifest.json & sw.js            # Installable iOS/Android PWA + offline shell cache
│   ├── icon-512.png / 192 / 180         # Cerulean-blue official Dota 2 AGGRO app icons
│   ├── assets/
│   │   ├── minimap_742.png              # Official Liquipedia Patch 7.42 Dota 2 minimap
│   │   └── ranks/*.png                  # Official Valve Rank Medals (Herald -> Immortal)
│   ├── data/*.json                      # Auto-refreshed hourly (meta, builds, pro_feed, constants)
│   └── showcase/                        # README demo GIF & desktop/mobile/bot screenshots
├── src/d2_tb/                           # Unified Python Core Engine
│   ├── main.py                          # Interactive Telegram bot entrypoint
│   ├── oneshot.py                       # Stateless 24/7 GitHub Actions alert runner
│   ├── publish_web_data.py              # Hourly STRATZ + OpenDota + Liquipedia data publisher
│   ├── bot/                             # Bilingual EN/FA keyboards, handlers (/build, /meta, etc.)
│   ├── clients/                         # StratzClient, OpenDotaClient, LiquipediaClient
│   ├── rendering/                       # Playwright HUD carousels + hero_builds.py analyzer
│   └── storage/                         # Persistent state.json deduplication & filters
├── .github/workflows/
│   ├── deploy_pages.yml                 # Hourly Web/Mobile PWA refresh & GitHub Pages deploy
│   └── check_matches.yml                # 30-minute 24/7 Telegram match alert workflow
├── tests/test_core.py                   # Unit tests
├── bot.py                               # Root convenience runner
├── Dockerfile & docker-compose.yml      # Optional containerized deployment
└── .env.example                         # Template for users' own private tokens
```

---

## Quick Start — Deploy Your Own AGGRO (Bot + Website)

Anyone can fork or clone this repository and enable **their own** private Telegram bot and hosted Web/Mobile PWA in minutes.

### Option A — 100% Free 24/7 Cloud (GitHub Pages + GitHub Actions)

1. **Fork this repository** to your own GitHub account.
2. **Add your private Repository Secrets** (`Settings → Secrets and variables → Actions → New repository secret`):
   | Secret | Required For | Where to Get It |
   | :--- | :--- | :--- |
   | `TELEGRAM_BOT_TOKEN` | Telegram Bot & 24/7 Alerts | [@BotFather](https://t.me/BotFather) |
   | `TELEGRAM_CHAT_ID` | 24/7 Telegram Alerts | [@userinfobot](https://t.me/userinfobot) |
   | `TARGET_PLAYER_ID` | Personal Match Alerts | Your numeric Dota 2 Friend ID (Steam32) |
   | `STRATZ_API_TOKEN` | Exact Per-Rank Meta & 128-Hero Builds | Free token at [stratz.com/api](https://stratz.com/api) |
3. **Enable GitHub Pages:** Go to `Settings → Pages → Source` and select **GitHub Actions**.
4. **Trigger Workflows:** Open the **Actions** tab and run **AGGRO — Deploy Web & Mobile PWA** and **AGGRO — Check Dota 2 Matches (24/7)**. Your website will go live at `https://<your-username>.github.io/<repo-name>/` and stay updated automatically every hour!

### Option B — Run Interactive Telegram Bot Locally or via Docker

```bash
git clone https://github.com/Al1Nad1/D2-MegaTracker.git
cd D2-MegaTracker
cp .env.example .env
# Edit .env and paste your own TELEGRAM_BOT_TOKEN, TARGET_PLAYER_ID, STRATZ_API_TOKEN
```

**Local Python (3.11+):**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python bot.py
```

**Docker:**
```bash
touch state.json
docker compose up -d --build
```

---

## Telegram Bot Commands

| Command | Description |
| :--- | :--- |
| `/start` | Open the bilingual (**English / فارسی**) interactive button menu |
| `/pro_latest` | Render & send the latest Tier 1 Pro match as a 4-slide carousel |
| `/tournaments` | List current Tier 1 tournaments from Liquipedia |
| `/test` | Render & send your own latest personal match carousel |
| `/profile` / `/player <id>` | 2-slide player profile, 20-game W/L form, top heroes & party peers |
| `/analyze <match_id>` | Deep-dive 4-slide carousel for any Dota 2 Match ID |
| `/meta [rank]` | Official Valve Rank Medal Top-5 Meta cards (Herald → Immortal / All) |
| `/build <hero> [1-5]` | Live STRATZ **Levels, Talents & Items** for any of the 128 heroes (e.g. `/build void spirit 2`) |
| `/filter_team` / `/filter_tournament` | Filter automatic pro alerts by favorite teams or events |
| `/pro_start` / `/monitor` | Subscribe to automatic Tier 1 pro & personal match alerts |

---

## License

Open-source for the Dota 2 community. Game icons, hero portraits, rank medals, and the Patch 7.42 minimap belong to Valve Corporation; live match & meta data powered by STRATZ, OpenDota, and Liquipedia.
