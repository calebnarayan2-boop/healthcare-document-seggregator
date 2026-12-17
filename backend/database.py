
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "documents.db"

def connect():
    return sqlite3.connect(DB_PATH)

def create_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            category TEXT,
            file_path TEXT,
            extracted_text TEXT,
            upload_date TEXT
        )
    """)

    conn.commit()
    conn.close()

def add_document(filename, category, file_path, extracted_text):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents
        (filename, category, file_path, extracted_text, upload_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        filename,
        category,
        file_path,
        extracted_text,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

def get_documents():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM documents")
    documents = cursor.fetchall()

    conn.close()
    return documents
def get_document_by_id(doc_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM documents WHERE id = ?",
        (doc_id,)
    )

    document = cursor.fetchone()
    conn.close()

    return document


def delete_document(doc_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM documents WHERE id = ?",
        (doc_id,)
    )

    conn.commit()
    conn.close()