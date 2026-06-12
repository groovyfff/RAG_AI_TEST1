from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END
from app.vector_db import search_documents_in_db


class AgentState(TypedDict):
    query: str       
    context: List    
    response: str    


def retrieve_context_node(state: AgentState):
    print(f"\n[LANGGRAPH] Шаг 1: Searching in Qdrant by - '{state['query']}'")
    
    
    db_results = search_documents_in_db(query=state["query"], limit=2)
    
    
    return {"context": db_results}


def generate_answer_node(state: AgentState):
    print("[LANGGRAPH] Шаг 2: Forming the answer based on context")
    
    if not state["context"]:
        return {"response": "I checked base, but didn't find anything relevant."}
    
    
    best_match = state["context"][0]
    
    
    ai_response = (
        f"Hey! According to data base (документ: '{best_match['title']}', "
        f"accuracy: {round(best_match['score'] * 100, 1)}%): "
        f"\n\n{best_match['content']}"
    )
    
    return {"response": ai_response}


workflow = StateGraph(AgentState)


workflow.add_node("retrieve_context", retrieve_context_node)
workflow.add_node("generate_answer", generate_answer_node)


workflow.add_edge(START, "retrieve_context")          
workflow.add_edge("retrieve_context", "generate_answer")
workflow.add_edge("generate_answer", END)               


agent_app = workflow.compile()
