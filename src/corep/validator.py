import json
from pathlib import Path
from typing import Any, Dict, List

from src.utils.config import paths
from src.utils.logger import logger


class ValidationError:
    """Represents a single validation error."""

    def __init__(self, rule_id: str, description: str, field: str | None = None):
        self.rule_id = rule_id
        self.description = description
        self.field = field

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "description": self.description,
            "field": self.field,
        }


def load_validation_rules(template_id: str) -> List[Dict[str, Any]]:
    """Load validation rules for a template."""
    rules_path = paths.schemas / "validation_rules.json"
    if not rules_path.exists():
        logger.warning("Validation rules file not found: %s", rules_path)
        return []
    with rules_path.open("r", encoding="utf-8") as f:
        all_rules = json.load(f)
    return all_rules.get(template_id.lower(), {}).get("rules", [])


def validate_structured_output(
    structured_output: Dict[str, Any], template_id: str
) -> List[ValidationError]:
    """
    Run validation rules against structured output.
    Returns a list of ValidationError objects.
    """
    rules = load_validation_rules(template_id)
    errors: List[ValidationError] = []

    for rule in rules:
        rule_id = rule.get("id", "UNKNOWN")
        expression = rule.get("expression", "")
        description = rule.get("description", "")

        try:
            # Simple eval-based validation (in production, use a safer expression evaluator)
            # This is acceptable for a prototype with controlled expressions
            result = eval(expression, {"__builtins__": {}}, structured_output)
            if not result:
                errors.append(ValidationError(rule_id=rule_id, description=description))
        except Exception as e:
            logger.warning("Error evaluating validation rule %s: %s", rule_id, e)
            errors.append(
                ValidationError(
                    rule_id=rule_id,
                    description=f"Validation rule evaluation failed: {e}",
                )
            )

    logger.info("Validation completed: %d errors found", len(errors))
    return errors
