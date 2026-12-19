from playwright.sync_api import sync_playwright
import urllib.request
import urllib.parse
import http.cookiejar

def test_session():
    # POST to /start to get ba_guest cookie
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    params = urllib.parse.urlencode({'agree_terms': 'on', 'age_confirmed': 'on'}).encode()
    req = urllib.request.Request('http://127.0.0.1:8000/start', data=params, method='POST')
    res = opener.open(req)
    guest_cookie = None
    for cookie in cj:
        if cookie.name == 'ba_guest':
            guest_cookie = cookie.value
            break
    print('Obtained ba_guest cookie:', guest_cookie)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        if guest_cookie:
            ctx.add_cookies([{
                'name': 'ba_guest',
                'value': guest_cookie,
                'domain': '127.0.0.1',
                'path': '/'
            }])
        page = ctx.new_page()
        page.goto('http://127.0.0.1:8000/search?purpose=explore')
        page.wait_for_load_state('networkidle')
        print('Current URL:', page.url)
        print('Title:', page.title())
        print('Header exists:', page.locator('.page-header').count() > 0)
        browser.close()

if __name__ == '__main__':
    test_session()
