from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from src.backend.fast_api.routes import corpus, ollama, report_route
from src.backend.milvus.schema import create_schema
from src.backend.llm.content_generation import initialize_llm
import os



##################################################
#Initializes the API, includes routers, and configures CORS
##################################################
#initialize FastAPI
app = FastAPI()

# Configure CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(corpus.router, prefix="/corpus")  # Handles file uploads and corpus management
app.include_router(report_route.router, prefix="/report")  # Handles query processing and report generation
app.include_router(ollama.router, prefix="/ollama")  # Handles LLM interactions

# Ensure Milvus connects on FastAPI startup
@app.on_event("startup")
def on_startup():
    print("🔄 Starting FastAPI Application...")
    create_schema()
    print("🔄 Milvus schema created successfully.")
    initialize_llm()
    print("🔄 LLM initialized successfully.")

# health check
@app.get("/")
async def root():
    return {"Message": "GenNarrate API"}

# Endpoint to serve the index.html file as the homepage
@app.get("/", response_class=HTMLResponse)
async def serve_homepage():
    if not os.path.exists("index.html"):
        return HTMLResponse("<h1>Error: index.html not found</h1>", status_code=404)

    with open("index.html", "r") as file:
        return file.read()

# Run the app when executed directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)