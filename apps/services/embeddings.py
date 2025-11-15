from langchain_google_genai import GoogleGenerativeAIEmbeddings
from ..core.config import settings
def get_embeddings_client():
    if settings.GEMINI_API_KEY:
        return GoogleGenerativeAIEmbeddings(model="models/text-embedding-004", google_api_key=settings.GEMINI_API_KEY)
    else:
        raise RuntimeError("No embedding provider configured")
