"""Client module - Anthropic Claude API client."""

import os
from anthropic import Anthropic
from typing import List, Dict, Any, Optional, Generator
from .tools import get_tool_definitions


class ClaudeClient:
    """Anthropic Claude API client."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initializes Claude client."""
        self._api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self._api_key:
            raise ValueError("ANTHROPIC_API_KEY is required")

        self._model = model or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self._client = Anthropic(api_key=self._api_key)
        self._tools = get_tool_definitions()

    def send_message(
        self,
        messages: List[Dict[str, Any]],
        system_prompt: str,
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """Sends message to Claude."""
        response = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system_prompt,
            tools=self._tools,
            messages=messages
        )

        return self._parse_response(response)

    def _parse_response(self, response) -> Dict[str, Any]:
        """Parses Claude API response."""
        result = {
            "text": "",
            "tool_calls": [],
            "stop_reason": response.stop_reason
        }

        for block in response.content:
            if block.type == "text":
                result["text"] += block.text
            elif block.type == "tool_use":
                result["tool_calls"].append({
                    "id": block.id,
                    "name": block.name,
                    "input": block.input
                })

        return result

    def create_tool_result_message(
        self,
        tool_use_id: str,
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Creates tool result message."""
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": str(result)
        }
