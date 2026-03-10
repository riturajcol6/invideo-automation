"""
create_drive_folder.py
──────────────────────
Creates an "InVideo Scripts" folder on Google Drive
using your saved browser session.

Usage:
    py -3.12 create_drive_folder.py
"""

import time
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

USER_DATA_DIR = "browser_profile"
DRIVE_URL     = "https://drive.google.com"
FOLDER_NAME   = "InVideo Scripts"


def main():
    print("=" * 50)
    print("  Creating 'InVideo Scripts' Google Drive Folder")
    print("=" * 50)
    print()

    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1280, "height": 800},
        )

        page = context.new_page()
        print("🌐 Opening Google Drive...")
        page.goto(DRIVE_URL, wait_until="domcontentloaded")
        time.sleep(4)

        # Check if logged in to Google Drive
        if "accounts.google.com" in page.url or "signin" in page.url:
            print("⚠️  Not logged in to Google Drive in this browser.")
            print("    Please log in and press ENTER...")
            input()
            time.sleep(3)

        print("📁 Creating folder using keyboard shortcut...")

        # Google Drive shortcut: Shift+F = New Folder (most reliable!)
        page.keyboard.press("Shift+f")
        time.sleep(2)

        # Check if new folder dialog opened
        # Dialog has an input field - clear it and type folder name
        try:
            # Find the folder name input in the dialog
            dialog_input = page.locator("input[type='text'], input[value='Untitled folder']").first
            dialog_input.wait_for(state="visible", timeout=5_000)
            dialog_input.triple_click()
            page.keyboard.type(FOLDER_NAME)
            time.sleep(0.5)
            print(f"   ✅ Typed folder name: {FOLDER_NAME}")
            
            # Press Enter to create
            page.keyboard.press("Enter")
            time.sleep(3)
            print("   ✅ Folder created!")
        except PWTimeout:
            print("   ⚠️  Dialog didn't appear via shortcut. Trying '+ New' button...")
            # Try clicking + New button
            for sel in [
                "[aria-label='New']",
                "button:has-text('New')",
                "[data-id='new-menu-button']",
            ]:
                try:
                    btn = page.locator(sel).first
                    if btn.is_visible(timeout=3_000):
                        btn.click()
                        time.sleep(2)
                        break
                except PWTimeout:
                    continue

            # Click "New Folder" in menu
            for sel in ["text=New folder", "text=Folder", "[aria-label='New folder']"]:
                try:
                    item = page.locator(sel).first
                    if item.is_visible(timeout=3_000):
                        item.click()
                        time.sleep(2)
                        break
                except PWTimeout:
                    continue

            # Type folder name
            try:
                dialog_input = page.locator("input[type='text']").first
                dialog_input.wait_for(state="visible", timeout=5_000)
                dialog_input.triple_click()
                page.keyboard.type(FOLDER_NAME)
                time.sleep(0.5)
                page.keyboard.press("Enter")
                time.sleep(3)
                print("   ✅ Folder created!")
            except PWTimeout:
                print("   ❌ Could not create folder automatically.")
                print(f"   Please manually create a folder named '{FOLDER_NAME}' in Drive.")
                input("   Press ENTER when done: ")

        # Now find and click the folder to get its ID
        print(f"🔍 Opening '{FOLDER_NAME}' to get folder ID...")
        time.sleep(2)

        try:
            folder = page.get_by_text(FOLDER_NAME).first
            folder.wait_for(state="visible", timeout=8_000)
            folder.dblclick()
            time.sleep(3)
        except Exception:
            print(f"   👉 Please click on the '{FOLDER_NAME}' folder in Drive.")
            input("   Press ENTER after you've opened the folder: ")

        # Get the folder ID from URL
        current_url = page.url
        print(f"\n📋 Current URL: {current_url}")

        folder_id = ""
        if "/folders/" in current_url:
            folder_id = current_url.split("/folders/")[-1].split("?")[0].strip()
            print(f"\n✅ Folder ID: {folder_id}")
        else:
            print("\n⚠️  Could not find folder ID in URL.")
            print("    Look at the address bar and copy the ID after /folders/")
            folder_id = input("    Paste just the folder ID here: ").strip()

        context.close()

    # Write folder ID to .env file
    if folder_id:
        print(f"\n💾 Saving Folder ID to .env: {folder_id}")
        with open(".env", "r", encoding="utf-8") as f:
            content = f.read()

        content = content.replace(
            "GDRIVE_FOLDER_ID=your_google_drive_folder_id",
            f"GDRIVE_FOLDER_ID={folder_id}"
        )
        # Handle case where it was already partially set
        import re
        content = re.sub(r"GDRIVE_FOLDER_ID=(?!your_google_drive_folder_id).*",
                         f"GDRIVE_FOLDER_ID={folder_id}", content)

        with open(".env", "w", encoding="utf-8") as f:
            f.write(content)

        print("✅ .env updated with Folder ID!")
        print()
        print(f"🗂️  Your Google Drive folder: {FOLDER_NAME}")
        print(f"🆔  Folder ID: {folder_id}")
        print()
        print("Next step: Set up Google Service Account.")
    else:
        print("❌ No folder ID obtained. Please run again.")


if __name__ == "__main__":
    main()
