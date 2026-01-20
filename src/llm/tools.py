"""Tools module - Claude tool definitions."""

TOOLS = [
    {
        "name": "navigate_to_url",
        "description": "Navigate to a specified URL in the browser. Use this to open websites.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to navigate to (e.g., 'https://google.com' or 'google.com')"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "click_element",
        "description": "Click on an element on the page. Use CSS selectors or text-based selectors.",
        "input_schema": {
            "type": "object",
            "properties": {
                "selector": {
                    "type": "string",
                    "description": "CSS selector or text selector for the element to click (e.g., '#submit-btn', '.menu-item', 'button:text(\"Submit\")')"
                }
            },
            "required": ["selector"]
        }
    },
    {
        "name": "type_text",
        "description": "Type text into an input field or textarea.",
        "input_schema": {
            "type": "object",
            "properties": {
                "selector": {
                    "type": "string",
                    "description": "CSS selector for the input field"
                },
                "text": {
                    "type": "string",
                    "description": "The text to type"
                },
                "press_enter": {
                    "type": "boolean",
                    "description": "Whether to press Enter after typing (default: false)"
                }
            },
            "required": ["selector", "text"]
        }
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot of the current page for visual analysis.",
        "input_schema": {
            "type": "object",
            "properties": {
                "full_page": {
                    "type": "boolean",
                    "description": "Capture the entire page including scrollable area (default: false)"
                }
            },
            "required": []
        }
    },
    {
        "name": "scroll_page",
        "description": "Scroll the page up or down to see more content.",
        "input_schema": {
            "type": "object",
            "properties": {
                "direction": {
                    "type": "string",
                    "enum": ["up", "down"],
                    "description": "Direction to scroll"
                },
                "amount": {
                    "type": "integer",
                    "description": "Number of pixels to scroll (default: 500)"
                }
            },
            "required": ["direction"]
        }
    },
    {
        "name": "wait",
        "description": "Wait for a specified number of seconds. Use this when page is loading or for timing.",
        "input_schema": {
            "type": "object",
            "properties": {
                "seconds": {
                    "type": "number",
                    "description": "Number of seconds to wait (max 10)"
                }
            },
            "required": ["seconds"]
        }
    },
    {
        "name": "query_dom",
        "description": "Analyze the current page DOM structure. Returns list of interactive elements and page content. Use this to understand what's on the page and find elements to interact with.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Your question about the page content (e.g., 'What buttons are available?', 'Is there a search field?')"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "go_back",
        "description": "Navigate back to the previous page in browser history.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "press_key",
        "description": "Press a keyboard key (Enter, Escape, Tab, ArrowDown, etc.).",
        "input_schema": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "The key to press (e.g., 'Enter', 'Escape', 'Tab', 'ArrowDown')"
                }
            },
            "required": ["key"]
        }
    },
    {
        "name": "task_complete",
        "description": "Mark the task as complete and provide a summary of what was accomplished.",
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "Summary of what was accomplished"
                },
                "success": {
                    "type": "boolean",
                    "description": "Whether the task was completed successfully"
                }
            },
            "required": ["summary", "success"]
        }
    }
]


def get_tool_definitions() -> list:
    """Returns tool definitions for Claude API."""
    return TOOLS
