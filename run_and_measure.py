import threading
import time
import uvicorn
import urllib.request
import urllib.parse
import http.cookiejar
from playwright.sync_api import sync_playwright

def start_server():
    config = uvicorn.Config("main:app", host="127.0.0.1", port=8000, log_level="warning")
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    # Wait for server to be ready
    for _ in range(30):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8000/privacy", timeout=1) as resp:
                if resp.status == 200:
                    break
        except Exception:
            time.sleep(0.2)
    return server

def get_guest_cookie():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    params = urllib.parse.urlencode({'agree_terms': 'on', 'age_confirmed': 'on'}).encode()
    req = urllib.request.Request('http://127.0.0.1:8000/start', data=params, method='POST')
    opener.open(req)
    for cookie in cj:
        if cookie.name == 'ba_guest':
            return cookie.value
    return None

def main():
    server = start_server()
    cookie = get_guest_cookie()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        if cookie:
            ctx.add_cookies([{'name': 'ba_guest', 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
        page = ctx.new_page()
        page.goto('http://127.0.0.1:8000/search?purpose=explore')
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify(['나이아신', '아데노신', '스쿠알란', '판테놀', '비타민C']));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')

        selectors = [
            ('.page-header', 'Header container (SVG y=0..48)'),
            ('.header-title', 'Header title (SVG x=181.2, baseline y=29.2)'),
            ('.search-mode-segmented-control', 'Segmented control (SVG x=67..323, y=54..88, w=256, h=34)'),
            ('#tab-mode-product', 'Product pill (SVG x=70..198, y=57..85, w=128, h=28)'),
            ('#tab-mode-ingredient', 'Ingredient pill (SVG x=192..320, y=57..85, w=128, h=28)'),
            ('.integrated-search-field', 'Search input container (SVG x=16..374, y=98..142, w=358, h=44)'),
            ('.recent-searches-section', 'Recent section (SVG y=158..204)'),
            ('.recent-searches-title', 'Recent title (SVG x=16, baseline y=169.4)'),
            ('#btn-clear-all-recent', 'Recent clear btn (SVG x=346.8, baseline y=169.7)'),
            ('.recent-chips-container', 'Recent chips container (SVG y=178..204, h=26)'),
            ('.popular-search-section', 'Popular section (SVG title y=249.5, grid y=261..461)'),
            ('#popular-search-title', 'Popular title (SVG x=16, baseline y=249.5)'),
            ('#popular-products-grid', 'Popular grid (SVG y=261..461, h=200)'),
            ('.bottom-tab', 'Bottom tab nav (SVG y=788..844, h=56)'),
        ]

        print("=== MEASURED DOM BOXES (Recent searches 'o') ===")
        for sel, desc in selectors:
            loc = page.locator(sel).first
            if loc.count() > 0:
                box = loc.bounding_box()
                if box:
                    print(f"{sel:30} | {desc}\n  -> x={box['x']:.1f}, y={box['y']:.1f}, w={box['width']:.1f}, h={box['height']:.1f}")
                else:
                    print(f"{sel:30} | {desc} -> NO BOX (display:none)")
            else:
                print(f"{sel:30} | {desc} -> NOT FOUND")

        # Now check when recent searches is absent ('x')
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify([]));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        print("\n=== MEASURED DOM BOXES (Recent searches 'x') ===")
        for sel in ['.recent-searches-section', '#popular-search-title', '#popular-products-grid']:
            loc = page.locator(sel).first
            if loc.count() > 0:
                box = loc.bounding_box()
                visible = loc.is_visible()
                print(f"{sel:30} | visible={visible} | box={box}")

        browser.close()
    server.should_exit = True

if __name__ == '__main__':
    main()
