
import os, time, json
from typing import Optional
from playwright.sync_api import sync_playwright

def _load_cookies(context, cookies_path: str):
    if not os.path.exists(cookies_path):
        return False
    with open(cookies_path, "r", encoding="utf-8") as f:
        cookies = json.load(f)
    context.add_cookies(cookies)
    return True

def post_review_to_maps(place_search_query: str, review_text: str, headless: bool = True, cookies_path: Optional[str] = None) -> dict:
    """
    Automates Google Maps search and attempts to post a review.
    Important: This is a best-effort script - Google may change UI and block automation.
    Use at your own risk.
    """
    browser_choice = os.getenv("PLAYWRIGHT_BROWSER", "chromium")
    with sync_playwright() as p:
        browser = getattr(p, browser_choice).launch(headless=headless)
        context = browser.new_context()
        if cookies_path:
            try:
                _load_cookies(context, cookies_path)
            except Exception:
                pass
        page = context.new_page()
        page.goto("https://www.google.com/maps", timeout=60000)
        try:
            page.locator("button:has-text('I agree')").click(timeout=3000)
        except Exception:
            pass
        search_selector = "input[aria-label='Search Google Maps']"
        try:
            page.fill(search_selector, place_search_query)
            page.keyboard.press("Enter")
            page.wait_for_timeout(3000)
        except Exception:
            pass
        try:
            page.wait_for_selector("button[jsaction*='pane.placeActions']", timeout=8000)
        except Exception:
            pass
        try:
            btn = page.locator("button:has-text('Write a review')").first
            btn.click(timeout=5000)
        except Exception:
            pass
        try:
            textarea = page.locator("textarea[aria-label*='Write a review']")
            textarea.fill(review_text)
            star = page.locator("div[role='radiogroup'] button").nth(3)
            star.click()
            page.locator("button:has-text('Post')").click(timeout=5000)
            time.sleep(2)
            cookies = context.cookies()
            browser.close()
            return {"status": "posted", "cookies_saved": False}
        except Exception as e:
            browser.close()
            raise RuntimeError("Posting failed or UI layout changed: " + str(e))
