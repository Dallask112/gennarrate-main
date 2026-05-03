from pymilvus import Collection, connections
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
def search_milvus(query):    
    #encode query
    query_embedding = [model.encode(query)] #data in collection.search must be a list[list[float]]
    collection = Collection(name='trideum') 
    collection.load()
        #used to quickly access the objects
    search_params = {
        "metric_type": "IP",
        "params": {'nprobe': 10}
    }
    
    similarity_threshold = 0.28 #milvus will return results with a similarity score above this threshold
    search_results = collection.search(                   #collection.search returns two dimentiional list
        data= query_embedding , #used for search
        anns_field ='embeddings', #field to search
        param =search_params, # uses index created in schema.py
        limit = 16384, # max amount of records milvus allows u to return 
        output_fields=['text', 'meta_data'] # fields we return 
        )
    
    relevant_content = []
    seen_texts = set()  # Keep track of seen texts to prevent duplicates
    for results in search_results[0]:  #search_results is a two dimensional list so we need to loop through the inner list
        if results.score >= similarity_threshold:    
            text = results.entity.get('text')
            if text not in seen_texts:  # Check if text is already seen
                seen_texts.add(text)  # Add to set to prevent duplicates
                relevant_content.append(
                    { 'text': text, 
                    'meta_data': results.entity.get('meta_data') }
                )
    
    return relevant_content
    