from pydantic import BaseModel


class DocumentCreate(BaseModel):
    title: str
    content: str


class SearchQuery(BaseModel):
    query: str
    limit: int = 3  
