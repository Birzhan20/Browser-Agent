"""Controller module - browser lifecycle management."""

from playwright.sync_api import sync_playwright, Browser, Page, Playwright
from typing import Optional


class BrowserController:
    """Manages browser via Playwright."""

    def __init__(self, headless: bool = False):
        """Initializes browser controller."""
        self._headless = headless
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None

    def launch(self) -> Page:
        """Launches browser and creates page."""
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.firefox.launch(
            headless=self._headless
        )
        context = self._browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="ru-RU"
        )
        self._page = context.new_page()
        return self._page

    @property
    def page(self) -> Optional[Page]:
        """Returns active page."""
        return self._page

    def close(self) -> None:
        """Closes browser."""
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
        self._page = None
        self._browser = None
        self._playwright = None

    def __enter__(self) -> "BrowserController":
        """Context manager enter."""
        self.launch()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.close()
