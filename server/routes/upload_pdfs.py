from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from typing import List
from modules.load_vector_store import load_vector_store
from logger import logger

router = APIRouter()

@router.post("/upload-pdfs")
async def upload_pdfs(files: List[UploadFile] = File(...)):
    """
    Receives PDF files → chunks → embeds → stores in Pinecone
    """
    try:
        logger.info(f"Received {len(files)} file(s) for upload")

        # This does everything: save → chunk → embed → upsert
        load_vector_store(files)

        logger.info("Documents added to vector store successfully")

        return JSONResponse(
            status_code=200,
            content={"message": "Files processed and vector store updated"}
        )

    except Exception as e:
        logger.exception(f"Error during PDF upload: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )