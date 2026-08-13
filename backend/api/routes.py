import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.config import get_provider
from backend.db.database import get_db, engine
from backend.db import models as db_models
from backend.extraction.pdf import extract_text
from backend.models.schemas import (
    DocType, ProcessedDocument, ProgressClaimCard, Tier1Card
)
from backend.pipeline.classify import classify_document
from backend.pipeline.summarise import summarise_document

db_models.Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/api")
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload", response_model=ProcessedDocument)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400, detail="Only PDF files are accepted.")

    doc_id = str(uuid.uuid4())
    pdf_path = UPLOAD_DIR / f"{doc_id}.pdf"
    pdf_path.write_bytes(await file.read())

    text = extract_text(pdf_path)
    provider = get_provider()
    classification = classify_document(text, provider)
    card = summarise_document(text, classification, provider)

    now = datetime.now(timezone.utc)
    record = db_models.Document(
        id=doc_id,
        filename=file.filename,
        doc_type=card.doc_type.value,
        processed_at=now,
        card_json=card.model_dump_json(),
    )
    db.add(record)
    db.commit()

    return ProcessedDocument(
        id=doc_id,
        filename=file.filename,
        processed_at=now.isoformat(),
        card=card,
    )


@router.get("/documents/{doc_id}", response_model=ProcessedDocument)
def get_document(doc_id: str, db: Session = Depends(get_db)):
    record = db.query(db_models.Document).filter(
        db_models.Document.id == doc_id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Document not found.")

    data = json.loads(record.card_json)
    if data.get("doc_type") == DocType.PROGRESS_CLAIM.value:
        card = ProgressClaimCard.model_validate(data)
    else:
        card = Tier1Card.model_validate(data)

    return ProcessedDocument(
        id=record.id,
        filename=record.filename,
        processed_at=record.processed_at.isoformat(),
        card=card,
    )
