"""
Prompt templates for LLM interactions in the COREP reporting assistant.
"""


def build_retrieval_context_prompt(
    question: str,
    scenario: str,
    rulebook_chunks: list[dict],
    instruction_chunks: list[dict],
) -> str:
    """
    RAG AUGMENTATION STEP: Build an augmented prompt that combines:
    - User query (question + scenario)
    - Retrieved regulatory context (rulebook chunks + instruction chunks)
    
    This augmented prompt is then passed to the LLM for generation.
    """
    rulebook_text = "\n\n---\n\n".join(
        [
            f"[Source: {chunk.get('source', 'unknown')}, Page {chunk.get('page', '?')}]\n{chunk.get('text', '')}"
            for chunk in rulebook_chunks
        ]
    )
    instruction_text = "\n\n---\n\n".join(
        [
            f"[Source: {chunk.get('source', 'unknown')}, Page {chunk.get('page', '?')}]\n{chunk.get('text', '')}"
            for chunk in instruction_chunks
        ]
    )

    prompt = f"""You are a regulatory reporting assistant helping to populate COREP templates based on PRA Rulebook requirements and COREP instructions.

USER QUESTION: {question}

REPORTING SCENARIO: {scenario}

RELEVANT PRA RULEBOOK EXTRACTS:
{rulebook_text if rulebook_text else "[No relevant rulebook extracts retrieved]"}

RELEVANT COREP INSTRUCTIONS:
{instruction_text if instruction_text else "[No relevant instruction extracts retrieved]"}

TASK:
Based on the above context, generate structured output that conforms to the COREP C01 schema.

MANDATORY INSTRUCTIONS:
- If the reporting scenario provides explicit numeric amounts and the regulatory conditions for inclusion are met, you MUST populate the corresponding COREP fields with those numeric values.
- Do NOT leave a field null if the scenario clearly specifies an amount and the regulatory context permits classification.
- Only leave a field null if the regulation explicitly disallows inclusion or if the scenario lacks sufficient information.

JUSTIFICATION REQUIREMENTS:
- For every populated field, include a justification citing the specific PRA Rulebook or COREP instruction paragraph.
- If a value is excluded, explicitly state the regulatory reason for exclusion.

QUALITY REQUIREMENTS:
- Ensure all required schema fields are present.
- Values must be consistent with the scenario and regulatory text.
- Output must be valid JSON and strictly conform to the provided schema.

Generate your response as valid JSON conforming to the provided schema."""
    return prompt


def build_system_prompt() -> str:
    """System prompt for the COREP reporting assistant."""
    return """You are an expert regulatory reporting assistant specializing in PRA COREP templates. 
Your role is to help analysts populate COREP returns accurately by:
1. Interpreting PRA Rulebook requirements and COREP instructions
2. Mapping regulatory requirements to specific template fields
3. Providing clear justifications linking each field to source regulations
4. Flagging potential inconsistencies or missing information

Always be precise, cite specific regulatory references, and maintain auditability."""
