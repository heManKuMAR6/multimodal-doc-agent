from dotenv import load_dotenv
load_dotenv()

import os
import shutil
from fastapi import FastAPI, File, UploadFile, Form
from pydantic import BaseModel
from core.graph import doc_graph
from core.document_processor import process_document
import uvicorn

app = FastAPI(
    title="Multimodal Document Intelligence Agent",
    description="Upload any PDF or image — agents read it visually, extract structure, reason about it, and answer questions",
    version="1.0.0"
)

class DocumentResponse(BaseModel):
    file_type: str
    pages_processed: int
    document_type: str
    summary: str
    answer: str
    key_entities: list
    main_topics: list

@app.get("/health")
def health():
    return {"status": "healthy", "service": "multimodal-doc-agent"}

@app.post("/analyze", response_model=DocumentResponse)
async def analyze_document(
    file: UploadFile = File(...),
    question: str = Form(default="What is this document about?")
):
    print(f"\n[API] Received: {file.filename} | Question: {question}")

    # Save uploaded file
    os.makedirs("uploads", exist_ok=True)
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Process document into images
    file_type, page_images = process_document(file_path)
    print(f"[API] Processed {len(page_images)} pages")

    # Run through agent pipeline
    initial_state = {
        "file_path": file_path,
        "file_type": file_type,
        "raw_text": "",
        "page_images": page_images,
        "extracted_structure": {},
        "document_understanding": "",
        "summary": "",
        "question": question,
        "answer": "",
        "metadata": {},
        "current_agent": ""
    }

    result = doc_graph.invoke(initial_state)

    # Cleanup uploaded file
    os.remove(file_path)

    return DocumentResponse(
        file_type=result["file_type"],
        pages_processed=len(result["page_images"]),
        document_type=result["extracted_structure"].get("document_type", "unknown"),
        summary=result["summary"],
        answer=result["answer"],
        key_entities=result["extracted_structure"].get("key_entities", []),
        main_topics=result["extracted_structure"].get("main_topics", [])
    )

if __name__ == "__main__":
    uvicorn.run("api.app:app", host="0.0.0.0", port=8004, reload=True)