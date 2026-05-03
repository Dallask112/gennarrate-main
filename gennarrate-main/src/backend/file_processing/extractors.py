from typing import Optional, List, Union
import pdfplumber
import docx

def extract_text_pdf(file: Union[str, bytes]) -> Optional[List[str]]:
    # extract paragraphs from a PDF file
    try:
        if isinstance(file, str):
            with pdfplumber.open(file) as pdf:
                return [page.extract_text().strip() for page in pdf.pages if page.extract_text()]
        else:
            file.seek(0)
            with pdfplumber.open(file) as pdf:
                return [page.extract_text().strip() for page in pdf.pages if page.extract_text()]
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return None

def extract_text_from_pdf_pages(pdf) -> List[str]:
    # PDF pages into clean paragraphs
    paragraphs = []
    for page in pdf.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            paragraphs.extend(split_into_paragraphs(page_text))
    return paragraphs if paragraphs else None

def extract_text_docx(file: Union[str, bytes]) -> Optional[List[str]]:
    # extract paragraphs from a DOCX file
    try:
        if isinstance(file, str):
            document = docx.Document(file)
        else:
            document = docx.Document(file)
        return [para.text.strip() for para in document.paragraphs if para.text.strip()]
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
        return None

def extract_text_txt(file: Union[str, bytes]) -> Optional[List[str]]:
    # extract paragraphs from a TXT file
    try:
        if isinstance(file, str):
            with open(file, "r", encoding="utf-8") as f:
                content = f.read()
        else:
            content = file.read().decode("utf-8")
        return content.split("\n\n")  # Simple paragraph split
    except Exception as e:
        print(f"error extracting text from txt: {e}")
        return None

def split_into_paragraphs(text: str) -> List[str]:
    # Split text into paragraphs using double newlines
    return [para.strip() for para in text.split("\n\n") if para.strip()]

def extract_text(file: Union[str, bytes], file_type: str) -> Optional[List[str]]:
    # Route file to the appropriate text extractor based on file type
    if file_type.endswith(".pdf"):
        return extract_text_pdf(file)
    elif file_type.endswith(".docx"):
        return extract_text_docx(file)
    elif file_type.endswith(".txt"):
        return extract_text_txt(file)
    else:
        print(f"Unsupported file type: {file_type}")
        return None