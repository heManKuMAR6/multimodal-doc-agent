from dotenv import load_dotenv
load_dotenv()

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from core.state import DocumentState

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def reasoning_agent(state: DocumentState) -> DocumentState:
    """
    Builds deep understanding of the document.
    Goes beyond extraction — reasons about:
    - What is the PURPOSE of this document?
    - What are the IMPLICATIONS?
    - What is MISSING or UNUSUAL?
    - What QUESTIONS does this raise?
    """
    print(f"\n[Reasoning Agent] Building document understanding...")

    messages = [
        SystemMessage(content="""You are an expert document analyst.
Go beyond surface extraction — reason deeply about this document.
Think like a senior consultant reading this for the first time."""),

        HumanMessage(content=f"""Document content:
{state['raw_text'][:3000]}

Extracted structure:
{json.dumps(state['extracted_structure'], indent=2)}

Provide deep analysis covering:
1. What is the core purpose of this document?
2. Who is the intended audience?
3. What are the key insights or findings?
4. What decisions or actions does this document support?
5. What is notable, unusual, or important to flag?
6. What context would help better understand this document?

Be insightful and specific.""")
    ]

    result = llm.invoke(messages)

    print(f"[Reasoning Agent] Understanding built ({len(result.content)} chars)")

    return {
        "document_understanding": result.content,
        "current_agent": "reasoning"
    }