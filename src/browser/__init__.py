"""Browser module - browser management via Playwright."""

from .controller import BrowserController
from .extractor import DOMExtractor
from .actions import BrowserActions

__all__ = ["BrowserController", "DOMExtractor", "BrowserActions"]
