from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')

def embedded_object(data: dict):
    paragraphs = data["paragraphs"]
    metadata = data["metadata"]

    final_object = []
    for paragraph in paragraphs:
        embedding = model.encode(paragraph)
        text_object = {
            "text": paragraph,
            "embeddings": embedding.tolist(),
            "meta_data": metadata
        }
        final_object.append(text_object)
    return final_object
