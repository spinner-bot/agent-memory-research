"""Exercise file:// navigation and controls at desktop and phone widths (Playwright)."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--chromium", help="optional installed Chromium or headless-shell path")
    opts.add_argument("--screenshots", type=Path)
    args = opts.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    guide = ROOT / "guide"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        for viewport in [{"width": 1280, "height": 900}, {"width": 390, "height": 844}]:
            context = browser.new_context(viewport=viewport, offline=True)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("requestfailed", lambda request: errors.append(request.url))
            for path in sorted(guide.glob("*.html")):
                page.goto(path.as_uri())
                page.evaluate("document.fonts.ready")
                assert page.locator("h1").is_visible(), path.name
                overflow = page.evaluate("document.documentElement.scrollWidth > innerWidth")
                assert not overflow, (path.name, viewport, "page overflow")
                if args.screenshots and path.stem in {"index", "state", "landscape", "directions"}:
                    page.screenshot(path=args.screenshots / f'{path.stem}-{viewport["width"]}.png')
            page.goto((guide / "index.html").as_uri())
            page.get_by_role("button", name="训练信号").click()
            assert page.locator("[data-group]:visible").count() == 3
            page.get_by_role("button", name="全部").click()
            assert page.locator("[data-group]:visible").count() == 7
            page.locator('a[href="cicl.html"]').click()
            page.locator("#budget").fill("3")
            assert "0.373" in page.locator("#budget-result").inner_text()
            page.goto((guide / "methods.html").as_uri())
            page.locator("#loss-weight").fill("4")
            assert "-24.00" in page.locator("#net-value").inner_text()
            assert not errors, errors
            print(viewport["width"], "px: all pages, filters and both sliders passed offline")
            context.close()
        browser.close()


if __name__ == "__main__":
    main()
