from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

CDP_URL = "http://127.0.0.1:9222"


class BrowserService:
    def __init__(self, cdp_url: str = CDP_URL):
        self.cdp_url = cdp_url

    def _with_page(self, url_contains: str, action):
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(self.cdp_url)
            pages = [page for context in browser.contexts for page in context.pages]
            page = next((pg for pg in pages if url_contains.lower() in pg.url.lower()), None)
            if page is None:
                raise RuntimeError(f"ไม่พบ Tab ที่ URL มีข้อความ: {url_contains}")
            result = action(page)
            # ปิดเฉพาะการเชื่อมต่อ Playwright ไม่สั่งปิด Chrome
            return result

    def list_tabs(self):
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(self.cdp_url)
            tabs = []
            for context in browser.contexts:
                for page in context.pages:
                    try:
                        tabs.append({"title": page.title(), "url": page.url})
                    except Exception:
                        tabs.append({"title": "(อ่านชื่อไม่ได้)", "url": page.url})
            return tabs

    def extract(self, url_contains: str, selector: str):
        def action(page):
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            locator = page.locator(selector)
            count = locator.count()
            values = []
            for i in range(min(count, 100)):
                text = locator.nth(i).inner_text(timeout=3000).strip()
                if text:
                    values.append(text)
            return values
        return self._with_page(url_contains, action)

    def get_question_text(self, url_contains: str, selector: str):
        values = self.extract(url_contains, selector)
        return "\n\n".join(values)

    def fill_and_submit(self, url_contains: str, input_selector: str,
                        send_selector: str, prompt: str):
        def action(page):
            box = page.locator(input_selector).last
            box.wait_for(state="visible", timeout=15000)
            box.fill(prompt)
            if send_selector.strip():
                button = page.locator(send_selector).last
                if button.count() and button.is_visible():
                    button.click()
                else:
                    box.press("Enter")
            else:
                box.press("Enter")
            return "ส่งข้อความไปยังหน้า AI แล้ว"
        return self._with_page(url_contains, action)

    def read_stable_response(self, url_contains: str, response_selector: str,
                             timeout_seconds: int = 90):
        import time

        def action(page):
            deadline = time.time() + timeout_seconds
            previous = ""
            stable_count = 0
            latest = ""
            while time.time() < deadline:
                locator = page.locator(response_selector)
                if locator.count():
                    try:
                        latest = locator.last.inner_text(timeout=3000).strip()
                    except PlaywrightTimeoutError:
                        latest = ""
                if latest and latest == previous:
                    stable_count += 1
                else:
                    stable_count = 0
                if latest and stable_count >= 3:
                    return latest
                previous = latest
                time.sleep(1)
            if latest:
                return latest
            raise TimeoutError("หมดเวลารอคำตอบ หรือไม่พบ Response Selector")
        return self._with_page(url_contains, action)
