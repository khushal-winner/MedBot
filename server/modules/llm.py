import os
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from logger import logger

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def get_llm_chain(retriever):
    """
    Builds and returns the full RAG chain using LCEL.
    retriever: object that fetches relevant chunks from Pinecone
    """

    #  Step 1: Define the LLM
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name="llama-3.3-70b-versatile"
    )

    #  Step 2: Define the Prompt Template
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template="""
You are MedBot, an AI-powered assistant trained to help users 
understand medical documents and health-related questions.

Your job is to provide clear, accurate and helpful responses 
based ONLY on the provided context.

Context:
{context}

User Question:
{question}

Instructions:
- Respond in a calm, factual and respectful tone
- Use simple language, avoid heavy medical jargon
- If the context does not contain relevant information, say:
  "I'm sorry, but I couldn't find relevant information in the 
   uploaded documents."
- Do NOT make up facts
- Do NOT give personal medical advice

Answer:
"""
    )

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    #  Step 3: Build LCEL chain (replaces deprecated RetrievalQA)
    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    logger.info("LLM chain built successfully")
    return chain