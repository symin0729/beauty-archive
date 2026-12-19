from playwright.sync_api import sync_playwright
import urllib.parse
import os

svgs = [
    ("ref_prod_recent_o.png", "제품 브랜드 검색 최근 검색어 o.svg"),
    ("ref_prod_recent_x.png", "제품 브랜드 검색 최근 검색어 x.svg"),
    ("ref_prod_autocomplete.png", "제품 브랜드 검색 자동완성.svg"),
    ("ref_ingr_recent_o.png", "성분 검색 최근검색어 o.svg"),
    ("ref_ingr_recent_x.png", "성분 검색 최근검색어 x.svg"),
    ("ref_ingr_autocomplete.png", "성분 검색 자동완성.svg"),
]

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    base_dir = os.path.abspath('frontend/assets/search-reference')
    for png_name, svg_name in svgs:
        file_path = os.path.join(base_dir, svg_name)
        file_url = 'file:///' + file_path.replace('\\', '/')
        page.goto(file_url)
        page.screenshot(path=png_name)
        print(f"Rendered {svg_name} -> {png_name}")
    browser.close()
