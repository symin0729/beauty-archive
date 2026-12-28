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

# Start server
config = uvicorn.Config(main.app, host="127.0.0.1", port=8899, log_level="error")
server = uvicorn.Server(config)
server_thread = threading.Thread(target=server.run, daemon=True)
server_thread.start()

print("Server started on port 8899. Initializing Playwright...")
time.sleep(2)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15"
        )
        
        # Add auth cookies
        context.add_cookies([
            {
                "name": "ba_guest",
                "value": "demo_guest_token",
                "domain": "127.0.0.1",
                "path": "/"
            }
        ])
        
        # Add init script to pre-set consent and local vanity cache
        context.add_init_script("""
            try {
                localStorage.setItem('eve_ai_consent', 'true');
                localStorage.setItem('beauty_archive_vanity', '[161, 3, 49, 98, 548]');
            } catch(e) {}
        """)

        page = context.new_page()

        # 1. 홈 (Home)
        print("Capturing 01_home.png...")
        page.goto("http://127.0.0.1:8899/home", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "01_home.png"))
        shutil.copy(os.path.join(output_dir, "01_home.png"), os.path.join(output_dir, "03_home.png"))
        print("Captured 01_home.png & 03_home.png")

        # 2. 탐색 (Explore)
        print("Capturing 02_explore.png...")
        page.goto("http://127.0.0.1:8899/explore", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "02_explore.png"))
        shutil.copy(os.path.join(output_dir, "02_explore.png"), os.path.join(output_dir, "06_explore.png"))
        print("Captured 02_explore.png & 06_explore.png")

        # 3. 카테고리 (Categories)
        print("Capturing 03_categories.png...")
        page.goto("http://127.0.0.1:8899/categories", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "03_categories.png"))
        print("Captured 03_categories.png")

        # 4. 검색 결과 (Search)
        print("Capturing 04_search.png...")
        page.goto("http://127.0.0.1:8899/search?purpose=explore&q=%ED%86%A0%EB%84%88", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "04_search.png"))
        print("Captured 04_search.png")

        # 5. 내 화장대 및 루틴 (Vanity)
        print("Capturing 05_vanity.png...")
        page.goto("http://127.0.0.1:8899/vanity", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "05_vanity.png"))
        print("Captured 05_vanity.png")

        # 6. 분석 메인 / 제품 비교 & 루틴 점검 (Analysis Home)
        print("Capturing 06_analysis.png...")
        page.goto("http://127.0.0.1:8899/analysis", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "06_analysis.png"))
        print("Captured 06_analysis.png")

        # 7. 루틴 분석 상세 보고서 (Routine Analysis Report)
        print("Capturing 07_analysis_report.png...")
        page.goto("http://127.0.0.1:8899/analysis/1", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "07_analysis_report.png"))
        print("Captured 07_analysis_report.png")

        # 8. 제품 간 성분 비교 매트릭스 (Compare Matrix)
        print("Capturing 08_compare.png...")
        page.goto("http://127.0.0.1:8899/compare/1", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "08_compare.png"))
        shutil.copy(os.path.join(output_dir, "08_compare.png"), os.path.join(output_dir, "07_compare.png"))
        print("Captured 08_compare.png & 07_compare.png")

        # 9. 프로필 (Profile)
        print("Capturing 04_profile.png...")
        page.goto("http://127.0.0.1:8899/profile", wait_until="networkidle")
        time.sleep(1.0)
        page.screenshot(path=os.path.join(output_dir, "04_profile.png"))
        print("Captured 04_profile.png")

        # 10. 이브 채팅 (Eve Chat Dialog)
        print("Capturing 09_eve_chat.png...")
        page.goto("http://127.0.0.1:8899/home", wait_until="networkidle")
        time.sleep(0.8)
        
        # Click Eve floating orb button
        orb_btn = page.query_selector("#eveFloat")
        if orb_btn:
            orb_btn.click()
            time.sleep(0.8)
            
            # Click the first chip or send question
            chip = page.query_selector(".chip.eve-chip, [data-id='Q1']")
            if chip:
                print("Clicking Q1 chip...")
                chip.click()
            else:
                print("Filling composer...")
                page.fill("#eveInput", "내 제품 중에 나이아신아마이드 든 거 있어?")
                page.click("#eveBtnSend")
                
            # Wait for Eve's answer to appear
            print("Waiting for Eve answer response...")
            page.wait_for_selector(".msg--eve .msg__bubble, .msg[data-role='eve'], .msg--eve", timeout=10000)
            time.sleep(1.5)
            
        page.screenshot(path=os.path.join(output_dir, "09_eve_chat.png"))
        print("Captured 09_eve_chat.png")

        browser.close()
        print("=== All screenshots successfully captured! ===")

except Exception as e:
    print("Playwright capture error:", e)
finally:
    server.should_exit = True
