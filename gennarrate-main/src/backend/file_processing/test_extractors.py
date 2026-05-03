import os
from extractors import extract_text

UPLOAD_DIR = "test_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)  # Ensure test directory exists

# Sample test files
test_files = {
    "test.txt": "This is a test text file.\n\nIt has multiple paragraphs.",
    "test.pdf": "This is a test PDF file.\n\nIt also has multiple paragraphs.",
    "test.docx": "This is a test DOCX file.\n\nThis is the second paragraph."
}

# Create test files
for filename, content in test_files.items():
    file_path = os.path.join(UPLOAD_DIR, filename)
    if filename.endswith(".txt"):
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
    elif filename.endswith(".pdf"):
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, content)
        pdf.output(file_path)
    elif filename.endswith(".docx"):
        from docx import Document
        doc = Document()
        for paragraph in content.split("\n\n"):
            doc.add_paragraph(paragraph)
        doc.save(file_path)

# Test extraction
for filename in test_files.keys():
    file_path = os.path.join(UPLOAD_DIR, filename)
    file_type = os.path.splitext(filename)[1]

    with open(file_path, "rb") as file_obj:
        extracted_text = extract_text(file_obj, file_type)

    print(f"\nExtracted text from {filename}:")
    print(extracted_text)
    print("=" * 40)
