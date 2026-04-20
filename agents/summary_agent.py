from dotenv import load_dotenv
load_dotenv()

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from core.state import DocumentState

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

def summary_agent(state: DocumentState) -> DocumentState:
    """
    Writes a clean executive summary.
    Uses BOTH the raw vision output AND the reasoning
    to produce something more insightful than either alone.
    """
    print(f"\n[Summary Agent] Writing executive summary...")

    messages = [
        SystemMessage(content="""You are an expert at writing executive summaries.
Clear, concise, and actionable. No fluff."""),

        HumanMessage(content=f"""Document type: {state['extracted_structure'].get('document_type', 'unknown')}

Raw content:
{state['raw_text'][:2000]}

Deep analysis:
{state['document_understanding'][:1000]}

Write a 3-paragraph executive summary:
Paragraph 1: What this document is and its purpose
Paragraph 2: Key findings, data points, or content
Paragraph 3: Implications, recommended actions, or next steps""")
    ]

    result = llm.invoke(messages)

    print(f"[Summary Agent] Summary written")

    return {
        "summary": result.content,
        "current_agent": "summary"
    }