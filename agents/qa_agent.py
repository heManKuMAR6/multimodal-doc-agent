from dotenv import load_dotenv
load_dotenv()

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from core.state import DocumentState

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def qa_agent(state: DocumentState) -> DocumentState:
    """
    Answers specific questions about the document.
    Has access to:
    - Raw vision output (what the model literally saw)
    - Extracted structure (entities, tables, key data)
    - Deep reasoning (understanding and implications)

    This means it can answer both factual AND analytical questions.
    """
    print(f"\n[QA Agent] Answering: {state['question'][:60]}...")

    # If no question asked just skip
    if not state.get("question", "").strip():
        return {
            "answer": "No question provided.",
            "current_agent": "qa"
        }

    messages = [
        SystemMessage(content="""You are an expert document Q&A system.
Answer questions based ONLY on the document content provided.
Be specific, accurate, and cite relevant parts of the document.
If the answer is not in the document, say so clearly."""),

        HumanMessage(content=f"""Document content:
{state['raw_text'][:3000]}

Extracted structure:
{json.dumps(state['extracted_structure'], indent=2)}

Document understanding:
{state['document_understanding'][:1000]}

Question: {state['question']}

Answer the question thoroughly and accurately.""")
    ]

    result = llm.invoke(messages)

    print(f"[QA Agent] Answer generated")

    return {
        "answer": result.content,
        "current_agent": "qa"
    }