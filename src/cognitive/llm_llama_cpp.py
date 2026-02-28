from __future__ import annotations

import re
from typing import Iterator

from llama_cpp import Llama


SENTENCE_END_RE = re.compile(r"([^.?!]*[.?!])")


class LlamaCppResponder:
    def __init__(
        self,
        model_path: str,
        ctx_size: int,
        max_tokens: int,
        threads: int,
        temperature: float,
    ) -> None:
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.llm = Llama(
            model_path=model_path,
            n_ctx=ctx_size,
            n_threads=threads,
            verbose=False,
        )

    @staticmethod
    def build_prompt(user_text: str, visible_objects: list[str]) -> str:
        objects = ", ".join(visible_objects) if visible_objects else "nothing"
        return (
            "System: Keep answers short (1-2 sentences). "
            "You are an offline assistant on Raspberry Pi.\n"
            f"You can see: {objects}.\n"
            f"User says: {user_text}\n"
            "Assistant:"
        )

    def stream_sentences(self, prompt: str) -> Iterator[str]:
        buffer = ""
        stream = self.llm(
            prompt,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            stream=True,
            stop=["\nUser:", "\nSystem:"],
        )
        for token in stream:
            piece = token["choices"][0]["text"]
            buffer += piece
            while True:
                match = SENTENCE_END_RE.match(buffer)
                if not match:
                    break
                sentence = match.group(1).strip()
                if sentence:
                    yield sentence
                buffer = buffer[len(match.group(1)) :].lstrip()
        tail = buffer.strip()
        if tail:
            yield tail
