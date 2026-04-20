from typing import TypedDict, Annotated, List
import operator

class DocumentState(TypedDict):
    # Path to uploaded file
    file_path: str

    # File type detected
    file_type: str

    # Raw extracted text from document
    raw_text: str

    # Base64 encoded images of document pages
    page_images: list

    # Structured extraction — entities, tables, key points
    extracted_structure: dict

    # Deep reasoning about the document
    document_understanding: str

    # Executive summary
    summary: str

    # Question asked by user
    question: str

    # Answer to the question
    answer: str

    # Metadata about the document
    metadata: dict

    # Current agent
    current_agent: str