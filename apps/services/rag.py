from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_qdrant import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from .embeddings import get_embeddings_client
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from ..core.config import settings
import os

# Optional: enable LangSmith tracing
if settings.LANGCHAIN_TRACING_V2 and settings.LANGCHAIN_API_KEY:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = settings.LANGCHAIN_ENDPOINT or ""
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT


# Use Gemini model
llm = ChatGoogleGenerativeAI(
    model=settings.GEMINI_MODEL,  # e.g., "gemini-1.5-flash" or "gemini-1.5-pro"
    temperature=0.2,
    google_api_key=settings.GOOGLE_API_KEY
)


# Qdrant retriever setup
def get_retriever(collection_name: str = "study_docs", k: int = 12, doc_id: int | None = None):
    client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    embeddings = get_embeddings_client()
    vectorstore = Qdrant(collection_name=collection_name, client=client, embeddings=embeddings)
    search_kwargs = {"k": k}
    
    if doc_id is not None:
        doc_filter = Filter(
            must=[
                FieldCondition(
                    key="doc_id",  
                    match=MatchValue(value=doc_id)
                )
            ]
        )
        search_kwargs["filter"] = doc_filter
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    
    return retriever


# Updated prompt with history
PROMPT_TMPL = """
You are a helpful assistant. Use the following information to answer the question.

Previous conversation:
{history}

Relevant document excerpts:
{context}

Question:
{question}

Respond concisely and include a "Sources" section listing document names and page numbers when relevant.
"""

prompt = PromptTemplate(
    template=PROMPT_TMPL,
    input_variables=["history", "context", "question"]
)


# Main answer function
def answer_query(question: str, doc_id: int | None = None, history: str = "") -> Dict[str, Any]:
    retriever = get_retriever(doc_id=doc_id)
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=True,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt}
    )

    # Pass history as part of prompt variables
    result = qa_chain.invoke({
        "question": question,
        "history": history
    })

    # Extract structured data
    answer = result.get("result", "")
    sources = []
    if result.get("source_documents"):
        sources = [
            {
                "doc": d.metadata.get("doc_name"),
                "page": d.metadata.get("page_no")
            }
            for d in result["source_documents"]
        ]

    return {
        "answer": answer,
        "sources": sources
    }
