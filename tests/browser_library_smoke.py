"""Browser smoke of a real build under a GitHub Pages-style project prefix."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
from threading import Thread
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, default=Path('_site'))
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    site = args.site.resolve()
    if not (site / 'library/index.html').is_file():
        raise ValueError('build the real static site first')
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'manim_math').symlink_to(site, target_is_directory=True)
        class Handler(SimpleHTTPRequestHandler):
            def log_message(self, *_args):pass
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=tmp))
        thread = Thread(target=server.serve_forever, daemon=True);thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                errors = [];page.on('pageerror', lambda error: errors.append(str(error)))
                url = f'http://127.0.0.1:{server.server_port}/manim_math/library/index.html'
                page.goto(url);page.wait_for_selector('.topic-card')
                summary = page.request.get(url.replace('index.html', 'summary.json')).json()
                assert page.locator('.topic-card').count() == summary['topics']
                junior_count = page.locator('.topic-card[data-stage=junior]').count()
                page.locator('#search').fill('JUN-G07-S1-C09-001')
                assert page.locator('.topic-card:visible').count() == 1
                assert 'JUN-G07-S1-C09-001' in page.url
                page.locator('.topic-card:visible h2 a').click()
                assert 'JUN-G07-S1-C09-001' in page.url
                assert '代数式与整式' in page.locator('h1').inner_text()
                assert page.locator('video').count() == 0
                assert '暂无已审核视频版本' in page.inner_text('body')
                page.goto(url)
                page.locator('#stage').select_option('junior')
                assert page.locator('.topic-card:visible').count() == junior_count
                page.locator('#domain').select_option('algebra')
                assert 0 < page.locator('.topic-card:visible').count() < junior_count
                page.locator('#search').fill('no-match-xyz')
                assert page.locator('#no-results').is_visible()
                page.goto(url)
                page.keyboard.press('Tab')
                assert page.locator('.skip').evaluate('(el) => el === document.activeElement')
                page.locator('h1').click()
                if args.screenshots:
                    args.screenshots.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(args.screenshots / 'desktop.png'))
                page.set_viewport_size({'width': 390, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.locator('#search').fill('欧拉')
                assert page.locator('.topic-card:visible').count() >= 1
                if args.screenshots:
                    page.screenshot(path=str(args.screenshots / 'mobile.png'))
                # The legacy gallery is also part of the shipped application.
                page.goto(url.replace('library/index.html', 'index.html'))
                page.wait_for_selector('.level-tab')
                assert page.locator('.level-tab').count() >= 4
                assert 'video references' in page.locator('#statsBar').inner_text()
                assert not errors, errors
                browser.close()
                print('Browser PASS: project-prefix links, filters, empty state, topic page, keyboard focus, 390px overflow; no page errors.')
        finally:
            server.shutdown();server.server_close();thread.join()

if __name__ == '__main__':main()
