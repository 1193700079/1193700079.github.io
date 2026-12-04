#!/usr/bin/env python3
"""Capture screenshots of the liquid-glass profile site for visual review.

Usage: python3 scripts/screenshots.py <site-root> <out-dir>
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright


def main():
    site = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)

    shots = [
        # (name, path, theme, viewport, full_page)
        ("home-light", "/", "light", (1440, 900), False),
        ("home-dark", "/", "dark", (1440, 900), False),
        ("cv-light", "/cv/", "light", (1280, 1400), False),
        ("cv-dark", "/cv/", "dark", (1280, 1400), False),
        ("blog-light", "/blog/", "light", (1280, 1000), False),
        ("blog-dark", "/blog/", "dark", (1280, 1000), False),
        ("home-light-full", "/", "light", (1440, 900), True),
        ("home-dark-full", "/", "dark", (1440, 900), True),
    ]

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for name, path, theme, (vw, vh), full in shots:
            page = browser.new_page(viewport={"width": vw, "height": vh})
            page.goto(f"http://127.0.0.1:8123{path}", wait_until="networkidle")
            # Apply theme without user interaction: set attr + dispatch click if needed.
            page.evaluate(
                """(t) => {
                    const r = document.documentElement;
                    r.setAttribute('data-theme', t);
                    const btn = document.querySelector('.theme-button');
                    if (btn) { btn.setAttribute('aria-pressed', String(t === 'dark')); }
                }""",
                theme,
            )
            page.wait_for_timeout(700)  # let backdrop-filter / transitions settle
            target = out / f"{name}.png"
            page.screenshot(path=str(target), full_page=full)
            print(f"wrote {target}")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
