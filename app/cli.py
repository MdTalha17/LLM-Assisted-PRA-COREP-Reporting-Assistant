import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.pipeline.reporting_pipeline import ReportingPipeline
from src.utils.logger import logger

app = typer.Typer(help="PRA COREP Reporting Assistant CLI")
console = Console()


@app.command()
def run(
    question: str = typer.Option(..., "--question", "-q", help="Natural language question"),
    scenario: str = typer.Option(..., "--scenario", "-s", help="Brief reporting scenario description"),
    template_id: str = typer.Option("C01", "--template-id", "-t", help="Template ID (e.g., C01)"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Output JSON file path"),
    retrieval_k: int = typer.Option(5, "--retrieval-k", "-k", help="Number of chunks to retrieve per corpus"),
):
    """
    Run the end-to-end COREP reporting pipeline.
    """
    console.print(f"[bold green]Running COREP Reporting Pipeline[/bold green]")
    console.print(f"Template: {template_id}")
    console.print(f"Question: {question}")
    console.print(f"Scenario: {scenario}\n")

    try:
        pipeline = ReportingPipeline()
        result = pipeline.run(
            question=question,
            scenario=scenario,
            template_id=template_id,
            retrieval_k=retrieval_k,
        )

        # Display template extract
        console.print("\n[bold]Template Extract:[/bold]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Field")
        table.add_column("Description")
        table.add_column("Amount", justify="right")

        for row in result["template_rows"]:
            amount = row.get("amount")
            if isinstance(amount, (int, float)):
                amount_str = f"{amount:,.2f}"
            else:
                amount_str = str(amount) if amount is not None else "N/A"
            table.add_row(
                row.get("field", ""),
                row.get("description", ""),
                amount_str,
            )

        console.print(table)

        # Display validation results
        validation = result["validation"]
        if validation["passed"]:
            console.print("\n[bold green]✓ Validation: PASSED[/bold green]")
        else:
            console.print(f"\n[bold red]✗ Validation: FAILED ({len(validation['errors'])} errors)[/bold red]")
            for error in validation["errors"]:
                console.print(f"  - [{error['rule_id']}] {error['description']}")

        # Display audit log summary
        audit_log = result["audit_log"]
        console.print(f"\n[bold]Audit Log:[/bold] {audit_log['total_entries']} entries")
        console.print(Panel(audit_log["entries"][0]["reasoning"][:200] + "..." if audit_log["entries"] else "No entries", title="Sample Reasoning"))

        # Save to file if requested
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            console.print(f"\n[bold green]Results saved to: {output}[/bold green]")

    except Exception as e:
        logger.exception("Pipeline execution failed")
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command()
def ingest(
    source: str = typer.Option(..., "--source", "-s", help="Source corpus: 'rulebook' or 'instructions'"),
    pdf_path: Path = typer.Option(..., "--pdf", "-p", help="Path to PDF file"),
):
    """
    Ingest a PDF into the vector store for retrieval.
    """
    from src.ingestion.pdf_loader import load_pdf_text
    from src.ingestion.text_cleaner import clean_pages
    from src.ingestion.chunker import chunk_text, chunks_to_dicts
    from src.embeddings.embedder import Embedder
    from src.embeddings.vector_store import VectorStore
    from src.utils.config import embedding_config, paths

    console.print(f"[bold green]Ingesting PDF: {pdf_path}[/bold green]")
    console.print(f"Source corpus: {source}\n")

    if source not in ["rulebook", "instructions"]:
        console.print("[bold red]Error: source must be 'rulebook' or 'instructions'[/bold red]")
        raise typer.Exit(code=1)

    # Load and process PDF
    pages = load_pdf_text(pdf_path)
    if not pages:
        console.print("[bold red]Error: No text extracted from PDF[/bold red]")
        raise typer.Exit(code=1)

    cleaned_pages = clean_pages(pages)
    chunks = chunk_text(cleaned_pages, source=pdf_path.stem)
    console.print(f"Created {len(chunks)} chunks from PDF\n")

    # Generate embeddings
    embedder = Embedder()
    texts = [chunk.text for chunk in chunks]
    console.print("Generating embeddings...")
    embeddings = embedder.embed_texts(texts)
    console.print(f"Generated {len(embeddings)} embeddings\n")

    # Add to vector store
    store_path = (
        embedding_config.rulebook_store if source == "rulebook" else embedding_config.instructions_store
    )
    store = VectorStore(path=store_path)
    metadatas = chunks_to_dicts(chunks)
    store.add(embeddings, metadatas)
    store.save()

    console.print(f"[bold green]✓ Successfully ingested {len(chunks)} chunks into {store_path}[/bold green]")


if __name__ == "__main__":
    app()
