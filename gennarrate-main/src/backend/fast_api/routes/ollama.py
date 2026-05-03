from fastapi import FastAPI, HTTPException, APIRouter
from pydantic import BaseModel
import ollama
from src.backend.llm.milvus_extractor import search_milvus

#creates APIRouter instance
router = APIRouter()

#model for the request
class LLMRequest(BaseModel):
    query: str
    
    


@router.get("/search")
async def search_endpoint(query: str):
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    results = search_milvus(query)
    
    if not results:
        return {"Message": "No results found"}
    
    return {"Message": "results found successfully", "Results": results}
