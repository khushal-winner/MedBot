import os
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pinecone import Pinecone
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from typing import List
from dotenv import load_dotenv

from modules.llm import get_llm_chain
from modules.query_handler import query_chain
from logger import logger

load_dotenv()

router = APIRouter()

# Request body model
class QuestionRequest(BaseModel):
    question: str

@router.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    Receives question → searches Pinecone → returns LLM answer
    """
    try:
        logger.info(f"User query: {request.question}")

        # Step 1: Connect to Pinecone 
        pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
        index = pc.Index(os.environ.get("PINECONE_INDEX_NAME"))

        # Step 2: Embed the question 
        embed_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-2",
            output_dimensionality=768
        )
        embedded_query = embed_model.embed_query(request.question)

        # Step 3: Search Pinecone 
        results = index.query(
            vector=embedded_query,
            top_k=3,                  
            include_metadata=True    
        )

        # Step 4: Convert matches to Document objects 
        docs = [
            Document(
                page_content=match["metadata"].get("text", ""),
                metadata=match["metadata"]
            )
            for match in results["matches"]
        ]

        # Step 5: Build a simple retriever 
        class SimpleRetriever(BaseRetriever):
            docs: List[Document]

            class Config:
                arbitrary_types_allowed = True

            def _get_relevant_documents(self, query: str) -> List[Document]:
                return self.docs

            async def _aget_relevant_documents(self, query: str) -> List[Document]:
                return self.docs

        retriever = SimpleRetriever(docs=docs)

        # Step 6: Build chain + get answer 
        chain = get_llm_chain(retriever)
        answer = query_chain(chain, request.question)

        logger.info("Query answered successfully")

        return JSONResponse(
            status_code=200,
            content={
                "response": answer,
                "sources": [
                    doc.metadata.get("source", "")
                    for doc in docs
                ]
            }
        )

    except Exception as e:
        logger.exception(f"Error processing question: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )