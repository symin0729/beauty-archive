import pytest
pytest.importorskip("playwright.sync_api")
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

VIEWPORTS = [
    {"name": "iPhone 12/13/14 (390x844)", "width": 390, "height": 844},
    {"name": "Galaxy S20 (360x800)", "width": 360, "height": 800},
    {"name": "iPhone Pro Max (430x932)", "width": 430, "height": 932},
]

@pytest.mark.parametrize("vp", VIEWPORTS, ids=lambda v: v["name"])
def test_explore_scroll_behavior(guest_client, db_session, vp):
    app_css = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")
    responsive_css = Path("frontend/assets/css/responsive.css").read_text(encoding="utf-8")

    html = guest_client.get("/explore").text
    html = re.sub(r'<script.*?</script>', '', html, flags=re.DOTALL)
    html = re.sub(r'<link[^>]*>', '', html)
    css_injection = f"<style>\n{app_css}\n{responsive_css}\n</style>"
    html = html.replace("</head>", f"{css_injection}</head>")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu'])
        page = browser.new_page(viewport={"width": vp["width"], "height": vp["height"]}, is_mobile=True)
        page.set_content(html, wait_until="domcontentloaded")

        # Add dummy product items so the page has enough height to scroll
        page.evaluate("""() => {
            const grid = document.getElementById('explore-browse-grid');
            if (grid) {
                for (let i = 0; i < 40; i++) {
                    const card = document.createElement('div');
                    card.className = 'test-product-card';
                    card.style.height = '140px';
                    card.style.background = '#f8fafc';
                    card.style.marginBottom = '12px';
                    card.textContent = 'Product Card ' + (i + 1);
                    grid.appendChild(card);
                }
            }
        }""")

        header = page.locator("header.brand-strip")
        hamburger = page.locator("header.brand-strip .header-menu-btn")
        title = page.locator("header.brand-strip .mobile-header-title")
        search_box = page.locator(".search-box-container")
        filter_bar = page.locator("#explore-sticky-filter-bar")

        # 1. Initial State (scrollY = 0)
        h_box0 = header.bounding_box()
        s_box0 = search_box.bounding_box()
        f_box0 = filter_bar.bounding_box()

        assert h_box0 is not None, "Header must be present"
        assert h_box0["y"] == 0, f"Header top at scroll=0 should be 0, got {h_box0['y']}"
        assert h_box0["height"] == 56, f"Header height should be 56px, got {h_box0['height']}"
        assert hamburger.is_visible(), "Hamburger menu button must be visible in header"
        assert title.is_visible(), "Explore title must be visible in header"

        assert s_box0 is not None, "Search box must be present"
        assert s_box0["y"] >= h_box0["y"] + h_box0["height"], "Search box must start below header"

        assert f_box0 is not None, "Filter bar must be present"
        assert f_box0["y"] >= s_box0["y"] + s_box0["height"], "Filter bar must start below search box"

        # 2. Downward scroll (scrollY = 150)
        page.evaluate("window.scrollTo(0, 150)")
        page.wait_for_timeout(50)

        h_box150 = header.bounding_box()
        s_box150 = search_box.bounding_box()
        f_box150 = filter_bar.bounding_box()

        # Header stays sticky at top
        assert h_box150["y"] == 0, f"Header top at scroll=150 must remain 0, got {h_box150['y']}"
        assert h_box150["height"] == 56, "Header height must remain 56px"

        # Search box has scrolled up and is behind/above the header
        assert s_box150["y"] < 56, f"Search box must have scrolled past sticky threshold, got {s_box150['y']}"

        # Category filter sticks right under header (y = 55px~56px with seamless 1px overlap) without any gap
        assert round(f_box150["y"]) in (55, 56), f"Filter bar must stick at y=55~56px, got {f_box150['y']}"
        assert f_box150["y"] <= h_box150["y"] + h_box150["height"], "Filter bar top must touch or seamlessly overlap header bottom (no gap)"

        # Verify solid white background (not semi-transparent)
        f_bg = page.evaluate("() => window.getComputedStyle(document.querySelector('#explore-sticky-filter-bar')).backgroundColor")
        assert f_bg == "rgb(255, 255, 255)", f"Filter bar must have solid white background, got {f_bg}"

        # 3. Further Downward scroll (scrollY = 350)
        page.evaluate("window.scrollTo(0, 350)")
        page.wait_for_timeout(50)

        h_box350 = header.bounding_box()
        s_box350 = search_box.bounding_box()
        f_box350 = filter_bar.bounding_box()

        # Header still at top
        assert h_box350["y"] == 0, "Header must remain at top=0"
        # Search box completely scrolled away
        assert s_box350["y"] + s_box350["height"] <= 56, "Search box must be completely scrolled away"
        # Filter bar stays sticky at y = 55~56px
        assert round(f_box350["y"]) in (55, 56), f"Filter bar must remain sticky at y=55~56px, got {f_box350['y']}"

        # 4. Scroll back to top (scrollY = 0)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(50)

        h_box_back = header.bounding_box()
        s_box_back = search_box.bounding_box()
        f_box_back = filter_bar.bounding_box()

        assert h_box_back["y"] == h_box0["y"], "Header must return to initial y"
        assert round(s_box_back["y"]) == round(s_box0["y"]), "Search box must return to initial y"
        assert round(f_box_back["y"]) == round(f_box0["y"]), "Filter bar must return to initial y"

        browser.close()

def test_category_selection_still_functional(guest_client, db_session):
    """Test that category chips in explore.html render and function properly."""
    res = guest_client.get("/explore")
    assert res.status_code == 200
    html = res.text

    # Verify sticky-filter-bar contains category buttons
    assert 'id="explore-sticky-filter-bar"' in html
    assert 'data-explore-category=""' in html
    assert 'data-explore-category="toner"' in html
    assert 'data-explore-category="ampoule"' in html
    assert 'data-explore-category="lotion/cream"' in html
    assert 'data-explore-category="suncare"' in html
    assert 'data-explore-category="cleanser"' in html
