"""Actions module - browser actions for AI agent."""

import os
import time
from datetime import datetime
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout
from typing import Optional, Dict, Any
from .extractor import DOMExtractor


class BrowserActions:
    """Performs browser actions."""

    def __init__(self, page: Page, screenshots_dir: str = "screenshots"):
        """Initializes action handler."""
        self._page = page
        self._screenshots_dir = screenshots_dir
        self._extractor = DOMExtractor(page)
        os.makedirs(screenshots_dir, exist_ok=True)

    def navigate_to_url(self, url: str) -> Dict[str, Any]:
        """Navigates to URL."""
        try:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            self._page.goto(url, wait_until="domcontentloaded", timeout=30000)
            self._page.wait_for_load_state("networkidle", timeout=10000)
            return {
                "success": True,
                "message": f"Successfully navigated to {url}",
                "current_url": self._page.url
            }
        except PlaywrightTimeout:
            return {
                "success": True,
                "message": f"Navigated to {url} (page still loading)",
                "current_url": self._page.url
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Navigation failed: {str(e)}",
                "current_url": self._page.url
            }

    def click_element(self, selector: str) -> Dict[str, Any]:
        """Clicks on element."""
        try:
            if ':text("' in selector:
                text = selector.split(':text("')[1].rstrip('")')
                self._page.get_by_text(text, exact=False).first.click(timeout=5000)
            else:
                self._page.click(selector, timeout=5000)
            time.sleep(0.5)
            return {
                "success": True,
                "message": f"Clicked element: {selector}",
                "current_url": self._page.url
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Click failed on '{selector}': {str(e)}"
            }

    def type_text(self, selector: str, text: str, press_enter: bool = False) -> Dict[str, Any]:
        """Types text into input field."""
        try:
            if ':text("' in selector:
                self._page.get_by_placeholder(text).first.fill(text)
            else:
                self._page.fill(selector, text, timeout=5000)
            
            if press_enter:
                self._page.keyboard.press("Enter")
                time.sleep(1)
            
            return {
                "success": True,
                "message": f"Typed '{text}' into {selector}" + (" and pressed Enter" if press_enter else "")
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Type failed: {str(e)}"
            }

    def take_screenshot(self, full_page: bool = False) -> Dict[str, Any]:
        """Takes page screenshot."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            filepath = os.path.join(self._screenshots_dir, filename)
            self._page.screenshot(path=filepath, full_page=full_page)
            return {
                "success": True,
                "message": f"Screenshot saved as {filename}",
                "filepath": filepath
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Screenshot failed: {str(e)}"
            }

    def scroll_page(self, direction: str = "down", amount: int = 500) -> Dict[str, Any]:
        """Scrolls page."""
        try:
            delta = amount if direction == "down" else -amount
            self._page.mouse.wheel(0, delta)
            time.sleep(0.5)
            return {
                "success": True,
                "message": f"Scrolled {direction} by {amount}px"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Scroll failed: {str(e)}"
            }

    def wait(self, seconds: float) -> Dict[str, Any]:
        """Waits for seconds."""
        time.sleep(seconds)
        return {
            "success": True,
            "message": f"Waited for {seconds} seconds"
        }

    def query_dom(self, query: str) -> Dict[str, Any]:
        """Analyzes page DOM."""
        try:
            state = self._extractor.get_page_state()
            elements_text = self._extractor.format_elements_for_llm(state["elements"])
            page_text = self._extractor.get_page_text(1500)

            return {
                "success": True,
                "message": "DOM analysis complete",
                "url": state["url"],
                "title": state["title"],
                "elements": elements_text,
                "page_content": page_text[:1000] if page_text else "No text content"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"DOM query failed: {str(e)}"
            }

    def go_back(self) -> Dict[str, Any]:
        """Navigates back."""
        try:
            self._page.go_back(timeout=10000)
            time.sleep(1)
            return {
                "success": True,
                "message": "Navigated back",
                "current_url": self._page.url
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Go back failed: {str(e)}"
            }

    def press_key(self, key: str) -> Dict[str, Any]:
        """Presses keyboard key."""
        try:
            self._page.keyboard.press(key)
            time.sleep(0.3)
            return {
                "success": True,
                "message": f"Pressed key: {key}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Key press failed: {str(e)}"
            }
