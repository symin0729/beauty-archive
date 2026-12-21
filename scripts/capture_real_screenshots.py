import os
import sys
sys.path.insert(0, os.path.abspath("."))
import time
import threading
import uvicorn
from playwright.sync_api import sync_playwright
import main

output_dir = os.path.join(os.getcwd(), "captured_screens")
os.makedirs(output_dir, exist_ok=True)

config = uvicorn.Config(main.app, host="127.0.0.1", port=8899, log_level="error")
server = uvicorn.Server(config)

server_thread = threading.Thread(target=server.run, daemon=True)
server_thread.start()

print("Server thread started on port 8899. Waiting 2 seconds...")
time.sleep(2)

print("Capturing screenshots with Playwright...")
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15"
        )
        page = context.new_page()

        # 1. Start page / onboarding
        page.goto("http://127.0.0.1:8899/", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "01_start.png"))
        print("Captured 01_start.png")

        # 2. Login page
        page.goto("http://127.0.0.1:8899/auth/login-guide", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "02_login.png"))
        print("Captured 02_login.png")

        # 3. Home page
        page.goto("http://127.0.0.1:8899/home", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "03_home.png"))
        print("Captured 03_home.png")

        # 4. Profile
        page.goto("http://127.0.0.1:8899/profile", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "04_profile.png"))
        print("Captured 04_profile.png")

        # 5. Vanity
        page.goto("http://127.0.0.1:8899/vanity", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "05_vanity.png"))
        print("Captured 05_vanity.png")

        # 6. Explore
        page.goto("http://127.0.0.1:8899/explore", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "06_explore.png"))
        print("Captured 06_explore.png")

        # 7. Compare
        page.goto("http://127.0.0.1:8899/analysis", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "07_compare.png"))
        print("Captured 07_compare.png")

        # 8. Ingredients
        page.goto("http://127.0.0.1:8899/ingredients", wait_until="networkidle")
        time.sleep(0.5)
        page.screenshot(path=os.path.join(output_dir, "08_ingredients.png"))
        print("Captured 08_ingredients.png")

        # 9. Home with EVE widget open
        page.goto("http://127.0.0.1:8899/home", wait_until="networkidle")
        time.sleep(0.5)
        try:
            orb = page.query_selector(".eve-orb-btn, .eve-orb, #eve-orb, [data-eve-trigger], .eve-chat-toggle")
            if orb:
                orb.click()
                time.sleep(0.5)
            page.screenshot(path=os.path.join(output_dir, "09_eve_chat.png"))
            print("Captured 09_eve_chat.png")
        except Exception as e:
            print("EVE widget click error:", e)

        browser.close()
        print("All screenshots successfully captured!")
except Exception as e:
    print("Playwright error:", e)
finally:
    server.should_exit = True
