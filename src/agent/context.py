"""Context module - conversation context management."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ActionResult:
    """Agent action result."""
    tool_name: str
    tool_input: Dict[str, Any]
    result: Dict[str, Any]
    timestamp: float


class ConversationContext:
    """Manages conversation context and history."""

    def __init__(self, max_messages: int = 50):
        """Initializes context."""
        self._messages: List[Dict[str, Any]] = []
        self._action_history: List[ActionResult] = []
        self._max_messages = max_messages
        self._task_complete = False
        self._task_result: Optional[str] = None

    @property
    def messages(self) -> List[Dict[str, Any]]:
        """Returns message history."""
        return self._messages

    @property
    def is_complete(self) -> bool:
        """Returns task completion status."""
        return self._task_complete

    @property
    def task_result(self) -> Optional[str]:
        """Returns task result."""
        return self._task_result

    def add_user_message(self, content: str) -> None:
        """Adds user message."""
        self._messages.append({
            "role": "user",
            "content": content
        })
        self._truncate_if_needed()

    def add_assistant_message(self, content: Any) -> None:
        """Adds assistant message."""
        if isinstance(content, str):
            self._messages.append({
                "role": "assistant",
                "content": content
            })
        else:
            self._messages.append({
                "role": "assistant",
                "content": content
            })
        self._truncate_if_needed()

    def add_tool_use(self, tool_calls: List[Dict[str, Any]], text: str = "") -> None:
        """Adds tool use message."""
        content = []
        if text:
            content.append({"type": "text", "text": text})
        
        for call in tool_calls:
            content.append({
                "type": "tool_use",
                "id": call["id"],
                "name": call["name"],
                "input": call["input"]
            })
        
        self._messages.append({
            "role": "assistant",
            "content": content
        })

    def add_tool_results(self, results: List[Dict[str, Any]]) -> None:
        """Adds tool results."""
        self._messages.append({
            "role": "user",
            "content": results
        })
        self._truncate_if_needed()

    def mark_complete(self, result: str, success: bool = True) -> None:
        """Marks task as complete."""
        self._task_complete = True
        self._task_result = result

    def reset(self) -> None:
        """Resets context."""
        self._messages = []
        self._action_history = []
        self._task_complete = False
        self._task_result = None

    def _truncate_if_needed(self) -> None:
        """Truncates message history if limit exceeded."""
        if len(self._messages) > self._max_messages:
            self._messages = self._messages[-self._max_messages:]
