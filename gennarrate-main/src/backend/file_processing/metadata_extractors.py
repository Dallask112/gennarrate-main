from typing import Union
import pdfplumber
import docx
import os

def extract_metadata_pdf(file: Union[str, bytes], filename: str) -> dict:
    """Extract minimal metadata from a PDF file."""
    try:
        if not isinstance(file, str):
            file.seek(0)
        with pdfplumber.open(file) as pdf:
            meta = pdf.metadata or {}
            return {
                "filename": os.path.basename(filename),
                "title": meta.get("Title"),
                "author": meta.get("Author"),
            }
    except Exception as e:
        print(f"[PDF Metadata Extraction Error]: {e}")
        return {"filename": os.path.basename(filename)}

def extract_metadata_docx(file: Union[str, bytes], filename: str) -> dict:
    """Extract minimal metadata from a DOCX file."""
    try:
        document = docx.Document(file)
        props = document.core_properties
        return {
            "filename": os.path.basename(filename),
            "title": props.title,
            "author": props.author,
        }
    except Exception as e:
        print(f"[DOCX Metadata Extraction Error]: {e}")
        return {"filename": os.path.basename(filename)}

def extract_metadata_txt(file: Union[str, bytes], filename: str) -> dict:
    """Extract only the filename for TXT files."""
    return {"filename": os.path.basename(filename)}

def extract_metadata(file: Union[str, bytes], file_type: str, filename: str) -> dict:
    """Route file to the appropriate extractor with minimal metadata."""
    file_type = file_type.lower()
    if file_type.endswith(".pdf"):
        return extract_metadata_pdf(file, filename)
    elif file_type.endswith(".docx"):
        return extract_metadata_docx(file, filename)
    elif file_type.endswith(".txt"):
        return extract_metadata_txt(file, filename)
    else:
        print(f"[Unsupported file type for metadata]: {file_type}")
        return {"filename": os.path.basename(filename)}