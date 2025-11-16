from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from ..db.session import get_db
from ..models.document import Document
from ..models.user import User
from ..schemas.document import DocumentOut, DocumentCreate
from ..services.ingestion import ingest_pdf_background
from ..api.deps import get_current_user
from fastapi import Form
import json
import os


router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut)
async def upload_document(document: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db), current_user = Depends(get_current_user), background_tasks: BackgroundTasks = None):

    data = json.loads(document) 
    doc_model = DocumentCreate(**data)

    upload_dir = "./uploads"
    os.makedirs(upload_dir, exist_ok=True)
    out_path = os.path.join(upload_dir, file.filename)
    contents = await file.read()
    with open(out_path, "wb") as f:
        f.write(contents)

    doc = Document(name=doc_model.name, filename=file.filename, country=doc_model.country, uploader_id=current_user.id)
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # run ingestion in background
    background_tasks.add_task(ingest_pdf_background, out_path, {"name": doc_model.name, "country": doc_model.country, "doc_id": doc.id})

    return doc


@router.get("/", response_model=list[DocumentOut])
def list_docs(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    docs = db.query(Document).filter(Document.uploader_id == current_user.id).all()
    return docs

@router.get("/admin", response_model=list[DocumentOut])
def list_admin_docs(db: Session = Depends(get_db)):
    docs = (
    db.query(Document)
    .join(User, Document.uploader_id == User.id)
    .filter(User.is_admin == True)
    .all()
)
    return docs