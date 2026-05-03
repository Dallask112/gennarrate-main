from fastapi import APIRouter, UploadFile, HTTPException, BackgroundTasks
from typing import List
from src.backend.file_processing.extractors import extract_text
from src.backend.file_processing.metadata_extractors import extract_metadata
from src.backend.sentence_embeddings.embeddings import embedded_object
from src.backend.milvus.milvus_store import store_milvus
from src.backend.milvus.schema import create_schema
from pathlib import Path
import os
from time import sleep


UPLOAD_DIR = "uploads"
TEMPLATE_DIR = "templates"
COLLECTION_NAME = "trideum"

is_processing = False
processing_progress = 0

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(TEMPLATE_DIR, exist_ok=True)

# Create API router instance
router = APIRouter()

#function to save a file to a directory
def save_file(file: UploadFile, directory: str) -> str:
    clean_filename = Path(file.filename).name
    file_path = os.path.join(directory, clean_filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    return clean_filename

def get_files(directory: str) -> List[str]:
    return os.listdir(directory)

def delete_file(filename: str, directory: str):
    path = os.path.join(directory, filename)
    if os.path.exists(path):
        os.remove(path)

def process_and_store_text(filenames: List[str]):
    global is_processing, processing_progress
    is_processing = True
    processing_progress = 0

    all_chunks = []
    total_files = len(filenames)

    for i, filename in enumerate(filenames):
        file_path = os.path.join(UPLOAD_DIR, filename)
        ext = os.path.splitext(filename)[-1].lower()

        if ext not in [".txt", ".pdf", ".docx"]:
            print(f"Unsupported file type: {filename}")
            continue

        text_segments, metadata = extract_file_contents(file_path, ext)

        if not text_segments:
            print(f"No text extracted from {filename}")
            continue

        try:
            embedded_data = {
                "paragraphs": text_segments,
                "metadata": metadata
            }
            embeddings = embedded_object(embedded_data)
        except Exception as e:
            print(f"Embedding generation failed for {filename}: {e}")
            continue

        if embeddings:
            all_chunks.extend(embeddings)
        else:
            print(f"No embeddings generated for {filename}")

        # update progress
        processing_progress = int(((i + 1) / total_files) * 100)

    if all_chunks:
        try:
            create_schema()
            store_milvus(COLLECTION_NAME, all_chunks)
            print(f"Stored {len(all_chunks)} embeddings successfully.")
        except Exception as e:
            print(f"Failed to store embeddings in Milvus: {e}")
            raise HTTPException(status_code=500, detail="Failed to store data in vector DB.")
    else:
        print("No valid chunks to store.")

    is_processing = False
    processing_progress = 100

    return {
        "message": f"Processed {len(filenames)} file(s). Stored {len(all_chunks)} embedding chunk(s)."
    }

def extract_file_contents(file_path: str, ext: str):
    try:
        with open(file_path, "rb") as f:
            text_segments = extract_text(f, ext)
            if not text_segments:
                return None, None
            f.seek(0)
            metadata = extract_metadata(f, ext, os.path.basename(file_path))
            return text_segments, metadata
    except Exception as e:
        print(f"File Extraction Failed: {file_path}: {e}")
        return None, None


@router.post("/uploadfiles")
async def upload_files(files: List[UploadFile], background_tasks: BackgroundTasks):
    uploaded, failed = [], []

    for file in files:
        try:
            clean_name = save_file(file, UPLOAD_DIR)
            uploaded.append(clean_name)
        except Exception:
            failed.append(file.filename)

    if uploaded:
        # Trigger processing AFTER response
        background_tasks.add_task(process_and_store_text, uploaded)

    return {
        "message": "Files uploaded successfully. Processing will continue in the background.",
        "successful_uploads": uploaded,
        "failed_uploads": failed
    }

@router.get("/processing-status")
async def check_processing_status():
    return {
        "processing": is_processing,
        "progress": processing_progress
    }

@router.get("/list")
async def list_uploaded_files():
    return {"files": get_files(UPLOAD_DIR)}

@router.delete("/delete_all_files")
async def delete_all_uploaded_files():
    try:
        for file in get_files(UPLOAD_DIR):
            delete_file(file, UPLOAD_DIR)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"message": "All uploaded files deleted."}

@router.post("/templates")
async def upload_templates(templates: List[UploadFile]):
    uploaded, failed = [], []

    for file in templates:
        try:
            save_file(file, TEMPLATE_DIR)
            uploaded.append(file.filename)
        except Exception:
            failed.append(file.filename)

    return {
        "message": "Template upload completed.",
        "successful_uploads": uploaded,
        "failed_uploads": failed
    }

@router.get("/templates")
async def list_templates():
    return {"templates": get_files(TEMPLATE_DIR)}

@router.delete("/delete_templates")
async def delete_templates():
    try:
        for file in get_files(TEMPLATE_DIR):
            delete_file(file, TEMPLATE_DIR)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"message": "All templates deleted."}