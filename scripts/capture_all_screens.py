import os
import sys
sys.path.insert(0, os.path.abspath("."))
import time
import shutil
import threading
import uvicorn
from playwright.sync_api import sync_playwright
import main

output_dir = os.path.join(os.getcwd(), "captured_screens")
os.makedirs(output_dir, exist_ok=True)

PORT = 8945

config = uvicorn.Config(main.app, host="127.0.0.1", port=PORT, log_level="error")
server = uvicorn.Server(config)
threading.Thread(target=server.run, daemon=True).start()
time.sleep(2)

print(f"Server started on port {PORT}. Starting full flow capture...")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15"
        )
        context.add_cookies([
            {
                "name": "ba_guest",
                "value": "demo_guest_token",
                "domain": "127.0.0.1",
                "path": "/"
            }
        ])
        context.add_init_script("""
            try {
                localStorage.setItem('ba_coach_home_v1', 'done');
                localStorage.setItem('eve_ai_consent', 'true');
                localStorage.setItem('beauty_archive_vanity', '[161, 3, 49, 98, 548]');
            } catch(e) {}
        """)

        page = context.new_page()

        # Step 1: 홈 (Home)
        print("1. Capturing 01_home.png...")
        page.goto(f"http://127.0.0.1:{PORT}/home", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "01_home.png"))
        shutil.copy(os.path.join(output_dir, "01_home.png"), os.path.join(output_dir, "03_home.png"))

        # Step 2: 탐색 (Explore)
        print("2. Capturing 02_explore.png...")
        page.goto(f"http://127.0.0.1:{PORT}/explore", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "02_explore.png"))
        shutil.copy(os.path.join(output_dir, "02_explore.png"), os.path.join(output_dir, "06_explore.png"))

        # Step 3: 카테고리 (Categories)
        print("3. Capturing 03_categories.png...")
        page.goto(f"http://127.0.0.1:{PORT}/categories", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "03_categories.png"))

        # Step 4: 검색 (Search)
        print("4. Capturing 04_search.png...")
        page.goto(f"http://127.0.0.1:{PORT}/search?purpose=explore&q=%ED%86%A0%EB%84%88", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "04_search.png"))

        # Step 5: 화장대·루틴 (Vanity & Routine)
        print("5. Capturing 05_vanity.png...")
        page.goto(f"http://127.0.0.1:{PORT}/vanity", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "05_vanity.png"))

        # Step 6: 분석 메인 / 제품 비교 (Analysis Home)
        print("6. Capturing 06_analysis.png...")
        page.goto(f"http://127.0.0.1:{PORT}/analysis", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "06_analysis.png"))

        # Step 7: 루틴 분석 상세 보고서 (Routine Analysis Report)
        print("7. Capturing 07_analysis_report.png...")
        page.goto(f"http://127.0.0.1:{PORT}/analysis/1", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "07_analysis_report.png"))

        # Step 8: 제품 간 성분 비교 매트릭스 (Comparison Matrix)
        print("8. Capturing 08_compare.png...")
        page.goto(f"http://127.0.0.1:{PORT}/compare/1", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "08_compare.png"))
        shutil.copy(os.path.join(output_dir, "08_compare.png"), os.path.join(output_dir, "07_compare.png"))

        # Step 9: 프로필 (Profile)
        print("9. Capturing 04_profile.png...")
        page.goto(f"http://127.0.0.1:{PORT}/profile", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "04_profile.png"))

        # Step 10: 이브 AI 실시간 대화 (Eve Chat)
        print("10. Capturing 09_eve_chat.png...")
        page.goto(f"http://127.0.0.1:{PORT}/home", wait_until="networkidle")
        time.sleep(0.8)
        page.evaluate("""() => {
            localStorage.setItem('eve_ai_consent', 'true');
            localStorage.setItem('beauty_archive_vanity', '[161, 3, 49, 98, 548]');
            document.getElementById('eveFloat').click();
        }""")
        time.sleep(1.0)
        page.evaluate("""() => {
            const chip = document.querySelector("#eveChips button[data-id='Q1']");
            if (chip) chip.click();
        }""")
        print("Waiting for EVE dialogue to complete...")
        for i in range(12):
            time.sleep(0.5)
            count = page.evaluate("() => document.querySelectorAll('.msg').length")
            if count >= 3:
                time.sleep(1.5)
                break
        page.screenshot(path=os.path.join(output_dir, "09_eve_chat.png"))
        print("Captured 09_eve_chat.png")

        browser.close()
        print("All latest flow screenshots successfully captured!")

except Exception as e:
    print("Capture error:", e)
finally:
    os._exit(0)
