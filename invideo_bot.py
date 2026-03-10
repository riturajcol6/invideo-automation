"""
invideo_bot.py
──────────────
Playwright automation for https://ai.invideo.io

Flow:
  1. Launch Chrome (persistent context so cookies survive runs)
  2. Login if not already logged in
  3. Click "Create New Video" / "AI Video"
  4. Paste script content
  5. Select "Instagram Reels" platform
  6. Hit Generate
"""

import logging
import time

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

from config import (
    INVIDEO_EMAIL,
    INVIDEO_PASSWORD,
    INVIDEO_URL,
    VIDEO_PLATFORM,
    BROWSER_TYPE,
    HEADLESS,
)

logger = logging.getLogger(__name__)

# Path to store browser session (keeps login cookies between runs)
USER_DATA_DIR = "browser_profile"

# ── Timeout constants (ms) ────────────────────────────────────
SHORT  = 10_000
MEDIUM = 30_000
LONG   = 60_000


def _is_logged_in(page) -> bool:
    """Quick check: if the dashboard or workspace URL is present we are logged in."""
    try:
        page.wait_for_url(
            lambda url: "dashboard" in url or ("workspace" in url and "login" not in url),
            timeout=10_000
        )
        return True
    except PWTimeout:
        return False


def _click_create_new_video(page):
    """Find and click the 'Create New Video' / 'AI Video' button."""
    logger.info("Clicking 'Create New Video'...")

    selectors = [
        "button:has-text('Create new video')",
        "button:has-text('Create New Video')",
        "button:has-text('AI Video')",
        "a:has-text('Create')",
        "[data-testid='create-video-btn']",
        "button:has-text('New video')",
    ]
    for sel in selectors:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=5_000):
                el.click()
                logger.info(f"Clicked: {sel}")
                time.sleep(2)
                return
        except PWTimeout:
            continue

    raise RuntimeError("Could not find 'Create New Video' button. InVideo UI may have changed.")


def _paste_script(page, script_content: str):
    """Locate the script/prompt textarea and paste the content."""
    logger.info("Pasting script content...")

    selectors = [
        "textarea[placeholder*='Give me a topic' i]",
        "textarea[placeholder*='topic' i]",
        "textarea[placeholder*='script' i]",
        "textarea[placeholder*='describe' i]",
        "textarea[placeholder*='enter' i]",
        "div[contenteditable='true']",
        "textarea",
    ]
    for sel in selectors:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=8_000):
                el.click()
                time.sleep(0.3)
                # Use clipboard paste for long text (more reliable)
                page.evaluate(
                    "(text) => { navigator.clipboard.writeText(text); }",
                    script_content,
                )
                el.press("Control+a")
                el.press("Control+v")
                time.sleep(1)
                logger.info(f"Script pasted via selector: {sel}")
                return
        except (PWTimeout, Exception):
            continue

    raise RuntimeError("Could not find script input area. InVideo UI may have changed.")


def _select_platform(page, platform: str = "Instagram Reels"):
    """Select the target platform (Instagram Reels, YouTube, etc.)."""
    logger.info(f"Selecting platform: {platform}")

    # Try clicking a dropdown or tab labelled with the platform name
    for sel in [
        f"text={platform}",
        f"button:has-text('{platform}')",
        f"[aria-label*='{platform}' i]",
        f"label:has-text('{platform}')",
        f"div:has-text('{platform}')",
    ]:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=3_000):
                # Ensure the element isn't hidden under something
                el.scroll_into_view_if_needed()
                el.click()
                time.sleep(1)
                logger.info(f"Platform selected: {platform}")
                return
        except PWTimeout:
            continue

    # Fallback: open a platform dropdown first
    try:
        dropdown = page.locator("select, [role='listbox'], [aria-haspopup='listbox']").first
        if dropdown.is_visible(timeout=5_000):
            dropdown.select_option(label=platform)
            time.sleep(1)
            logger.info(f"Platform selected via dropdown: {platform}")
            return
    except PWTimeout:
        pass

    logger.warning(f"Could not explicitly select platform '{platform}' — proceeding anyway.")


def _click_generate(page):
    """Click the final 'Generate' button."""
    logger.info("Clicking Generate...")

    selectors = [
        "button:has-text('Generate my video')",
        "button:has-text('Generate a video')",
        "button:has-text('Generate')",
        "button:has-text('Create video')",
        "button:has-text('Create Video')",
        "button[type='submit']:has-text('Generate')",
        "[data-testid='generate-btn']",
    ]
    for sel in selectors:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=8_000):
                el.click()
                logger.info("Generate clicked!")
                time.sleep(3)
                return
        except PWTimeout:
            continue

    raise RuntimeError("Could not find 'Generate' button. InVideo UI may have changed.")


# ── Public entry point ────────────────────────────────────────────────────────

def create_invideo_video(script_title: str, script_content: str) -> bool:
    """
    End-to-end automation: login → create video → paste script → generate.
    Returns True on success, False on failure.
    """
    logger.info(f"Starting InVideo automation for: {script_title}")

    with sync_playwright() as pw:
        # Use persistent context so the login session is cached between runs
        browser_launcher = getattr(pw, BROWSER_TYPE)
        context = browser_launcher.launch_persistent_context(
            USER_DATA_DIR,
            headless=HEADLESS,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1366, "height": 768},
        )

        page = context.new_page()
        page.set_default_timeout(LONG)

        try:
            page.goto(INVIDEO_URL, wait_until="domcontentloaded")
            time.sleep(5)

            # Check session
            if not _is_logged_in(page):
                raise RuntimeError("Not logged in! Session missing or expired. Run 'py -3.12 first_login.py' first.")

            # Sometimes we are on workspace but need to click Create new
            try:
                _click_create_new_video(page)
            except Exception:
                # If it fails, maybe the prompt box is already visible on the main page.
                logger.info("Create New Video button not found, assuming prompt box is directly visible.")
            _paste_script(page, script_content)
            _select_platform(page, VIDEO_PLATFORM)
            _click_generate(page)

            logger.info(f"✅ Video generation started for: {script_title}")
            return True

        except Exception as e:
            logger.error(f"❌ InVideo automation failed for '{script_title}': {e}")
            # Save screenshot for debugging
            try:
                screenshot_path = f"error_{script_title[:20].replace(' ', '_')}.png"
                page.screenshot(path=screenshot_path)
                logger.info(f"Screenshot saved to {screenshot_path}")
            except Exception:
                pass
            return False

        finally:
            context.close()
