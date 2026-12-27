import os
import sys
sys.path.insert(0, os.path.abspath("."))
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

import time
import threading
import uvicorn
from playwright.sync_api import sync_playwright
import main
from backend.common.auth import sign_member_id

output_dir = os.path.join(os.getcwd(), "docs", "screenshots", "unregistered_flow")
os.makedirs(output_dir, exist_ok=True)

PORT = 8877
BASE_URL = f"http://127.0.0.1:{PORT}"

# Start local server
config = uvicorn.Config(main.app, host="127.0.0.1", port=PORT, log_level="warning")
server = uvicorn.Server(config)
server_thread = threading.Thread(target=server.run, daemon=True)
server_thread.start()

print(f"Local server started on {BASE_URL}")
time.sleep(1.5)

member_cookie_val = sign_member_id(1)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15"
        )

        # Set cookies for user_id=1
        context.add_cookies([
            {
                "name": "ba_member",
                "value": member_cookie_val,
                "domain": "127.0.0.1",
                "path": "/"
            },
            {
                "name": "ba_guest",
                "value": "demo_guest_token",
                "domain": "127.0.0.1",
                "path": "/"
            }
        ])

        # Pre-set consent and disable proactive popups / overlays
        context.add_init_script("""
            try {
                localStorage.setItem('eve_ai_consent', 'true');
                localStorage.setItem('eve_proactive_disabled', 'true');
                localStorage.setItem('eve_proactive_mute_until', '2099-12-31');
                sessionStorage.setItem('eve_proactive_shown_count', '99');
            } catch(e) {}
        """)

        page = context.new_page()

        def clean_overlays():
            page.evaluate("""() => {
                if (document.activeElement && typeof document.activeElement.blur === 'function') {
                    document.activeElement.blur();
                }
                // Hide any EVE tooltip or proactive bubbles
                document.querySelectorAll('.eve-tooltip, [data-eve-tooltip], .eve-p-tip').forEach(el => {
                    el.hidden = true;
                    el.style.display = 'none';
                });
            }""")

        # ---------------------------------------------------------------------
        # Step 1: Search unregistered product
        # ---------------------------------------------------------------------
        print("[Step 1] Navigating to search with unregistered product query...")
        test_query = "테스트미등록세럼2026"
        page.goto(f"{BASE_URL}/search?purpose=explore&q={test_query}", wait_until="domcontentloaded")
        time.sleep(0.5)
        clean_overlays()
        time.sleep(0.3)

        empty_cta = page.locator("#btn-product-request-cta")
        empty_cta.wait_for(state="visible", timeout=5000)
        print("Empty state CTA text:", empty_cta.inner_text().strip())

        path_01 = os.path.join(output_dir, "01_search_empty.png")
        page.screenshot(path=path_01)
        print(f"Captured: {path_01}")

        # ---------------------------------------------------------------------
        # Step 2: Click product request CTA -> Request Form initial state
        # ---------------------------------------------------------------------
        print("[Step 2] Clicking '제품 등록 요청하기' button...")
        empty_cta.click()
        page.wait_for_url(lambda u: "/products/request" in u, timeout=7000)
        page.wait_for_load_state("domcontentloaded")
        time.sleep(0.5)
        clean_overlays()
        time.sleep(0.3)

        brand_val = page.locator("#brand").input_value()
        product_val = page.locator("#product_name").input_value()
        submit_btn = page.locator("#btn-submit-request")
        submit_disabled = submit_btn.is_disabled()
        print(f"Form initial state -> brand: '{brand_val}', product_name: '{product_val}', submit_disabled: {submit_disabled}")

        path_02 = os.path.join(output_dir, "02_request_form.png")
        page.screenshot(path=path_02)
        print(f"Captured: {path_02}")

        # ---------------------------------------------------------------------
        # Step 3: Fill form fields
        # ---------------------------------------------------------------------
        print("[Step 3] Filling form fields...")
        test_brand = "아카이브랩"
        test_category = "ampoule"
        test_url = "https://brand.example.com/products/test-serum-2026"

        page.fill("#brand", test_brand)
        # product_name is already prefilled with '테스트미등록세럼2026'
        page.click(f"label[for='cat_{test_category}']")
        page.fill("#product_url", test_url)

        time.sleep(0.3)
        clean_overlays()
        time.sleep(0.3)

        submit_disabled_now = submit_btn.is_disabled()
        print(f"Form filled state -> submit_disabled: {submit_disabled_now}")

        path_03 = os.path.join(output_dir, "03_request_filled.png")
        page.screenshot(path=path_03)
        print(f"Captured: {path_03}")

        # ---------------------------------------------------------------------
        # Step 4: Submit request -> Complete Screen
        # ---------------------------------------------------------------------
        print("[Step 4] Submitting registration request...")
        submit_btn.click()
        page.wait_for_url(lambda u: "/products/request/complete" in u, timeout=10000)
        page.wait_for_load_state("domcontentloaded")
        time.sleep(1.0)
        clean_overlays()
        time.sleep(0.3)

        mascot = page.locator(".complete-mascot-img")
        mascot.wait_for(state="visible", timeout=5000)
        heading = page.locator(".complete-heading").inner_text().strip()
        print(f"Completion page heading: '{heading}'")

        summary_brand = page.locator("#summary-brand").inner_text().strip()
        summary_pname = page.locator("#summary-product-name").inner_text().strip()
        summary_cat = page.locator("#summary-category").inner_text().strip()
        print(f"Summary card -> Brand: '{summary_brand}', Product: '{summary_pname}', Category: '{summary_cat}'")

        path_04 = os.path.join(output_dir, "04_request_complete.png")
        page.screenshot(path=path_04)
        print(f"Captured: {path_04}")

        browser.close()

    print("\nSUCCESS: All 4 screenshots captured successfully!")

except Exception as e:
    print(f"Error during execution: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
    sys.exit(1)
finally:
    server.should_exit = True
    os._exit(0)
