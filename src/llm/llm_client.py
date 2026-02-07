import json
import os
from pathlib import Path
from typing import Any, Dict

from openai import OpenAI

from src.utils.config import llm_config
from src.utils.logger import logger


class LLMClient:
    """
    LLM client wrapper supporting OpenAI-compatible chat completions.
    """

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment or passed explicitly")
        self.model = model or llm_config.model
        self.temperature = llm_config.temperature
        self.client = OpenAI(api_key=self.api_key)

    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Dict[str, Any] | None = None,
    ) -> str:
        """
        Call the LLM and return the content of the assistant's message.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
        }

        if response_format:
            kwargs["response_format"] = response_format

        logger.info("Calling LLM (model=%s)", self.model)
        response = self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        if not content:
            raise ValueError("LLM returned empty content")
        return content
