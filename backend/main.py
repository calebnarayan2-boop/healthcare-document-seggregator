
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from chatbot import ask_chatbot
from database import (
    create_table,
    add_document,
    get_documents,
    get_document_by_id,
    delete_document
)
from document_reader import read_document
from classifier import classify_document
from modality_classifier import classify_modality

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
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    filename = Path(file.filename).name

    temp_path = STORAGE / "temp" / filename
    temp_path.parent.mkdir(parents=True, exist_ok=True)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        modality = None
        confidence = None
        reason = None
        text = ""

        if extension in {".png", ".jpg", ".jpeg"}:

            text = read_document(temp_path)

            if text.strip():
                text_result = classify_document(text)

                if text_result["category"] not in ["Scans", "Other"]:
                    category = text_result["category"]
                    confidence = float(text_result["confidence"])
                    reason = text_result["reason"]

                else:
                    result = classify_modality(temp_path)
                    category = "Scans"
                    modality = result["modality"]
                    confidence = result["confidence"]
                    reason = "Classified using CNN image model"

            else:
                result = classify_modality(temp_path)
                category = "Scans"
                modality = result["modality"]
                confidence = result["confidence"]
                reason = "Classified using CNN image model"

        else:
            text = read_document(temp_path)

            if not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="No readable text found in PDF"
                )

            result = classify_document(text)

            category = result["category"]
            confidence = float(result["confidence"])
            reason = result["reason"]

        folder = CATEGORIES[category]

        destination = STORAGE / folder

        if modality:
            destination = destination / modality

        destination.mkdir(parents=True, exist_ok=True)

        final_path = destination / filename

        if final_path.exists():
            raise HTTPException(
                status_code=409,
                detail="A file with this name already exists"
            )

        shutil.move(str(temp_path), str(final_path))

        add_document(
            filename,
            category,
            str(final_path),
            text,
            modality
        )

        return {
            "message": "Document uploaded successfully",
            "filename": filename,
            "category": category,
            "modality": modality,
            "confidence": confidence,
            "reason": reason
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
            "upload_date": r[5],
            "modality": r[6]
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

    current_storage = STORAGE.resolve()

    old_storage = (
        BASE_DIR.parent / "indusayush_ai" / "storage"
    ).resolve()

    allowed = False

    for folder in [current_storage, old_storage]:
        try:
            file_path.relative_to(folder)
            allowed = True
            break
        except ValueError:
            continue

    if not allowed:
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
