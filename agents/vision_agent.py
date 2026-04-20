from dotenv import load_dotenv
load_dotenv()

import json
from openai import OpenAI
from core.state import DocumentState

client = OpenAI()

def vision_agent(state: DocumentState) -> DocumentState:
    """
    THE CORE MULTIMODAL AGENT.

    This is what makes this project different from everything else.
    Instead of sending text to an LLM, we send IMAGES.
    GPT-4o reads the document visually — exactly like a human would.

    It sees:
    - Text content
    - Tables and their structure
    - Charts and diagrams
    - Handwriting
    - Logos and visual elements
    - Layout and formatting
    """
    print(f"\n[Vision Agent] Reading {len(state['page_images'])} page(s) visually...")

    # Build message with all page images
    content = [
        {
            "type": "text",
            "text": """You are an expert document analyst with vision capabilities.
Read this document carefully and extract:
1. All text content
2. Document type and purpose
3. Key entities (names, dates, numbers, organizations)
4. Table contents if any
5. Main topics and themes
6. Document structure

Be thorough and accurate."""
        }
    ]

    # Add each page as an image
    for i, page_b64 in enumerate(state["page_images"]):
        content.append({
            "type": "text",
            "text": f"Page {i+1}:"
        })
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{page_b64}",
                "detail": "high"
            }
        })

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": content}],
        max_tokens=4000
    )

    raw_text = response.choices[0].message.content
    print(f"[Vision Agent] Extracted {len(raw_text)} chars from document")

    # Extract basic metadata
    metadata = {
        "pages": len(state["page_images"]),
        "file_type": state["file_type"],
        "file_path": state["file_path"],
        "chars_extracted": len(raw_text)
    }

    return {
        "raw_text": raw_text,
        "metadata": metadata,
        "current_agent": "vision"
    }