from pymilvus import CollectionSchema, FieldSchema, DataType, Collection, connections, utility


def create_schema(host = "milvus-standalone", port= 19530 ):
    connections.connect(host=host, port=port)

    collection_name = "trideum"

    if not utility.has_collection(collection_name):
        schema = CollectionSchema(
            fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),  #primary key 
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),   #paragraphs field
            FieldSchema(name="embeddings", dtype=DataType.FLOAT_VECTOR, dim=384),  #paragraphs embedded     
            FieldSchema(name="meta_data", dtype=DataType.JSON)  # stores meta data as key:value pairs
            ],
            description="Stores paragraph chunks, their embedded versions, and relevant metadata"
        )

        collection = Collection(name=collection_name, schema=schema)
    else:
        collection = Collection(name=collection_name)

    return collection
