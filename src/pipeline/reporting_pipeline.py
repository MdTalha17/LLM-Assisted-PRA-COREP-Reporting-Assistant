from typing import Dict, Any

from src.corep.audit_logger import AuditLogger
from src.corep.template_mapper import map_to_template
from src.corep.validator import validate_structured_output, ValidationError
from src.llm.llm_client import LLMClient
from src.llm.structured_output import generate_structured_output
from src.retrieval.retriever import Retriever, RetrievalResult
from src.embeddings.embedder import Embedder
from src.utils.logger import logger


class ReportingPipeline:
    """
    End-to-end RAG pipeline orchestrating retrieval, augmentation, generation, mapping, validation, and audit logging.
    
    RAG Pipeline Steps:
    1. Ingestion (pre-processing): PDF → chunks → embeddings → vector store (done separately via CLI)
    2. Retrieval: Query → embeddings → similarity search → relevant chunks
    3. Augmentation: Combine retrieved chunks with user query into prompt
    4. Generation: LLM generates structured output from augmented prompt
    
    Additional Steps:
    5. Template mapping: Map structured output to COREP template format
    6. Validation: Run validation rules on structured output
    7. Audit logging: Build audit trail linking fields to regulatory sources
    """

    def __init__(self):
        self.embedder = Embedder()
        self.retriever = Retriever(embedder=self.embedder)
        self.llm_client = LLMClient()

    def run(
        self,
        question: str,
        scenario: str,
        template_id: str = "C01",
        retrieval_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Execute the full RAG pipeline:
        
        RAG Steps:
        1. RETRIEVAL: Retrieve relevant regulatory text chunks from vector store
        2. AUGMENTATION: Combine retrieved chunks with user query (happens in prompt_templates)
        3. GENERATION: LLM generates structured JSON output from augmented prompt
        
        Post-Processing Steps:
        4. Map structured output to COREP template format
        5. Validate structured output against rules
        6. Build audit log linking fields to regulatory sources

        Returns a dictionary with all outputs and metadata.
        """
        logger.info("Starting RAG pipeline for template %s", template_id)
        logger.info("Question: %s", question)
        logger.info("Scenario: %s", scenario)

        # RAG Step 1: RETRIEVAL
        # Embed query and retrieve top-k relevant chunks from each corpus
        logger.info("[RAG] Step 1: RETRIEVAL - Retrieving relevant regulatory text...")
        rulebook_results = self.retriever.retrieve(
            query=question, corpus="rulebook", k=retrieval_k
        )
        instruction_results = self.retriever.retrieve(
            query=question, corpus="instructions", k=retrieval_k
        )

        rulebook_chunks = [r.metadata for r in rulebook_results]
        instruction_chunks = [r.metadata for r in instruction_results]

        logger.info(
            "[RAG] Retrieved %d rulebook chunks and %d instruction chunks",
            len(rulebook_chunks),
            len(instruction_chunks),
        )

        # RAG Steps 2 & 3: AUGMENTATION + GENERATION
        # Augmentation happens inside generate_structured_output via build_retrieval_context_prompt
        # Generation happens via LLM call with augmented prompt
        logger.info("[RAG] Step 2: AUGMENTATION - Building prompt with retrieved context...")
        logger.info("[RAG] Step 3: GENERATION - Generating structured output from LLM...")
        structured_output = generate_structured_output(
            llm_client=self.llm_client,
            question=question,
            scenario=scenario,
            template_id=template_id,
            rulebook_chunks=rulebook_chunks,
            instruction_chunks=instruction_chunks,
        )

        logger.info("STRUCTURED OUTPUT:\n%s", structured_output)

        # Step 3: Map to template
        logger.info("Step 3: Mapping structured output to template...")
        template_rows = map_to_template(structured_output, template_id)

        # Step 4: Validation
        logger.info("Step 4: Running validation rules...")
        validation_errors = validate_structured_output(structured_output, template_id)

        # Step 5: Audit log
        logger.info("Step 5: Building audit log...")
        audit_logger = AuditLogger()
        audit_logger.build_from_structured_output(structured_output)

        # Compile results
        result = {
            "template_id": template_id,
            "question": question,
            "scenario": scenario,
            "retrieval": {
                "rulebook_chunks": rulebook_chunks,
                "instruction_chunks": instruction_chunks,
            },
            "structured_output": structured_output,
            "template_rows": template_rows,
            "validation": {
                "errors": [e.to_dict() for e in validation_errors],
                "passed": len(validation_errors) == 0,
            },
            "audit_log": audit_logger.to_dict(),
        }

        logger.info("Pipeline completed successfully")
        return result
