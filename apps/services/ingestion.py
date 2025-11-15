from typing import List
import fitz  # PyMuPDF
from ..core.config import settings
from ..services.embeddings import get_embeddings_client
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client.models import VectorParams, Distance
import os


# Splitting config
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def extract_text_by_page(pdf_path: str):
    """Extracts text from each page of the PDF."""
    doc = fitz.open(pdf_path)
    for i in range(len(doc)):
        yield i + 1, doc[i].get_text("text")  # 'text' ensures structured extraction


def ingest_pdf_background(pdf_path: str, meta: dict):
    """
    Background task entrypoint:
    1. Extracts text from each PDF page
    2. Splits text into semantic chunks
    3. Embeds and uploads to Qdrant
    """
    embeddings = get_embeddings_client()
    VECTOR_SIZE = embeddings.embed_query("test").__len__()
    docs = []

    # Initialize LangChain text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", "!", "?", " ", ""]
    )

    # Extract and split
    for page_no, text in extract_text_by_page(pdf_path):
        if not text.strip():
            continue  # skip blank pages
        chunks = text_splitter.split_text(text)
        for chunk in chunks:
            docs.append({
                "text": chunk,
                "metadata": {
                    "doc_name": meta.get("name"),
                    "page_no": page_no,
                    "country": meta.get("country"),
                    "doc_id": meta.get("doc_id")
                }
            })

    # Prepare data for vector store
    texts = [d["text"] for d in docs]
    metadatas = [d["metadata"] for d in docs]

    client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    # Create or append to vector DB collection

    if not client.collection_exists("study_docs"):
        client.create_collection(
            collection_name="study_docs",
            vectors_config=VectorParams(
                size=VECTOR_SIZE,   
                distance=Distance.COSINE,
            ),
        )

    # Initialize vector store
    vector_store = QdrantVectorStore(
        embedding=embeddings,
        collection_name="study_docs",
        client=client
    )

    vector_store.add_texts(texts=texts, metadatas=metadatas)

    # delete the file after ingestion
    os.remove(pdf_path)
    return True
