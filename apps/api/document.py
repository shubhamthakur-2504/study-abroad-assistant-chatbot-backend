from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from ..db.session import get_db
from ..models.document import Document
from ..schemas.document import DocumentOut, DocumentCreate
from ..services.ingestion import ingest_pdf_background
from ..api.deps import get_current_user
import os


router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut)
async def upload_document(document: DocumentCreate, file: UploadFile = File(...), db: Session = Depends(get_db), current_user = Depends(get_current_user), background_tasks: BackgroundTasks = None):
    
    upload_dir = "./uploads"
    os.makedirs(upload_dir, exist_ok=True)
    out_path = os.path.join(upload_dir, file.filename)
    contents = await file.read()
    with open(out_path, "wb") as f:
        f.write(contents)

    doc = Document(name=document.name, filename=file.filename, country=document.country, uploader_id=current_user.id)
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # run ingestion in background
    background_tasks.add_task(ingest_pdf_background, out_path, {"name": document.name, "country": document.country, "doc_id": doc.id})

    return doc


@router.get("/")
def list_docs(db: Session = Depends(get_db)):
    docs = db.query(Document).all()
    return docs