"""Core module - AI agent main loop."""

import json
from typing import Dict, Any, Optional, Callable
from ..browser.controller import BrowserController
from ..browser.actions import BrowserActions
from ..llm.client import ClaudeClient
from .context import ConversationContext
from .prompts import get_system_prompt


class BrowserAgent:
    """Autonomous browser agent."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        headless: bool = False,
        max_iterations: int = 30,
        on_action: Optional[Callable[[str, Dict, Dict], None]] = None,
        on_thinking: Optional[Callable[[str], None]] = None
    ):
        """Initializes agent."""
        self._api_key = api_key
        self._headless = headless
        self._max_iterations = max_iterations
        self._on_action = on_action
        self._on_thinking = on_thinking
        
        self._browser: Optional[BrowserController] = None
        self._actions: Optional[BrowserActions] = None
        self._llm: Optional[ClaudeClient] = None
        self._context: Optional[ConversationContext] = None

    def run(self, task: str) -> str:
        """Executes task in browser."""
        self._browser = BrowserController(headless=self._headless)
        self._browser.launch()
        self._actions = BrowserActions(self._browser.page)
        self._llm = ClaudeClient(api_key=self._api_key)
        self._context = ConversationContext()

        try:
            self._context.add_user_message(task)
            
            for iteration in range(self._max_iterations):
                response = self._llm.send_message(
                    messages=self._context.messages,
                    system_prompt=get_system_prompt()
                )

                if response["text"] and self._on_thinking:
                    self._on_thinking(response["text"])

                if not response["tool_calls"]:
                    if response["text"]:
                        self._context.add_assistant_message(response["text"])
                    continue

                self._context.add_tool_use(response["tool_calls"], response["text"])

                tool_results = []
                for tool_call in response["tool_calls"]:
                    result = self._execute_tool(tool_call["name"], tool_call["input"])
                    
                    if self._on_action:
                        self._on_action(tool_call["name"], tool_call["input"], result)

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_call["id"],
                        "content": json.dumps(result, ensure_ascii=False)
                    })

                    if tool_call["name"] == "task_complete":
                        self._context.mark_complete(
                            tool_call["input"].get("summary", "Task completed"),
                            tool_call["input"].get("success", True)
                        )

                self._context.add_tool_results(tool_results)

                if self._context.is_complete:
                    return self._context.task_result

            return "Task incomplete: maximum iterations reached"

        finally:
            if self._browser:
                self._browser.close()

    def _execute_tool(self, name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Executes agent tool."""
        tool_map = {
            "navigate_to_url": lambda: self._actions.navigate_to_url(inputs["url"]),
            "click_element": lambda: self._actions.click_element(inputs["selector"]),
            "type_text": lambda: self._actions.type_text(
                inputs["selector"],
                inputs["text"],
                inputs.get("press_enter", False)
            ),
            "take_screenshot": lambda: self._actions.take_screenshot(
                inputs.get("full_page", False)
            ),
            "scroll_page": lambda: self._actions.scroll_page(
                inputs["direction"],
                inputs.get("amount", 500)
            ),
            "wait": lambda: self._actions.wait(min(inputs["seconds"], 10)),
            "query_dom": lambda: self._actions.query_dom(inputs["query"]),
            "go_back": lambda: self._actions.go_back(),
            "press_key": lambda: self._actions.press_key(inputs["key"]),
            "task_complete": lambda: {
                "success": True,
                "message": inputs.get("summary", "Task completed")
            }
        }

        if name in tool_map:
            try:
                return tool_map[name]()
            except Exception as e:
                return {"success": False, "message": f"Error executing {name}: {str(e)}"}
        else:
            return {"success": False, "message": f"Unknown tool: {name}"}
