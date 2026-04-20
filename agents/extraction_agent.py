from dotenv import load_dotenv
load_dotenv()

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from core.state import DocumentState

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def extraction_agent(state: DocumentState) -> DocumentState:
    """
    Takes the raw vision output and structures it.
    Pulls out entities, tables, key data points
    in a clean JSON format for downstream agents.
    """
    print(f"\n[Extraction Agent] Structuring document content...")

    messages = [
        SystemMessage(content="""You are an expert information extractor.
Extract structured information from document content.
Respond ONLY with valid JSON. No markdown, no preamble."""),

        HumanMessage(content=f"""Document content:
{state['raw_text'][:4000]}

Extract and return JSON with:
{{
    "document_type": "what kind of document is this",
    "title": "document title if found",
    "date": "date if found",
    "author_or_org": "author or organization if found",
    "key_entities": ["list of important names, orgs, numbers"],
    "main_topics": ["list of main topics covered"],
    "tables_found": true/false,
    "table_summary": "summary of any tables if present",
    "key_numbers": ["important numerical data points"],
    "language": "document language"
}}""")
    ]

    result = llm.invoke(messages)

    try:
        clean = result.content.strip().replace("```json", "").replace("```", "")
        extracted = json.loads(clean)
    except:
        extracted = {
            "document_type": "unknown",
            "title": "unknown",
            "key_entities": [],
            "main_topics": [],
            "tables_found": False
        }

    print(f"[Extraction Agent] Document type: {extracted.get('document_type')}")
    print(f"[Extraction Agent] Topics: {extracted.get('main_topics', [])[:3]}")

    return {
        "extracted_structure": extracted,
        "current_agent": "extraction"
    }