<div align="center">
  <h1>🎮 Phantom Claimer</h1>
  <p><em>Automated Game Claiming Architecture</em></p>
  
  [![Status](https://img.shields.io/badge/Status-Active-success.svg)]()
  [![License](https://img.shields.io/badge/License-Proprietary-blue.svg)]()
</div>

---
## 🛠️ Tech Stack
![Python](https://img.shields.io/badge/-Python-black?style=flat-square) ![Selenium](https://img.shields.io/badge/-Selenium-black?style=flat-square) ![Chromium](https://img.shields.io/badge/-Chromium-black?style=flat-square)

---

# 👻 Phantom Claimer

Auto-claim free games from the **Epic Games Store** using your real Chrome browser. No detectable automation. No captcha issues.

## How It Works

Unlike traditional automation tools (Selenium, Puppeteer, Playwright headless) that get blocked by anti-bot systems like hCaptcha, Phantom Claimer uses a fundamentally different approach:

```
Traditional Bot:                    Phantom Claimer:
┌─────────────┐                     ┌──────────────────┐
│ Bot Browser │ ← hCaptcha blocks   │ YOUR Real Chrome │ ← hCaptcha sees a REAL human
│ (Playwright)│                     │   (CDP port 9222)│
│ Fake fingerprint                  │   Real fingerprint, cookies, history
└─────────────┘                     └────────┬─────────┘
                                             │ CDP Protocol
                                    ┌────────┴─────────┐
                                    │  Playwright       │
                                    │  (just clicks     │
                                    │   buttons for you)│
                                    └──────────────────┘
```

**Chrome DevTools Protocol (CDP)** lets Playwright connect to your already-running Chrome browser and control it — without modifying its fingerprint. To any website, it looks exactly like you browsing normally.

## Quick Start

### Prerequisites
- Python 3.10+
- Google Chrome
- A free Epic Games Store account

### Installation

```bash
git clone https://github.com/YOUR_USER/phantom-claimer.git
cd phantom-claimer
pip install -r requirements.txt
```

### Usage

### Usage (Multi-Account Setup)

We have simplified the process by including specific Windows Batch files for up to 3 different accounts. These scripts automatically handle launching isolated Chrome instances, applying specific CDP ports, and saving the claim history to separate files to avoid conflicts.

> ⚠️ **You MUST close ALL Chrome windows first** (including background processes) before running these.

1. **For your Primary Account:**
   Double-click `1_Lanzar_Cuenta_Principal.bat`
2. **For your Secondary Account:**
   Double-click `2_Lanzar_Cuenta_Secundaria.bat`
3. **For a Third Account:**
   Double-click `3_Lanzar_Cuenta_Tercera.bat`

**How it works during execution:**
- A custom Chrome browser will open.
- The terminal will pause and ask you to log into **Epic Games** (and Steam if using the dual scripts).
- Once logged in, switch back to the terminal and press any key to continue.
- The scripts will automatically run with the correct port and settings for that specific account.

#### Manual Usage via Terminal
If you want to run the scripts manually instead of using the `.bat` files:

```bash
# See what's free right now (no claiming)
python claimer.py --info

# Claim all free weekly games
python claimer.py

# Test run (navigates but doesn't click "Place Order")
python claimer.py --dry-run

# Use a custom CDP port for a different Chrome profile
python claimer.py --port 9223

# Crawl the 100% free base-game catalog (up to N items)
python claimer.py --max-catalog 50
```

## CLI Options

| Flag | Description |
|------|-------------|
| `--info` | Only show current free games, don't claim |
| `--dry-run` | Navigate to games but don't click "Place Order" |
| `--port N` | Chrome CDP port (default: 9222) |

## Architecture

```
phantom-claimer/
├── claimer.py          # Main script - finds and claims free games
├── requirements.txt    # Python dependencies
├── claimed_games.json  # Auto-generated claim history log
├── launch_chrome.ps1   # Helper: launch Chrome with CDP
└── README.md
```

### The Claim Flow

```
1. [Public API] Discover free games
   GET https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions
   → Returns current + upcoming free games (no auth needed)

2. [CDP] Connect to Chrome on port 9222
   → Playwright connects via WebSocket to your real browser

3. [CDP] Navigate to game page
   → store.epicgames.com/en-US/p/<game-slug>

4. [CDP] Check button state
   → "Get" = available | "In Library" = already owned

5. [CDP] Click "Get" → "Place Order" → "I Accept" (EU)
   → Epic processes the order using YOUR authenticated session

6. [CDP] Wait for "Thanks for your order!"
   → Game added to library ✅
```

## Important Technical Details

### Ports
- **CDP Port (9222)**: Chrome listens on this port for DevTools Protocol connections. Only accessible from `localhost` (127.0.0.1). Not exposed to the internet.
- You can change the port with `--port` if 9222 is already in use.

### Cookies & Session
- Cookies are stored in the `--user-data-dir` Chrome profile directory.
- Session persists between runs — you only login once.
- If your session expires, just login again in Chrome and re-run.

### Security
- **No passwords are stored** by this tool. Authentication is handled entirely by Chrome.
- The CDP connection is **localhost only** — no remote access.
- `claimed_games.json` only stores game slugs, status, and timestamps.
- The `--user-data-dir` contains your Epic session cookies. Treat it like a password.

### Known Limitations
- Chrome must be launched with `--remote-debugging-port` BEFORE any other Chrome process is running.
- The first run requires manual login in Chrome.
- If Epic shows a captcha at checkout, you have 60 seconds to solve it manually in Chrome.
- Only works with Epic Games Store (Steam support planned).

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ECONNREFUSED 127.0.0.1:9222` | Chrome was already running. Run `taskkill /F /IM chrome.exe` first, then relaunch with the flag. |
| `Not logged in` | Go to epicgames.com in the debug Chrome and sign in. |
| hCaptcha appears | Your Chrome session is new. Solve it manually once — won't appear again. |
| `Timeout waiting for button` | Page didn't load in time. Check internet and try again. |
| Games already in library | The claimer correctly detects owned games and skips them. |

## Roadmap

- [ ] 🎮 **Steam Support** — Same CDP approach for Steam free games
- [ ] 🔄 **Scheduled Runs** — Windows Task Scheduler integration
- [ ] 🔔 **Notifications** — Telegram/Discord alerts when games are claimed
- [ ] 🌐 **Multi-user** — Hosted service with Google login for friends
- [ ] 📊 **Dashboard** — Web UI showing claim history and upcoming games

## License

MIT — Use it, share it, improve it.
