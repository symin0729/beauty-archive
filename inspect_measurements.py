from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        page.goto('http://127.0.0.1:8000/search?purpose=explore')
        page.evaluate('''() => {
            localStorage.setItem('beauty_archive_recent_searches', JSON.stringify(['나이아신', '아데노신', '스쿠알란', '판테놀', '비타민C']));
        }''')
        page.reload()
        page.wait_for_load_state('networkidle')
        
        elements = [
            '.page-header',
            '.header-title',
            '.search-mode-segmented-control',
            '#tab-mode-product',
            '#tab-mode-ingredient',
            '.integrated-search-field',
            '#product-query',
            '.recent-searches-section',
            '.recent-searches-title',
            '#btn-clear-all-recent',
            '.recent-chips-container',
            '.recent-search-chip',
            '.popular-search-section',
            '#popular-search-title',
            '#popular-products-grid',
            '.bottom-tab'
        ]
        for sel in elements:
            loc = page.locator(sel).first
            if loc.count() > 0:
                box = loc.bounding_box()
                print(f"{sel:32}: {box}")
            else:
                print(f"{sel:32}: NOT FOUND")
        page.screenshot(path='current_prod_recent_o.png')
        browser.close()

if __name__ == '__main__':
    run()
