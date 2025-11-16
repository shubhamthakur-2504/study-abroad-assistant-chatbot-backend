from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from .embeddings import get_embeddings_client
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain_classic.chains.llm import LLMChain
from langchain_classic.chains.combine_documents.stuff import StuffDocumentsChain
from langchain_classic.prompts import PromptTemplate
from ..core.config import settings
import os
import json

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
                    key="metadata.doc_id",  
                    match=MatchValue(value=doc_id)
                )
            ]
        )
        search_kwargs["filter"] = doc_filter
    retriever = vectorstore.as_retriever(search_kwargs=search_kwargs)
    
    return retriever


QA_PROMPT_TMPL = """
You are a helpful assistant. Use the following information to answer the question.

Previous conversation:
{chat_history}

Relevant document excerpts:
{context}

Question:
{question}

Generate an answer based *only* on the above Context and Previous conversation.
DO NOT generate an answer from your own knowledge.
If the answer is not found in the context, respond with "I didn't find the answer in provided pdf".
Respond concisely.

Answer:
"""

QA_PROMPT = PromptTemplate(
    template=QA_PROMPT_TMPL,
    input_variables=["chat_history", "context", "question"]
)

QA_PROMPT_TMPL_TITLE = """
You are a helpful assistant. Use the following information to answer the question.

Previous conversation:
{chat_history}

Relevant document excerpts:
{context}

Question:
{question}

First, generate a concise title for this conversation, prefixed with "Title:".
Then, on a new line, generate an answer based *only* on the context, prefixed with "Answer:".
If the answer is not found, respond with "I didn't find the answer in provided pdf".

Example:
Title: Degrees in Canada
Answer: Universities in Canada offer academic degrees, including Bachelor's Degrees...
"""
QA_PROMPT_TITLE = PromptTemplate(
    template=QA_PROMPT_TMPL_TITLE,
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
def answer_query(question: str, doc_id: int | None = None, history: str = "none", first_run: bool = True) -> Dict[str, Any]:
    
    retriever = get_retriever(doc_id=doc_id)
    
    # This chain will combine the retrieved documents
    correct_prompt = QA_PROMPT_TITLE if first_run else QA_PROMPT
    doc_chain = StuffDocumentsChain(
        llm_chain=LLMChain(llm=llm, prompt=correct_prompt),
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

    chat_history_list = []
    if history and history != "none":
        
        chat_history_list = [("Previous conversation", history)]

    result = qa_chain.invoke({
        "question": question,
        "chat_history": chat_history_list,
    })

    llm_output = result.get("answer", "")
    answer = "I didn't find the answer in provided pdf" # Default
    title = None

    if first_run:
       
        try:
            # Find the "Title:" part
            title_part = llm_output.split("Answer:")[0]
            if "Title:" in title_part:
                title = title_part.split("Title:")[1].strip()
            
            # Find the "Answer:" part
            if "Answer:" in llm_output:
                answer = llm_output.split("Answer:")[1].strip()
            else:
                answer = llm_output # Fallback if formatting fails
        except Exception:
            # If splitting fails, just use the whole output as the answer
            answer = llm_output
    else:
        # This was not the first run, so the entire output is the answer
        answer = llm_output

    sources = []
    if result.get("source_documents"):
        sources = [
            {
                "doc": d.metadata.get("doc_name"),
                "page": d.metadata.get("page_no")
            }
            for d in result["source_documents"]
        ]

    return_data = {
        "answer": answer,
        "sources": sources
    }
    
    # Add title only if it was generated
    if title:
        return_data["title"] = title

    return return_data