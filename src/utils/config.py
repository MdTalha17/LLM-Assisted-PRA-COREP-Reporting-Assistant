import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Paths:
    project_root: Path = PROJECT_ROOT
    data_raw: Path = PROJECT_ROOT / "data" / "raw"
    data_processed: Path = PROJECT_ROOT / "data" / "processed"
    data_templates: Path = PROJECT_ROOT / "data" / "templates"
    schemas: Path = PROJECT_ROOT / "schemas"
    logs: Path = PROJECT_ROOT / "logs"


@dataclass
class LLMConfig:
    provider: str = os.getenv("LLM_PROVIDER", "openai")
    model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))


@dataclass
class EmbeddingConfig:
    model_name: str = os.getenv(
        "EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2"
    )
    rulebook_store: Path = Paths().data_processed / "pra_rulebook_chunks.json"
    instructions_store: Path = Paths().data_processed / "corep_instruction_chunks.json"


paths = Paths()
llm_config = LLMConfig()
embedding_config = EmbeddingConfig()

