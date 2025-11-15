from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from .embeddings import get_embeddings_client
from langchain_core.prompts import PromptTemplate
# from langchain_classic.chains.retrieval_qa.base import RetrievalQA
from ..core.config import settings
import os
from langchain_classic.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain_classic.chains.llm import LLMChain
from langchain_classic.chains.combine_documents.stuff import StuffDocumentsChain
from langchain_classic.prompts import PromptTemplate
# Optional: enable LangSmith tracing
if settings.ENABLE_LANGCHAIN_TRACING:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    # os.environ["LANGCHAIN_ENDPOINT"] = settings.LANGCHAIN_ENDPOINT or ""
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT


# Use Gemini model
llm = ChatGoogleGenerativeAI(
    model=settings.GEMINI_MODEL,  
    temperature=0.2,
    google_api_key=settings.GEMINI_API_KEY
)


# Qdrant retriever setup
def get_retriever(collection_name: str = "study_docs", k: int = 12, doc_id: int | None = None):
    client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    embeddings = get_embeddings_client()
    vectorstore = QdrantVectorStore(collection_name=collection_name, client=client, embedding=embeddings)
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
    retriever = vectorstore.as_retriever(search_kwargs=search_kwargs)
    
    return retriever

# 1. Your prompt for the *final* answer (what you already have)
# This prompt expects the history, context, and the new question
QA_PROMPT_TMPL = """
You are a helpful assistant. Use the following information to answer the question.

Previous conversation:
{chat_history}

Relevant document excerpts:
{context}

Question:
{question}

Respond concisely and include a "Sources" section...
"""

QA_PROMPT = PromptTemplate(
    template=QA_PROMPT_TMPL,
    input_variables=["chat_history", "context", "question"]
)

# 2. A *new* prompt to condense the history and question
# This runs *before* retrieval
CONDENSE_QUESTION_PROMPT_TMPL = """
Given the following conversation and a follow up question, rephrase the 
follow up question to be a standalone question.

Chat History:
{chat_history}
Follow Up Input: {question}
Standalone question:"""

CONDENSE_QUESTION_PROMPT = PromptTemplate.from_template(CONDENSE_QUESTION_PROMPT_TMPL)

# 3. Your answer_query function (HEAVILY MODIFIED)
def answer_query(question: str, doc_id: int | None = None, history: str = "none") -> Dict[str, Any]:
    print("Answering query:", question)
    print("Using doc_id:", doc_id)
    print("With history:", history)
    
    retriever = get_retriever(doc_id=doc_id)
    
    # This chain will combine the retrieved documents
    doc_chain = StuffDocumentsChain(
        llm_chain=LLMChain(llm=llm, prompt=QA_PROMPT),
        document_variable_name="context" # This tells it to put docs in {context}
    )

    # This chain will create the standalone question
    question_generator_chain = LLMChain(llm=llm, prompt=CONDENSE_QUESTION_PROMPT)

    qa_chain = ConversationalRetrievalChain(
        retriever=retriever,
        combine_docs_chain=doc_chain,
        question_generator=question_generator_chain,
        return_source_documents=True,
    )

    # The input format is different!
    # It expects "question" and "chat_history"
    # "history" must be a list of (human, ai) tuples, but a string can work
    chat_history_list = []
    if history and history != "none":
        # A simple (but brittle) way to convert your string
        # A better way is to pass a proper list of tuples
        chat_history_list = [("Previous conversation", history)]

    result = qa_chain.invoke({
        "question": question,
        "chat_history": chat_history_list,
    })

    # The output key is "answer", not "result"
    answer = result.get("answer", "")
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