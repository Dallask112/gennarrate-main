from pymilvus import Collection, connections

def store_milvus(collection_name, data):
    connections.connect(host="milvus-standalone", port=19530)

    collection = Collection(collection_name)

    #used to quickly access the objects
    index_params = {
        "metric_type": "IP",
        "index_type": "IVF_FLAT",
        "params": {'nlist': 100}
    }

    if not collection.has_index():
        print(f"📌 Index not found for '{collection_name}', creating...")
        collection.create_index('embeddings', index_params)

    collection.load()

    # Insert Data
    insert_data = collection.insert(data)
    print(f"Inserted {len(data)} records into '{collection_name}'")

    return insert_data