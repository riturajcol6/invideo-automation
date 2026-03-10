"""
first_login.py
──────────────
Run ONCE to log in to InVideo. Session is saved automatically.
After this, main.py never needs to login again.

Usage:
    py -3.12 first_login.py
"""

import time
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

USER_DATA_DIR = "browser_profile"
LOGIN_URL     = "https://ai.invideo.io"


def main():
    print("=" * 55)
    print("  InVideo First-Time Login")
    print("=" * 55)
    print()
    print("A browser will open. You will:")
    print("  1. Click 'Continue with Google'")
    print("  2. Select: riturajcol6@gmail.com")
    print("  3. Reach the InVideo dashboard")
    print()
    print("I will detect when you are logged in and save")
    print("your session automatically. No need to press anything!")
    print()
    input("Press ENTER to open the browser: ")
    print()

    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1366, "height": 768},
        )

        page = context.new_page()
        print("🌐 Opening InVideo...")
        page.goto(LOGIN_URL, wait_until="domcontentloaded")
        time.sleep(3)

        # Check if already on dashboard
        if "dashboard" in page.url:
            print("✅ Already logged in!")
        else:
            print()
            print("👉 In the browser window:")
            print("   1. Click 'Continue with Google'")
            print("   2. Choose: riturajcol6@gmail.com")
            print()
            print("⏳ Watching for login... (waiting up to 3 minutes)")

            # Watch for dashboard URL - up to 3 minutes
            deadline = time.time() + 180
            logged_in = False
            while time.time() < deadline:
                try:
                    if "dashboard" in page.url:
                        logged_in = True
                        break
                    # Also check for any InVideo workspace URL
                    if "workspace" in page.url and "login" not in page.url:
                        logged_in = True
                        break
                    page.wait_for_url(
                        lambda url: "dashboard" in url or ("workspace" in url and "login" not in url),
                        timeout=5_000
                    )
                    logged_in = True
                    break
                except PWTimeout:
                    # Print a dot to show we're still watching
                    print(".", end="", flush=True)

            print()
            if logged_in:
                print("✅ Logged in! Dashboard detected.")
            else:
                print("⚠️  3 minutes passed. Let's check manually...")
                current = page.url
                print(f"   Current URL: {current}")
                r = input("   Are you on the InVideo dashboard? (yes/no): ").strip().lower()
                if r != "yes":
                    print("   Please complete the login in the browser, then run this script again.")
                    context.close()
                    return

        print()
        print("💾 Saving your session...")
        context.close()

    print()
    print("🎉 Done! Session saved to 'browser_profile'.")
    print("   Run the bot with:  py -3.12 main.py")
    print()


if __name__ == "__main__":
    main()
