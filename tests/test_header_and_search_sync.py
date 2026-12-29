import pytest

pytest.importorskip("playwright.sync_api")

import re
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_headers_and_search_synchronization(guest_client, db_session):
    app_css = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")
    responsive_css = Path("frontend/assets/css/responsive.css").read_text(encoding="utf-8")

    def prepare_html(html_str):
        html_str = re.sub(r'<script.*?</script>', '', html_str, flags=re.DOTALL)
        html_str = re.sub(r'<link[^>]*>', '', html_str)
        css_injection = f"<style>\n{app_css}\n{responsive_css}\n</style>"
        html_str = html_str.replace("</head>", f"{css_injection}</head>")
        return html_str

    pages = {
        "home": {
            "path": "/home",
            "title": "Beauty Archive",
            "html": prepare_html(guest_client.get("/home").text),
            "search_id": "#home-search-pill",
        },
        "explore": {
            "path": "/explore",
            "title": "탐색",
            "html": prepare_html(guest_client.get("/explore").text),
            "search_id": "#explore-search-trigger",
        },
        "vanity": {
            "path": "/vanity",
            "title": "내 화장대",
            "html": prepare_html(guest_client.get("/vanity").text),
        },
        "analysis": {
            "path": "/analysis",
            "title": "분석",
            "html": prepare_html(guest_client.get("/analysis").text),
        },
        "diary": {
            "path": "/diary",
            "title": "아카이브",
            "html": prepare_html(guest_client.get("/diary").text),
        },
    }

    # 1. Verify Markup for all 5 tabs
    for key, data in pages.items():
        raw_html = data["html"]
        # Header title check
        assert data["title"] in raw_html
        # Header brand symbol must NOT be present in header
        # Find header tag content
        header_match = re.search(r'<header class="brand-strip[^>]*>(.*?)</header>', raw_html, re.DOTALL)
        assert header_match is not None, f"header.brand-strip not found in {key}"
        header_content = header_match.group(1)
        assert "beauty-archive_symbol.svg" not in header_content, f"Brand symbol found in {key} header!"
        assert "brand-symbol" not in header_content, f"brand-symbol class found in {key} header!"

    # 2. Verify Action Buttons
    home_html = pages["home"]["html"]
    assert 'class="home-top-routine-pill"' not in home_html

    vanity_html = pages["vanity"]["html"]
    assert 'class="mobile-search-link"' in vanity_html
    assert 'href="/search?purpose=explore&amp;from=vanity"' in vanity_html

    analysis_html = pages["analysis"]["html"]
    assert 'class="mobile-search-link"' in analysis_html
    assert 'href="/search?purpose=explore&amp;from=analysis"' in analysis_html

    explore_html = pages["explore"]["html"]
    assert 'class="mobile-search-link"' not in explore_html

    diary_html = pages["diary"]["html"]
    assert 'class="mobile-search-link"' not in diary_html

    # 3. Playwright Rendering Verification at 360px, 390px, 430px
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
        for width in [360, 390, 430]:
            context = browser.new_context(viewport={"width": width, "height": 800}, is_mobile=True)
            
            # Check Home and Explore search bar bounding rects
            home_page = context.new_page()
            home_page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
            home_page.set_content(pages["home"]["html"], wait_until="domcontentloaded")
            home_search_box = home_page.locator(pages["home"]["search_id"]).bounding_box()
            
            explore_page = context.new_page()
            explore_page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
            explore_page.set_content(pages["explore"]["html"], wait_until="domcontentloaded")
            explore_search_box = explore_page.locator(pages["explore"]["search_id"]).bounding_box()
            
            print(f"\n[Viewport {width}px Search Bars]")
            print(f"  Home:    x={home_search_box['x']:.2f}, y={home_search_box['y']:.2f}, w={home_search_box['width']:.2f}, h={home_search_box['height']:.2f}")
            print(f"  Explore: x={explore_search_box['x']:.2f}, y={explore_search_box['y']:.2f}, w={explore_search_box['width']:.2f}, h={explore_search_box['height']:.2f}")
            
            # Bounding rectangles must match exactly: x, y, width, height
            assert home_search_box['x'] == explore_search_box['x'] == 16.0
            assert home_search_box['y'] == explore_search_box['y'] == 68.0
            assert home_search_box['width'] == explore_search_box['width'] == (width - 32.0)
            assert home_search_box['height'] == explore_search_box['height'] == 48.0
            
            # Check Title Centering across all 5 tabs
            for key, data in pages.items():
                tab_page = context.new_page()
                tab_page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
                tab_page.set_content(data["html"], wait_until="domcontentloaded")
                
                title_loc = tab_page.locator(".header-tab-title")
                title_box = title_loc.bounding_box()
                assert title_box is not None, f"Title bounding box not found for {key}"
                
                if key == "diary":
                    # 아카이브 탭은 Archive_Today_Record.svg 및 Archive_Past_Records.svg 디자인에 따라
                    # 우측 날짜/임시저장 상태 텍스트와의 경합을 방지하기 위해 좌측 정렬(x=16px)됨
                    assert abs(title_box['x'] - 16.0) < 1.0, f"diary title not left-aligned at 16px: {title_box['x']}"
                else:
                    # Check horizontal center: (title_box['x'] + title_box['width'] / 2) should be width / 2
                    title_center_x = title_box['x'] + title_box['width'] / 2.0
                    expected_center_x = width / 2.0
                    
                    print(f"  {key.capitalize():12} Title Center: {title_center_x:.2f}px (expected: {expected_center_x:.2f}px)")
                    assert abs(title_center_x - expected_center_x) < 0.6, f"{key} title not centered: {title_center_x} vs {expected_center_x}"
                
                # Check header height is 56px
                header_box = tab_page.locator("header.brand-strip").bounding_box()
                assert header_box is not None
                assert header_box['height'] == 56.0, f"{key} header height is {header_box['height']}, expected 56.0"
                
                tab_page.close()

            context.close()
        browser.close()
