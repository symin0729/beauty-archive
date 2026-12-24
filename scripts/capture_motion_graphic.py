import os
import sys
sys.path.insert(0, os.path.abspath("."))
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

import time
from playwright.sync_api import sync_playwright

output_dir = os.path.join(os.getcwd(), "docs", "screenshots")
os.makedirs(output_dir, exist_ok=True)

html_path = os.path.abspath("frontend/motion-graphic/index.html")
file_url = f"file:///{html_path.replace(os.sep, '/')}"

print(f"Loading motion graphic from: {file_url}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # 1. 1x scale context (1920x1080)
    context_1x = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=1
    )
    page_1x = context_1x.new_page()

    # 2. 2x scale context (High-DPI Retina: 3840x2160)
    context_2x = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=2
    )
    page_2x = context_2x.new_page()

    # Start both in parallel
    print("Starting animation on both contexts...")
    page_1x.goto(f"{file_url}?clean=1", wait_until="networkidle")
    page_2x.goto(f"{file_url}?clean=1", wait_until="networkidle")

    print("Waiting for animation to complete (20 seconds)...")
    page_1x.wait_for_function("() => document.getElementById('timer-text') && document.getElementById('timer-text').textContent === '20.00s'", timeout=35000)
    page_2x.wait_for_function("() => document.getElementById('timer-text') && document.getElementById('timer-text').textContent === '20.00s'", timeout=35000)

    # Extra settle time for CSS transitions / particle effects
    time.sleep(1.5)

    # Capture 1: Clean 1920x1080 (Primary requested format)
    clean_path_1x = os.path.join(output_dir, "data_pipeline_motion_graphic_final_1920x1080.png")
    page_1x.screenshot(path=clean_path_1x, full_page=False)
    print(f"Captured: {clean_path_1x}")

    # Capture 2: Ultra High-Res 2x (3840x2160 high quality)
    clean_path_2x = os.path.join(output_dir, "data_pipeline_motion_graphic_final_2x.png")
    page_2x.screenshot(path=clean_path_2x, full_page=False)
    print(f"Captured: {clean_path_2x}")

    # Capture 3: With player controls visible on 1920x1080
    page_1x.evaluate("() => { const c = document.getElementById('player-controls'); if (c) c.style.display = 'flex'; }")
    time.sleep(0.3)
    ctrl_path = os.path.join(output_dir, "data_pipeline_motion_graphic_final_with_controls.png")
    page_1x.screenshot(path=ctrl_path, full_page=False)
    print(f"Captured: {ctrl_path}")

    browser.close()

print("\nSUCCESS: All motion graphic final screenshots captured!")
