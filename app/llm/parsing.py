"""Parse the model answer"""

from __future__ import annotations

import re


_THINK_PATTERN = re.compile(r"<think>.*?(?:</think>|$)", re.I | re.S)
_ANSWER_PATTERN = re.compile(r"<answer>(.*?)</answer>", re.I | re.S)
_RATIONALE_PATTERN = re.compile(r"<rationale>(.*?)</rationale>", re.I | re.S)


def parse_model_output(raw: str) -> tuple[str, str]:
    """Return answer"""

    cleaned = _THINK_PATTERN.sub("", raw or "").strip()
    answer_match = _ANSWER_PATTERN.search(cleaned)
    rationale_match = _RATIONALE_PATTERN.search(cleaned)

    answer = answer_match.group(1).strip() if answer_match else cleaned
    rationale = rationale_match.group(1).strip() if rationale_match else ""

    if answer_match:
        # remove tagged sections from surrounding text.
        answer = answer.strip()
        
    if not rationale:
        rationale = (
            "The response was produced from the current question, selected tools, "
            "retrieved knowledge and available conversation memory."
        )
        
    return answer, rationale
