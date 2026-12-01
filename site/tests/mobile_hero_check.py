"""Check the opening hero lockup fits phone-sized viewports.

Run against a built site served locally: python mobile_hero_check.py URL
Requires Playwright and its Chromium browser.
"""
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1]
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
    for width in (320, 375, 390, 430, 640, 768):
        page = browser.new_page(viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True)
        page.goto(url, wait_until="domcontentloaded")
        page.add_style_tag(content=".ff-word { animation: none !important; transform: none !important; opacity: 1 !important; }")
        page.evaluate("document.fonts.ready")
        for word in page.locator(".ff-word").all():
            bounds = word.bounding_box()
            assert bounds is not None and bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= width + 1, (width, word.inner_text(), bounds)
        print(f"{width}px: hero words fit")
        page.close()
    browser.close()
