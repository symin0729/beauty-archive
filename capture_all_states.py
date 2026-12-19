import urllib.request
import urllib.parse
import http.cookiejar
from playwright.sync_api import sync_playwright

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

def capture_all():
    cookie = get_guest_cookie()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        if cookie:
            ctx.add_cookies([{
                'name': 'ba_guest',
                'value': cookie,
                'domain': '127.0.0.1',
                'path': '/'
            }])
        page = ctx.new_page()

        # 1. Product recent o
        page.goto('http://127.0.0.1:8000/search?purpose=explore')
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify(['나이아신', '아데노신', '스쿠알란', '판테놀', '비타민C']));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        page.screenshot(path='test_prod_recent_o.png')

        # 2. Product recent x
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify([]));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        page.screenshot(path='test_prod_recent_x.png')

        # 3. Product autocomplete
        # Type '나이아신'
        query_input = page.locator('#product-query')
        query_input.fill('나이아신')
        page.wait_for_timeout(500) # wait for debounce & fetch
        page.screenshot(path='test_prod_autocomplete.png')

        # 4. Ingredient recent o
        query_input.fill('')
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify(['나이아신', '아데노신', '스쿠알란', '판테놀', '비타민C']));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        page.locator('#tab-mode-ingredient').click()
        page.wait_for_timeout(200)
        page.screenshot(path='test_ingr_recent_o.png')

        # 5. Ingredient recent x
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify([]));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        page.locator('#tab-mode-ingredient').click()
        page.wait_for_timeout(200)
        page.screenshot(path='test_ingr_recent_x.png')

        # 6. Ingredient autocomplete
        query_input = page.locator('#product-query')
        query_input.fill('나이아신')
        page.wait_for_timeout(500)
        page.screenshot(path='test_ingr_autocomplete.png')

        browser.close()
    print('All 6 states captured.')

if __name__ == '__main__':
    capture_all()
