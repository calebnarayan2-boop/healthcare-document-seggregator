
import shutil
from pathlib import Path
from chatbot import ask_chatbot
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from database import (
    create_table,
    add_document,
    get_documents,
    get_document_by_id,
    delete_document
)
from fastapi import HTTPException
from document_reader import read_document
from classifier import classify_document
from database import create_table, add_document, get_documents

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE = BASE_DIR / "storage"

CATEGORIES = {
    "Prescriptions": "prescriptions",
    "Lab Reports": "lab_reports",
    "Scans": "scans",
    "Hospital Records": "hospital_records",
    "Doctor Notes": "doctor_notes",
    "Other": "other"
}

@app.on_event("startup")
def startup():
    create_table()

@app.get("/")
def home():
    return {"message": "IndusAyush AI is running"}

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    allowed = {".pdf", ".png", ".jpg", ".jpeg"}
    extension = Path(file.filename).suffix.lower()

    if extension not in allowed:
        return {"error": "Unsupported file type"}

    temp_path = STORAGE / "temp" / Path(file.filename).name
    temp_path.parent.mkdir(parents=True, exist_ok=True)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        text = read_document(temp_path)

        if not text.strip():
            return {"error": "No readable text found"}

        result = classify_document(text)

        category = result["category"]
        folder = CATEGORIES[category]

        destination = STORAGE / folder
        destination.mkdir(parents=True, exist_ok=True)

        final_path = destination / Path(file.filename).name
        shutil.move(str(temp_path), str(final_path))

        add_document(
            Path(file.filename).name,
            category,
            str(final_path),
            text
        )

        return {
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "category": category,
            "confidence": result["confidence"],
            "reason": result["reason"]
        }

    finally:
        if temp_path.exists():
            temp_path.unlink()

@app.get("/documents")
def documents():
    records = get_documents()

    return [
        {
            "id": r[0],
            "filename": r[1],
            "category": r[2],
            "file_path": r[3],
            "upload_date": r[5]
        }
        for r in records
    ]
@app.post("/chat")
def chat(question: str):

    answer = ask_chatbot(question)

    return {
        "question": question,
        "answer": answer
    }
@app.delete("/documents/{doc_id}")
def remove_document(doc_id: int):

    document = get_document_by_id(doc_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = Path(document[3]).resolve()

    try:
        file_path.relative_to(STORAGE.resolve())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid document path"
        )

    if file_path.exists():
        file_path.unlink()

    delete_document(doc_id)

    return {
        "message": "Document deleted successfully"
    }