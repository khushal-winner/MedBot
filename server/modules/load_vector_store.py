import os
import time
from pathlib import Path
from dotenv import load_dotenv
from tqdm.auto import tqdm

from pinecone import Pinecone, ServerlessSpec
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from logger import logger

load_dotenv()

GOOGLE_API_KEY    = os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY  = os.getenv("PINECONE_API_KEY")
PINECONE_ENV      = os.getenv("PINECONE_ENVIRONMENT")
INDEX_NAME        = os.getenv("PINECONE_INDEX_NAME")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

UPLOAD_DIR = "./uploaded_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

pc = Pinecone(api_key=PINECONE_API_KEY)

spec = ServerlessSpec(cloud="aws", region=PINECONE_ENV)

existing_indexes = [i.name for i in pc.list_indexes()]

if INDEX_NAME not in existing_indexes:
    logger.info(f"Creating Pinecone index: {INDEX_NAME}")
    pc.create_index(
        name=INDEX_NAME,
        dimension=768,
        metric="dotproduct",
        spec=spec
    )

    while not pc.describe_index(INDEX_NAME).status["ready"]:
        logger.info("Waiting for index to be ready...")
        time.sleep(1)

index = pc.Index(INDEX_NAME)
logger.info(f"Connected to Pinecone index: {INDEX_NAME}")

def load_vector_store(uploaded_files):

    # Step 1: Embedding Model
    embed_model = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2",
        output_dimensionality=768
    )

    # Step 2: Save uploaded files locally
    file_paths = []

    for file in uploaded_files:
        save_path = Path(UPLOAD_DIR) / file.filename
        
        with open(save_path, "wb") as f:
            f.write(file.file.read())
        
        file_paths.append(str(save_path))
        logger.info(f"Saved file: {file.filename}")

    # Step 3: Load + Chunk each PDF
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    for file_path in file_paths:
        logger.info(f"Processing: {file_path}")

        loader = PyPDFLoader(file_path)
        documents = loader.load()

        chunks = splitter.split_documents(documents)
        logger.info(f"Total chunks created: {len(chunks)}")

        # Step 4: Extract text, metadata, IDs
        texts = [chunk.page_content for chunk in chunks]

        # Include the chunk text in metadata so it can be retrieved during querying
        metadatas = [
            {**chunk.metadata, "text": chunk.page_content, "source": str(chunk.metadata.get("source", file_path))}
            for chunk in chunks
        ]

        ids = [
            f"{Path(file_path).stem}-{i}"
            for i in range(len(chunks))
        ]

        # Step 5: Embed all chunks
        logger.info(f"Embedding {len(chunks)} chunks...")
        embeddings = embed_model.embed_documents(texts)

        # Step 6: Upsert to Pinecone
        logger.info("Upserting to Pinecone...")

        with tqdm(total=len(embeddings), desc="Upserting to Pinecone") as progress:
            # Zip = pair each id with its vector and metadata
            vectors = list(zip(ids, embeddings, metadatas))
            index.upsert(vectors=vectors)
            progress.update(len(embeddings))

        logger.info(f"Upload complete for: {file_path}")