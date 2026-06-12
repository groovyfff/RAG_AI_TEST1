import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from fastembed import TextEmbedding

qdrant_client = QdrantClient(host="localhost", port=6333)
embedding_model = TextEmbedding()
COLLECTION_NAME = "knowledge_base"

def init_vector_db():
    if not qdrant_client.collection_exists(collection_name=COLLECTION_NAME):
        vector_size = 384
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={"size": vector_size, "distance": "Cosine"}
        )
        print(f"Collection '{COLLECTION_NAME}' created sucessfully!")

def add_document_to_db(title: str, content: str) -> str:
    embeddings = list(embedding_model.embed([content]))
    vector = embeddings[0].tolist()
    point_id = str(uuid.uuid4())
    
    payload = {"title": title, "content": content}
    
    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(id=point_id, vector=vector, payload=payload)
        ]
    )
    return point_id

def search_documents_in_db(query: str, limit: int = 3):
    query_embeddings = list(embedding_model.embed([query]))
    query_vector = query_embeddings[0].tolist()
    
    search_result = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=limit
    ).points
    
    formatted_results = []
    for point in search_result:
        formatted_results.append({
            "id": point.id,
            "score": point.score,
            "title": point.payload.get("title"),
            "content": point.payload.get("content")
        })
    return formatted_results
