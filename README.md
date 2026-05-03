[README.md](https://github.com/user-attachments/files/27310958/README.md)

# GenNarrate AI

## Getting started

GenNarrate AI is a containerized full-stack application for automated research report generation. It uses FastAPI, Milvus, Sentence Transformers, and Ollama (Llama 3.2) to extract, search, and generate academic reports from uploaded documents.

## Installation

**Requirements:**
- Docker
- Docker Compose
- (Optional) NVIDIA Container Toolkit (for GPU deployment)

Clone the repository:
```bash
git clone https://gitlab.com/trideum-gennarrate/gennarrate.git
cd gennarrate
```

## Running the application

**CPU Deployment:**
```bash
docker-compose -f docker-compose-cpu.yml up --build
```

**GPU Deployment:**
```bash
docker-compose -f docker-compose-gpu.yml up --build
```

Access the services:
- Frontend: [http://localhost:8080](http://localhost:8080)
- FastAPI API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

**Note:**  
First startup may take several minutes while models are pulled and containers are initialized.

## Key features

- Upload multiple `.pdf`, `.docx`, and `.txt` files
- Automatic text and metadata extraction
- Semantic search over documents using Milvus vector database
- Research report generation (abstract, body, conclusion, citations) via Llama 3.2
- Download final report in `.docx` format
- Real-time frontend streaming of generated content

## Technologies used

- **Backend:** Python 3.11, FastAPI
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Database:** Milvus (Standalone Mode)
- **ML Models:**
  - Sentence-Transformers `all-MiniLM-L6-v2`
  - Ollama server hosting `llama3.2:3b`
- **Containerization:** Docker, Docker Compose
- **Other Packages:** LangChain, pdfplumber, python-docx, PyPDF2

## Detailed Word Document
- Located as GeNarrate_Capstone_Documentation
