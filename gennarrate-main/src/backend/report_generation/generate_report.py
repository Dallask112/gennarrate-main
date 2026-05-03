from pymilvus import connections, Collection
from docx import Document
from src.backend.llm.content_generation import generate_content
from src.backend.llm.milvus_extractor import search_milvus
from src.backend.report_generation.templates import get_template

def _connect_and_load_milvus(collection_name="trideum"):
    connections.connect(host="milvus-standalone", port=19530)
    collection = Collection(collection_name)

    if not collection.indexes:
        collection.create_index("embeddings", {
            "metric_type": "IP",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 100}
        })

    collection.load()
    return collection

def gather_insights(topic: str):
    try:
        _connect_and_load_milvus()
        insights = search_milvus(topic)

        if not insights:
            raise ValueError("Couldn't find enough relevant information.")
        return insights

    except Exception as e:
        raise RuntimeError(f"Failed to gather insights: {str(e)}")

async def draft_report(topic: str, pages: int, template_name="default"):
    try:
        insights = gather_insights(topic)
        content_gen = generate_content(topic, pages)

        # Accumulate parts from the generator
        abstract = ""
        body = ""
        citations = ""

        current_section = None
        async for chunk in content_gen:
            chunk_lower = chunk.strip().lower()
            if "abstract:" in chunk_lower:
                current_section = "abstract"
                continue
            elif "body:" in chunk_lower:
                current_section = "body"
                continue
            elif "citations:" in chunk_lower:
                current_section = "citations"
                continue

            if current_section == "abstract":
                abstract += chunk
            elif current_section == "body":
                body += chunk
            elif current_section == "citations":
                citations += chunk

        if not body.strip():
            raise ValueError("Content generator returned an invalid format.")

        template = get_template(template_name)

        report = template.format(
            title=topic,
            introduction="",
            abstract=abstract.strip(),
            body=body.strip(),
            conclusion="",
            citations=citations.strip(),
            insights="\n".join(insight.get("text", "") for insight in insights)
        )

        return report

    except Exception as e:
        raise RuntimeError("Report generation failed: {str(e)}")

async def draft_report_stream(topic: str, pages: int, template_name="default"):
    try:
        yield f"Generating report for topic: '{topic}'\n\n"

        _connect_and_load_milvus()
        insights = search_milvus(topic)

        if not insights:
            yield f"No insights found for topic '{topic}'.\n"
            return

        async for chunk in generate_content(topic, pages):
            yield chunk

        yield "\nReport generation complete.\n"

    except Exception as e:
        yield "\nAn error occurred while generating the report.\n"

def export_as_word(report_content: str, file_name="Research_Report.docx"):
    try:
        if not report_content.strip():
            raise ValueError("No content to export.")

        doc = Document()
        for section in report_content.strip().split("\n\n"):
            if section.strip().startswith("**"):
                doc.add_heading(section.replace("**", "").strip(), level=2)
            else:
                doc.add_paragraph(section.strip())

        doc.save(file_name)
        return file_name

    except Exception as e:
        raise IOError(f"Failed to export Word document: {str(e)}")

async def generate_and_export_report(topic: str, pages: int, template_name="default", file_name="Research_Report.docx"):
    try:
        report = await draft_report(topic, pages, template_name)
        export_as_word(report, file_name)
    except Exception as e:
        raise RuntimeError(f"Background report generation failed: {str(e)}")