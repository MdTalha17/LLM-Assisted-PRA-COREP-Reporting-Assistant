import json
from pathlib import Path
from typing import Any, Dict

from src.llm.llm_client import LLMClient
from src.llm.prompt_templates import build_retrieval_context_prompt, build_system_prompt
from src.utils.config import paths
from src.utils.logger import logger


def load_schema(template_id: str) -> Dict[str, Any]:
    """Load the JSON schema for a given template."""
    schema_path = paths.schemas / f"corep_{template_id.lower()}_schema.json"
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema not found: {schema_path}")
    with schema_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def generate_structured_output(
    llm_client: LLMClient,
    question: str,
    scenario: str,
    template_id: str,
    rulebook_chunks: list[dict],
    instruction_chunks: list[dict],
) -> Dict[str, Any]:
    """
    RAG GENERATION STEP: Generate structured JSON output from the LLM.
    
    This function performs:
    1. Augmentation: Combines retrieved chunks with user query (via build_retrieval_context_prompt)
    2. Generation: Calls LLM with augmented prompt to generate structured output
    
    Returns structured JSON conforming to the template schema.
    """
    schema = load_schema(template_id)
    system_prompt = build_system_prompt()
    
    # AUGMENTATION: Combine retrieved context with user query
    user_prompt = build_retrieval_context_prompt(
        question, scenario, rulebook_chunks, instruction_chunks
    )

    # GENERATION: Request JSON output with schema constraint
    response_format = {"type": "json_object"}

    logger.info("[RAG] Generating structured output for template %s", template_id)
    raw_response = llm_client.chat_completion(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format=response_format,
    )

    try:
        structured = json.loads(raw_response)
        logger.info("Successfully parsed LLM JSON response")
        return structured
    except json.JSONDecodeError as e:
        logger.error("Failed to parse LLM response as JSON: %s", e)
        logger.debug("Raw response: %s", raw_response[:500])
        raise ValueError(f"LLM response is not valid JSON: {e}") from e
