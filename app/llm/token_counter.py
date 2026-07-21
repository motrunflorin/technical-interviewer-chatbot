"""Token estimation"""

from __future__ import annotations

import math

try:
    import tiktoken
except ImportError:  # pragma: no cover
    tiktoken = None


class TokenCounter:
    def __init__(self) -> None:
        if tiktoken is None:
            self.encoding = None
        else:
            try:
                self.encoding = tiktoken.get_encoding("o200k_base")
            except Exception:
                self.encoding = None

    def count_text(self, text: str) -> int:
        if not text:
            return 0
        
        if self.encoding is not None:
            try:
                return len(self.encoding.encode(text))
            except Exception:
                pass
            
        return max(1, math.ceil(len(text) / 4))

    def count_messages(self, messages: list[dict[str, str]]) -> int:
        total = 2
        
        for message in messages:
            total += 4
            total += self.count_text(message.get("role", ""))
            total += self.count_text(message.get("content", ""))
            
        return total


token_counter = TokenCounter()
