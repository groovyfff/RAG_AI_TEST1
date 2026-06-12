from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.schemas import DocumentCreate, SearchQuery
from app.vector_db import init_vector_db, add_document_to_db
from app.agent import agent_app 

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initialising vector data base...")
    init_vector_db()
    yield
    print("Finishing process")

app = FastAPI(title="AI Knowledge Base API", lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "AI Backend is running"}

@app.post("/add-document")
async def add_document(doc: DocumentCreate):
    doc_id = add_document_to_db(title=doc.title, content=doc.content)
    return {
        "status": "success",
        "document_id": doc_id,
        "message": f"Document '{doc.title}' sucessfully vectorised and saved in Qdrant!"
    }

@app.post("/search")
async def search_knowledge_base(search: SearchQuery):
    
    initial_state = {
        "query": search.query,
        "context": [],
        "response": ""
    }
    
    
    final_state = agent_app.invoke(initial_state)
    
    
    return {
        "query": final_state["query"],
        "results": final_state["context"],
        "ai_answer": final_state["response"]
    }
