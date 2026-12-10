from browser_service import BrowserService


class GeminiAdapter:
    def __init__(self, browser: BrowserService):
        self.browser = browser

    def send_prompt(self, gemini_url: str, input_selector: str,
                    send_selector: str, prompt: str):
        return self.browser.fill_and_submit(
            gemini_url, input_selector, send_selector, prompt
        )

    def get_response(self, gemini_url: str, response_selector: str):
        return self.browser.read_stable_response(
            gemini_url, response_selector
        )
