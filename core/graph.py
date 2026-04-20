from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import StateGraph, END
from core.state import DocumentState
from agents.vision_agent import vision_agent
from agents.extraction_agent import extraction_agent
from agents.reasoning_agent import reasoning_agent
from agents.summary_agent import summary_agent
from agents.qa_agent import qa_agent

def build_graph():
    graph = StateGraph(DocumentState)

    graph.add_node("vision", vision_agent)
    graph.add_node("extraction", extraction_agent)
    graph.add_node("reasoning", reasoning_agent)
    graph.add_node("summary", summary_agent)
    graph.add_node("qa", qa_agent)

    graph.add_edge("vision", "extraction")
    graph.add_edge("extraction", "reasoning")
    graph.add_edge("reasoning", "summary")
    graph.add_edge("summary", "qa")
    graph.add_edge("qa", END)

    graph.set_entry_point("vision")

    compiled = graph.compile()
    print("[Graph] Multimodal Document Intelligence Agent compiled")
    return compiled

doc_graph = build_graph()