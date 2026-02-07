# RAG Pipeline Architecture

This document describes how the PRA COREP Reporting Assistant implements the standard RAG (Retrieval-Augmented Generation) pipeline.

## RAG Pipeline Overview

The application follows the standard 4-step RAG pipeline:

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌─────────────┐
│  Ingestion  │ --> │  Retrieval    │ --> │ Augmentation  │ --> │  Generation │
└─────────────┘     └──────────────┘     └──────────────┘     └─────────────┘
```

## Step-by-Step Breakdown

### 1. Ingestion (Pre-processing)

**Purpose**: Prepare documents for retrieval by extracting, chunking, and embedding text.

**Implementation**:
- **Location**: `app/cli.py` → `ingest` command
- **Components**:
  - `src/ingestion/pdf_loader.py`: Extract text from PDFs
  - `src/ingestion/text_cleaner.py`: Normalize and clean text
  - `src/ingestion/chunker.py`: Split text into overlapping chunks
  - `src/embeddings/embedder.py`: Generate sentence embeddings
  - `src/embeddings/vector_store.py`: Store embeddings and metadata

**Process**:
1. Load PDF → extract page-level text
2. Clean text (normalize whitespace)
3. Chunk text (1200 chars, 200 char overlap)
4. Generate embeddings for each chunk
5. Store embeddings + metadata in vector store (JSON file)

**Usage**:
```bash
python -m app.cli ingest --source rulebook --pdf data/raw/pra_rulebook/own_funds_rules.pdf
```

### 2. Retrieval

**Purpose**: Find the most relevant document chunks for a given query.

**Implementation**:
- **Location**: `src/pipeline/reporting_pipeline.py` → `run()` method
- **Components**:
  - `src/retrieval/retriever.py`: Orchestrates retrieval
  - `src/embeddings/embedder.py`: Embeds query text
  - `src/embeddings/vector_store.py`: Performs similarity search

**Process**:
1. Embed user query using same embedding model
2. Perform cosine similarity search in vector store
3. Retrieve top-k chunks from each corpus (rulebook, instructions)
4. Return chunks with metadata (source, page, text, etc.)

**Code**:
```python
# In reporting_pipeline.py
rulebook_results = self.retriever.retrieve(
    query=question, corpus="rulebook", k=retrieval_k
)
```

### 3. Augmentation

**Purpose**: Combine retrieved context with the user query to create an enriched prompt.

**Implementation**:
- **Location**: `src/llm/prompt_templates.py` → `build_retrieval_context_prompt()`
- **Called from**: `src/llm/structured_output.py` → `generate_structured_output()`

**Process**:
1. Format retrieved chunks with source metadata
2. Combine rulebook chunks and instruction chunks
3. Build prompt that includes:
   - User question
   - Reporting scenario
   - Retrieved regulatory extracts
   - Task instructions

**Code**:
```python
# In prompt_templates.py
def build_retrieval_context_prompt(
    question: str,
    scenario: str,
    rulebook_chunks: list[dict],
    instruction_chunks: list[dict],
) -> str:
    # Combines retrieved context with user query
```

### 4. Generation

**Purpose**: Use LLM to generate structured output based on the augmented prompt.

**Implementation**:
- **Location**: `src/llm/structured_output.py` → `generate_structured_output()`
- **Components**:
  - `src/llm/llm_client.py`: OpenAI API client
  - `src/llm/prompt_templates.py`: Prompt construction

**Process**:
1. Load JSON schema for target template
2. Build system prompt (role definition)
3. Build augmented user prompt (with retrieved context)
4. Call LLM with JSON response format constraint
5. Parse and validate JSON response
6. Return structured output

**Code**:
```python
# In structured_output.py
raw_response = llm_client.chat_completion(
    system_prompt=system_prompt,
    user_prompt=user_prompt,  # Contains augmented context
    response_format={"type": "json_object"},
)
```

## Complete Flow Example

```python
# 1. INGESTION (done separately, one-time)
pipeline = ReportingPipeline()
# ... ingestion happens via CLI ...

# 2. RETRIEVAL
rulebook_chunks = retriever.retrieve(query="How should CET1 be treated?", corpus="rulebook", k=5)

# 3. AUGMENTATION (happens inside generate_structured_output)
augmented_prompt = build_retrieval_context_prompt(
    question="How should CET1 be treated?",
    scenario="UK bank, standardised approach",
    rulebook_chunks=rulebook_chunks,
    instruction_chunks=instruction_chunks
)

# 4. GENERATION
structured_output = llm_client.chat_completion(
    system_prompt=system_prompt,
    user_prompt=augmented_prompt
)
```

## Post-Processing Steps

After the RAG pipeline, the application performs additional steps:

1. **Template Mapping**: Convert structured JSON to COREP template format
2. **Validation**: Run validation rules on structured output
3. **Audit Logging**: Build audit trail linking fields to regulatory sources

These are domain-specific steps for regulatory reporting and are not part of the core RAG pipeline.

## Key Design Decisions

1. **Separate Corpora**: Maintain separate vector stores for rulebook and instructions
2. **Dual Retrieval**: Retrieve from both corpora and combine in augmentation step
3. **Structured Output**: Use JSON schema constraints to ensure consistent LLM output
4. **Audit Trail**: Track which regulatory chunks informed each field for compliance

## Vector Store Implementation

- **Storage**: JSON files with embeddings as nested lists
- **Search**: sklearn NearestNeighbors with cosine similarity
- **Persistence**: Embeddings and metadata stored together for easy loading

## Future Enhancements

Potential improvements to the RAG pipeline:

1. **Hybrid Retrieval**: Combine semantic search with keyword/BM25 search
2. **Re-ranking**: Use cross-encoder to re-rank retrieved chunks
3. **Query Expansion**: Expand user query with related terms
4. **Metadata Filtering**: Filter chunks by date, source, or other metadata
5. **Chunk Overlap Handling**: Deduplicate or merge overlapping chunks
