from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from src.backend.report_generation.generate_report import (
    draft_report_stream,
    export_as_word,
)
import os

router = APIRouter()

class ReportInput(BaseModel):
    query: str
    template: str
    length: int

@router.post("/generate", response_class=StreamingResponse)
async def stream_generated_report(data: ReportInput):
    try:
        stream = draft_report_stream(data.query, data.length, data.template)
        chunks = []

        async def wrapped_stream():
            async for chunk in stream:
                chunks.append(chunk)
                yield chunk

            # filter out system/log lines
            filtered = [
                line for line in "".join(chunks).splitlines()
                if not any(line.strip().lower().startswith(prefix) for prefix in [
                    "generating report for topic",
                    "found",
                    "llm started",
                    "generating abstract",
                    "report generation complete",
                    "Here is",
                ])
            ]

            cleaned_content = "\n".join(filtered).strip()
            export_as_word(cleaned_content, "Research_Report.docx")

        return StreamingResponse(wrapped_stream(), media_type="text/plain")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/download")
async def download_generated_report(data: ReportInput):
    file_path = "Research_Report.docx"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not ready yet.")

    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="Research_Report.docx"
    )