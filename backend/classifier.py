
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv(Path(__file__).parent / ".env")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

CATEGORIES = [
    "Prescriptions",
    "Lab Reports",
    "Scans",
    "Hospital Records",
    "Doctor Notes",
    "Other"
]

def classify_document(text):

    if not text.strip():
        return {
            "category": "Other",
            "confidence": 0,
            "reason": "No readable text found"
        }

    prompt = f"""
    You are a medical document classification system.

    Classify the following document into exactly one category:
    {CATEGORIES}

    Do not provide medical advice or diagnosis.

    Return JSON only:
    {{
        "category": "category name",
        "confidence": 0-100,
        "reason": "short explanation"
    }}

    Document content:
    {text[:8000]}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    result = json.loads(
        response.choices[0].message.content
    )

    if result.get("category") not in CATEGORIES:
        raise ValueError("Invalid document category")

    result["confidence"] = max(
        0, min(100, int(result.get("confidence", 0)))
    )

    return result
