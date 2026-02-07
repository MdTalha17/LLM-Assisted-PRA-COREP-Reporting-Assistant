# COREP Reporting Assistant (Prototype)

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)
![Status](https://img.shields.io/badge/status-prototype-orange)
![License](https://img.shields.io/badge/license-MIT-green)

An LLM-assisted regulatory reporting assistant designed to help financial institutions automate the generation of **COREP (Common Reporting Framework)** templates. This prototype demonstrates an end-to-end workflow for the **C 01.00 (Own Funds)** template, leveraging Retrieval-Augmented Generation (RAG) to ground answers in the **PRA Rulebook** and **EBA COREP Instructions**.

---

## 🚀 Key Features

- **Regulatory RAG Pipeline**: Retrieves precise context from the PRA Rulebook and COREP instructions to answer reporting queries.
- **Structured Extraction**: Generates strictly validated JSON output conforming to COREP template schemas.
- **Audit Trail**: Provides a transparent "chain of thought" linking every reported figure back to the specific regulatory text that justified it.
- **Automated Validation**: Runs basis consistency checks on the generated values to ensure regulatory compliance.

## 🏗️ Architecture Overview

The system follows a modular architecture designed for auditability and extendability:

1.  **Ingestion Layer**: pdf parsing -> chunking -> embedding generated via `sentence-transformers`.
2.  **Retrieval Layer**: Vector store search to find relevant regulatory clauses.
3.  **Generation Layer**: LLM (configurable) produces structured data based on retrieved context.
4.  **Validation Layer**: Pydantic models and logic checks ensure data integrity.

## 📂 Project Structure

```text
├── app/                  # Application entry points (CLI)
├── data/
│   ├── raw/              # Source PDFs (PRA Rulebook, Instructions)
│   ├── processed/        # Ingested chunks and embeddings
│   └── templates/        # JSON definitions of COREP templates
├── docs/                 # Documentation (RAG Pipeline details)
├── schemas/              # Pydantic models for generic and specific templates
├── src/                  # Core library code
│   ├── ingestion/        # Parsing and chunking logic
│   ├── retrieval/        # Vector store and search
│   ├── llm/              # LLM interface and prompt engineering
│   └── pipeline/         # Orchestration of the RAG flow
├── notebooks/            # Experimental notebooks
└── tests/                # Unit and integration tests
```

## 🛠️ Getting Started

### Prerequisites

- Python 3.10 or higher
- An API key for your LLM provider (e.g., OpenAI)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-org/corep-assistant.git
    cd corep-assistant
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Configuration

Create a `.env` file in the root directory and add your API keys:

```ini
OPENAI_API_KEY=sk-your-api-key-here
# Optional: Configure embedding model or other settings
# EMBEDDING_MODEL=all-MiniLM-L6-v2
```

## 📖 Usage

The application is interacting primarily through a command-line interface (CLI).

### 1. Ingest Regulatory Documents

Before running queries, you must ingest the source PDF documents into the vector store.

```bash
# Ingest PRA Rulebook
python -m app.cli ingest --source rulebook --pdf data/raw/pra_rulebook/own_funds_rules.pdf

# Ingest COREP Instructions
python -m app.cli ingest --source instructions --pdf data/raw/corep_instructions/corep_c01_instructions.pdf
```

### 2. Run the Reporting Assistant

Generate a report draft by strictly defining the reporting scenario and the specific question.

```bash
python -m app.cli run \
  --template-id C01 \
  --question "How should CET1 instruments be treated for this exposure?" \
  --scenario "UK bank, standardised approach, simple balance sheet, no Tier 2 capital."
```

**Output:**
The tool will output:
1.  Retrieved regulatory context.
2.  Generated JSON data for the C01 template.
3.  Validation results.
4.  An audit log mapping values to source rules.

## 📚 Documentation

For a deep dive into the retrieval and generation logic, please refer to:
- [RAG Pipeline Documentation](docs/RAG_PIPELINE.md)

## 🤝 Contributing

Contributions are welcome! Please feel free to verify the `schemas` against the latest EBA taxonomy or improve the retrieval accuracy in `src/retrieval`.

## 📄 License

This project is licensed under the MIT License.
