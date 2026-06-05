# 👻 Phantom Claimer

An undetectable, lightweight automation tool designed to autonomously claim free games from the **Epic Games Store**. 

By leveraging the Chrome DevTools Protocol (CDP) instead of traditional headless browsing, Phantom Claimer completely bypasses modern anti-bot systems (like hCaptcha) by using a real, authenticated browser footprint.

## 🌟 Key Features

* **Zero-Detection Architecture:** Operates through a genuine Chrome instance, rendering standard bot-detection mechanisms useless.
* **No Authentication Handling:** Relies on your existing browser session. The tool never asks for, processes, or stores your passwords.
* **Multi-Account Capable:** Designed to support multiple isolated browser profiles with dynamic port assignment.
* **Smart Claiming:** Automatically detects already-owned games to prevent redundant processing and API rate-limiting.

## 🧠 How It Works

Unlike traditional automation frameworks (Selenium, Puppeteer, headless Playwright) that generate artificial browser fingerprints and get flagged by security checkpoints, Phantom Claimer takes a radically different approach:

    Traditional Bot:                    Phantom Claimer:
    ┌─────────────┐                     ┌──────────────────┐
    │ Bot Browser │ ← hCaptcha blocks   │ Real Chrome OS   │ ← Real human footprint
    │ (Headless)  │                     │ (CDP port 9222)  │
    │ Fake metrics│                     │ Real cookies/hist│
    └─────────────┘                     └────────┬─────────┘
                                                 │ CDP Protocol
                                        ┌────────┴─────────┐
                                        │  Automation      │
                                        │  Controller      │
                                        └──────────────────┘

By connecting to an already-running instance of Chrome via the **Chrome DevTools Protocol (CDP)**, the automation script merely acts as a remote control. To the target website, the traffic looks entirely organic.

## 🏗️ Technical Architecture & Flow

The system operates in a streamlined, six-step pipeline:

1. **Discovery:** Queries the public promotional API to fetch current and upcoming free titles without requiring authentication.
2. **Connection:** Establishes a secure WebSocket connection to the local Chrome instance via CDP (defaulting to `localhost:9222`).
3. **Navigation:** Directs the active browser tab to the specific promotional game slug.
4. **State Verification:** Evaluates the UI state to determine if the title is available ("Get") or already owned ("In Library").
5. **Execution:** Simulates human-like interactions to navigate the checkout process ("Get" → "Place Order" → "Accept Terms").
6. **Confirmation:** Listens for the successful order confirmation DOM elements before logging the transaction.

## 🛠️ Command Line Interface

The core script is designed to be flexible and easily integrated into automated pipelines or task schedulers.

| Flag | Description |
|------|-------------|
| `--info` | Fetches and displays current free games without initiating the claim process. |
| `--dry-run` | Navigates through the store but halts before clicking the final "Place Order" button. |
| `--port N` | Specifies a custom CDP port, allowing for multi-profile concurrency. |
| `--max-catalog N` | Crawls the 100% free base-game catalog up to a specified limit. |

## 🔒 Security & Privacy

* **Localhost Only:** The CDP connection is strictly bound to `127.0.0.1`, preventing remote access.
* **Session Persistence:** Cookies and sessions remain securely stored within your local `--user-data-dir`.
* **Minimal Logging:** The local `claimed_games.json` log only records game slugs, status flags, and timestamps.

## 🚀 Roadmap

- [ ] **Platform Expansion** — Implement CDP strategies for Steam promotional titles.
- [ ] **Alert System** — Webhook integrations for Telegram/Discord notifications upon successful claims.
- [ ] **Dashboard** — A lightweight Web UI to monitor claim history and upcoming promotions.

## 📄 License

Distributed under the MIT License. Use it, share it, improve it.
