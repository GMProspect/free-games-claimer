"""
Phantom Claimer - Auto-claim free games from Epic Games Store
Uses Chrome DevTools Protocol (CDP) to control your real browser.
No detectable automation. No captcha issues.

Usage:
  1. Launch Chrome: chrome.exe --remote-debugging-port=9222 --user-data-dir=<path>
  2. Login to Epic Games Store in that Chrome
  3. Run: python claimer.py

Author: GM_Prospect
License: MIT
"""
import asyncio
import argparse
import requests
import json
import sys
import os
from datetime import datetime

# ═══════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════
CDP_PORT = 9222
CDP_URL = f"http://127.0.0.1:{CDP_PORT}"
EPIC_FREE_GAMES_URL = "https://store.epicgames.com/en-US/free-games"
LOG_FILE = "claimed_games.json"


# ═══════════════════════════════════════════
# STEP 1: Discover free games (no auth needed)
# ═══════════════════════════════════════════
def discover_free_games():
    """Fetch current and upcoming free games from Epic's public API."""
    url = "https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions"
    params = {"locale": "en-US", "country": "US", "allowCountries": "US"}

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f"  [!] Error fetching free games: {e}")
        return [], []

    games = data.get("data", {}).get("Catalog", {}).get("searchStore", {}).get("elements", [])
    free_now, upcoming = [], []

    for game in games:
        title = game.get("title", "???")
        promos = game.get("promotions")
        if not promos:
            continue

        for offer_group in promos.get("promotionalOffers", []):
            for offer in offer_group.get("promotionalOffers", []):
                if offer.get("discountSetting", {}).get("discountPercentage", 1) == 0:
                    free_now.append({
                        "title": title,
                        "end": offer.get("endDate", "")[:10],
                    })

        for offer_group in promos.get("upcomingPromotionalOffers", []):
            for offer in offer_group.get("promotionalOffers", []):
                upcoming.append({
                    "title": title,
                    "start": offer.get("startDate", "")[:10],
                })

    return free_now, upcoming


# ═══════════════════════════════════════════
# STEP 2: Claim via Chrome CDP + Playwright
# ═══════════════════════════════════════════
async def claim_games(dry_run=False):
    """Connect to Chrome via CDP and claim all free games."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("[!] Playwright not installed. Run: pip install playwright")
        return

    async with async_playwright() as p:
        # Connect to user's real Chrome
        print(f"\n[1/4] Connecting to Chrome on port {CDP_PORT}...")
        try:
            browser = await p.chromium.connect_over_cdp(CDP_URL)
            print("  [OK] Connected!")
        except Exception as e:
            print(f"  [!] Failed to connect: {e}")
            print(f"\n  HOW TO FIX:")
            print(f"  1. Close ALL Chrome windows")
            print(f"  2. Run: taskkill /F /IM chrome.exe")
            print(f'  3. Run: & "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port={CDP_PORT} --user-data-dir=C:\\Users\\%USERNAME%\\chrome_claimer')
            print(f"  4. Login to https://www.epicgames.com/store in that Chrome")
            print(f"  5. Run this script again")
            return

        context = browser.contexts[0]
        page = await context.new_page()

        # Navigate to free games page
        print("\n[2/4] Navigating to Epic Games Store...")
        await page.goto(EPIC_FREE_GAMES_URL, wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)

        # Verify login
        try:
            nav = page.locator('egs-navigation')
            is_logged_in = await nav.get_attribute('isloggedin', timeout=5000)
            if is_logged_in != 'true':
                print("  [!] Not logged in! Please login in Chrome and try again.")
                return
            display_name = await nav.get_attribute('displayname')
            print(f"  [OK] Logged in as: {display_name}")
        except:
            print("  [!] Could not verify login. Continuing anyway...")

        # Find free games
        print("\n[3/4] Finding free games...")
        await page.wait_for_timeout(2000)
        game_links = page.locator('a:has(span:text-is("Free Now"))')
        await page.wait_for_timeout(3000)

        count = await game_links.count()
        if count == 0:
            print("  No 'Free Now' games found (maybe already claimed all).")
            return

        # Collect URLs
        urls = []
        for i in range(count):
            href = await game_links.nth(i).get_attribute('href')
            if href:
                urls.append(f"https://store.epicgames.com{href}" if href.startswith('/') else href)

        print(f"  Found {len(urls)} free games")

        # Load claim history
        history = load_history()

        # Claim each game
        print(f"\n[4/4] Claiming {len(urls)} games...")
        results = []

        for i, url in enumerate(urls):
            game_slug = url.split('/')[-1]
            print(f"\n  [{i+1}/{len(urls)}] {game_slug}")

            await page.goto(url, wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)

            btn = page.locator('button[data-testid="purchase-cta-button"]')
            try:
                await btn.wait_for(timeout=10000)
                btn_text = (await btn.inner_text()).strip()
                print(f"    Button: '{btn_text}'")

                lower = btn_text.lower()
                if "in library" in lower or "biblioteca" in lower:
                    print(f"    [=] Already in library!")
                    results.append({"game": game_slug, "status": "already_owned", "time": now()})
                    continue

                if "requires base" in lower:
                    print(f"    [!] Requires base game. Skipping.")
                    results.append({"game": game_slug, "status": "requires_base", "time": now()})
                    continue

                if dry_run:
                    print(f"    [DRY RUN] Would click '{btn_text}' - skipping")
                    results.append({"game": game_slug, "status": "dry_run", "time": now()})
                    continue

                # CLICK GET
                print(f"    Clicking '{btn_text}'...")
                await btn.click(delay=150)
                await page.wait_for_timeout(3000)

                # Age gate
                cont = page.locator('button:has-text("Continue")')
                if await cont.count() > 0:
                    print("    Accepting age gate...")
                    await cont.click(delay=100)
                    await page.wait_for_timeout(2000)

                # Purchase iframe
                print("    Waiting for purchase window...")
                try:
                    await page.wait_for_selector('#webPurchaseContainer iframe', timeout=15000)
                    iframe = page.frame_locator('#webPurchaseContainer iframe')

                    place_order = iframe.locator('button:has-text("Place Order")')
                    await place_order.wait_for(timeout=10000)
                    await page.wait_for_timeout(1500)

                    print("    >>> Clicking 'Place Order' <<<")
                    await place_order.click(delay=150)

                    # EU agreement
                    try:
                        agree = iframe.locator('button:has-text("I Accept")')
                        await agree.wait_for(timeout=5000)
                        await agree.click(delay=100)
                    except:
                        pass

                    # Wait for success
                    try:
                        await page.locator('text=Thank').wait_for(timeout=20000, state='attached')
                        print(f"    *** CLAIMED SUCCESSFULLY! ***")
                        results.append({"game": game_slug, "status": "claimed", "time": now()})
                    except:
                        # Check for captcha
                        captcha = iframe.locator('iframe[src*="hcaptcha"]')
                        if await captcha.count() > 0:
                            print(f"    [!] CAPTCHA detected. Solve it in Chrome (60s timeout)...")
                            try:
                                await page.locator('text=Thank').wait_for(timeout=60000, state='attached')
                                print(f"    *** CLAIMED after manual captcha! ***")
                                results.append({"game": game_slug, "status": "claimed_manual_captcha", "time": now()})
                            except:
                                print(f"    [X] Failed to claim.")
                                results.append({"game": game_slug, "status": "failed", "time": now()})
                        else:
                            print(f"    [?] Uncertain. Check your library.")
                            results.append({"game": game_slug, "status": "uncertain", "time": now()})

                except Exception as e:
                    print(f"    [!] Purchase error: {e}")
                    results.append({"game": game_slug, "status": "error", "time": now(), "error": str(e)})

            except Exception as e:
                print(f"    [!] Error: {e}")
                results.append({"game": game_slug, "status": "error", "time": now(), "error": str(e)})

        # Save results
        save_history(history, results)
        print(f"\n  Results saved to {LOG_FILE}")


# ═══════════════════════════════════════════
# UTILS
# ═══════════════════════════════════════════
def now():
    return datetime.now().isoformat()

def load_history():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(history, new_results):
    history.extend(new_results)
    with open(LOG_FILE, 'w') as f:
        json.dump(history, f, indent=2)


# ═══════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(description="Phantom Claimer - Auto-claim free Epic Games")
    parser.add_argument("--info", action="store_true", help="Only show free games, don't claim")
    parser.add_argument("--dry-run", action="store_true", help="Navigate but don't click Place Order")
    parser.add_argument("--port", type=int, default=9222, help="Chrome CDP port (default: 9222)")
    args = parser.parse_args()

    global CDP_PORT, CDP_URL
    CDP_PORT = args.port
    CDP_URL = f"http://127.0.0.1:{CDP_PORT}"

    print("=" * 50)
    print("  Phantom Claimer v1.0")
    print("  Free Game Auto-Claimer (Chrome CDP)")
    print("=" * 50)

    # Always show free games info
    print("\n[INFO] Current free games on Epic Games Store:")
    free_now, upcoming = discover_free_games()

    if free_now:
        print(f"\n  FREE NOW ({len(free_now)}):")
        for g in free_now:
            print(f"    -> {g['title']} (until {g['end']})")

    if upcoming:
        print(f"\n  COMING SOON ({len(upcoming)}):")
        for g in upcoming:
            print(f"    -> {g['title']} (from {g['start']})")

    if args.info:
        return

    if not free_now:
        print("\n  No free games available right now.")
        return

    # Claim
    asyncio.run(claim_games(dry_run=args.dry_run))

    print(f"\n{'='*50}")
    print("  Done! Check your Epic Games library.")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
