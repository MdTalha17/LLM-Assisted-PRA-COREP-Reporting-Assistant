from dataclasses import dataclass, asdict
from typing import Any, Dict, List
from datetime import datetime

from src.utils.logger import logger


@dataclass
class AuditEntry:
    """Single audit log entry linking a field to its regulatory sources."""

    field: str
    value: Any
    reasoning: str
    sources: List[Dict[str, Any]]
    timestamp: str


class AuditLogger:
    """
    Maintains an audit log of which regulatory sources informed each populated field.
    """

    def __init__(self):
        self.entries: List[AuditEntry] = []

    def add_entry(
        self,
        field: str,
        value: Any,
        reasoning: str,
        sources: List[Dict[str, Any]],
    ) -> None:
        """Add an audit entry for a field."""
        entry = AuditEntry(
            field=field,
            value=value,
            reasoning=reasoning,
            sources=sources,
            timestamp=datetime.utcnow().isoformat() + "Z",
        )
        self.entries.append(entry)
        logger.debug("Added audit entry for field: %s", field)

    def build_from_structured_output(self, structured_output: Dict[str, Any]) -> None:
        """
        Build audit log entries from row-based COREP structured output.
        """
        for template_id, template_rows in structured_output.items():
            if not isinstance(template_rows, dict):
                continue

            for row_id, row_data in template_rows.items():
                value = row_data.get("value")
                reasoning = row_data.get("justification", "")

                if value is None and not reasoning:
                    continue

                self.add_entry(
                    field=f"{template_id} Row {row_id}",
                    value=value,
                    reasoning=reasoning,
                    sources=[],
                )

    def to_dict(self) -> Dict[str, Any]:
        """Export audit log as a dictionary."""
        return {
            "entries": [asdict(entry) for entry in self.entries],
            "total_entries": len(self.entries),
        }

    def to_readable_string(self) -> str:
        """Generate a human-readable audit log summary."""
        lines = ["=" * 80, "AUDIT LOG", "=" * 80, ""]
        for entry in self.entries:
            lines.append(f"Field: {entry.field}")
            lines.append(f"Value: {entry.value}")
            lines.append(f"Reasoning: {entry.reasoning}")
            if entry.sources:
                lines.append("Sources:")
                for src in entry.sources:
                    corpus = src.get("corpus", "unknown")
                    chunk_id = src.get("chunk_id", "unknown")
                    reference = src.get("reference", "")
                    lines.append(f"  - [{corpus}] {chunk_id} {reference}")
            lines.append("-" * 80)
        return "\n".join(lines)
