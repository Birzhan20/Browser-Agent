"""Extractor module - page information extraction."""

from playwright.sync_api import Page
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class PageElement:
    """Represents interactive page element."""
    index: int
    tag: str
    selector: str
    text: str
    attributes: Dict[str, str]


class DOMExtractor:
    """Extracts page structure and content."""

    def __init__(self, page: Page):
        """Initializes extractor."""
        self._page = page

    def get_page_state(self) -> Dict[str, Any]:
        """Gets current page state."""
        url = self._page.url
        title = self._page.title()
        elements = self._extract_interactive_elements()

        return {
            "url": url,
            "title": title,
            "elements": elements
        }

    def _extract_interactive_elements(self) -> List[Dict[str, Any]]:
        """Extracts interactive elements."""
        script = """
        () => {
            const elements = [];
            const selectors = [
                'a[href]',
                'button',
                'input',
                'textarea',
                'select',
                '[role="button"]',
                '[role="link"]',
                '[role="menuitem"]',
                '[onclick]',
                '[tabindex]:not([tabindex="-1"])'
            ];
            
            const allElements = document.querySelectorAll(selectors.join(','));
            let index = 0;
            
            for (const el of allElements) {
                if (!el.offsetParent && el.tagName !== 'INPUT') continue;
                
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 || rect.height === 0) continue;
                if (rect.top < 0 || rect.top > window.innerHeight) continue;
                
                const text = (el.innerText || el.value || el.placeholder || 
                             el.getAttribute('aria-label') || el.title || '').trim().slice(0, 100);
                
                let selector = '';
                if (el.id) {
                    selector = '#' + el.id;
                } else if (el.name) {
                    selector = `${el.tagName.toLowerCase()}[name="${el.name}"]`;
                } else if (el.className && typeof el.className === 'string') {
                    const classes = el.className.split(' ').filter(c => c && !c.includes('__')).slice(0, 2);
                    if (classes.length > 0) {
                        selector = el.tagName.toLowerCase() + '.' + classes.join('.');
                    }
                }
                
                if (!selector) {
                    selector = el.tagName.toLowerCase();
                    if (text) {
                        selector += `:text("${text.slice(0, 30)}")`;
                    }
                }
                
                elements.push({
                    index: index++,
                    tag: el.tagName.toLowerCase(),
                    selector: selector,
                    text: text,
                    type: el.type || null,
                    href: el.href || null,
                    placeholder: el.placeholder || null
                });
                
                if (elements.length >= 50) break;
            }
            
            return elements;
        }
        """
        try:
            return self._page.evaluate(script)
        except Exception:
            return []

    def get_page_text(self, max_length: int = 2000) -> str:
        """Extracts page text."""
        try:
            text = self._page.evaluate("() => document.body.innerText")
            return text[:max_length] if text else ""
        except Exception:
            return ""

    def format_elements_for_llm(self, elements: List[Dict[str, Any]]) -> str:
        """Formats elements for LLM."""
        if not elements:
            return "На странице не найдено интерактивных элементов."

        lines = ["Интерактивные элементы на странице:"]
        for el in elements:
            desc = f"[{el['index']}] <{el['tag']}>"
            if el.get('text'):
                desc += f" '{el['text']}'"
            if el.get('type'):
                desc += f" (type={el['type']})"
            if el.get('href'):
                desc += f" -> {el['href'][:50]}"
            if el.get('placeholder'):
                desc += f" placeholder='{el['placeholder']}'"
            desc += f" | selector: {el['selector']}"
            lines.append(desc)

        return "\n".join(lines)
