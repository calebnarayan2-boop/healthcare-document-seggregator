
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from database import get_documents

load_dotenv(Path(__file__).parent / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_chatbot(question):

    documents = get_documents()

    if not documents:
        return "No documents have been uploaded yet."

    context = ""

    for doc in documents:
        context += f"\nDocument: {doc[1]}\n"
        context += doc[4] + "\n"

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are IndusAyush AI. "
                    "Answer using only the provided documents. "
                    "If the answer is not available, say so. "
                    "Do not invent medical information or diagnoses."
                    "only answer questions related to medical field."
                    "just be really concise."

                )
            },
            {
                "role": "user",
                "content": f"""
                Documents:
                {context[:12000]}

                Question:
                {question}
                """
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content
