import json
from pathlib import Path
from typing import Any, Dict, List

from src.utils.config import paths
from src.utils.logger import logger


def load_template(template_id: str) -> Dict[str, Any]:
    """Load a COREP template definition."""
    template_path = paths.data_templates / f"corep_{template_id.lower()}_template.json"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")
    with template_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def map_to_template(
    structured_output: Dict[str, Any], template_id: str
) -> List[Dict[str, Any]]:
    """
    Map structured LLM output to a human-readable template extract.
    Returns a list of rows, each with field, description, and amount.
    """
    template = load_template(template_id)
    rows = []

    template_data = structured_output.get(template_id, {})

    for row_def in template.get("rows", []):
        row_id = row_def.get("row_id")
        field_name = row_def.get("field")
        description = row_def.get("description")
        
        amount = None
        if row_id in template_data:
            amount = template_data[row_id].get("value")

        rows.append(
            {
                "field": field_name,
                "description": description,
                "amount": amount,
            }
        )

    logger.info("Mapped structured output to %d template rows", len(rows))
    return rows
