
from pathlib import Path
from pypdf import PdfReader
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

DOCUMENTS_DIR = Path("documents")
DB_DIR = "chroma_db"


def load_pdfs():
    documents = []

    for pdf_file in DOCUMENTS_DIR.glob("*.pdf"):
        print(f"Reading: {pdf_file.name}")

        reader = PdfReader(str(pdf_file))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_file.name,
                            "page": page_number
                        }
                    )
                )

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )
    return splitter.split_documents(documents)


if __name__ == "__main__":
    print("Starting document ingestion...")

    documents = load_pdfs()

    if not documents:
        print("No readable PDF text found.")
        raise SystemExit(1)

    chunks = split_documents(documents)
    print(f"Pages loaded: {len(documents)}")
    print(f"Chunks created: {len(chunks)}")

    print("Creating embeddings and saving to ChromaDB...")

    embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)
vectorstore = Chroma(
    collection_name="documents",
    persist_directory=DB_DIR,
    embedding_function=embeddings
)

import time

batch_size = 50

for start in range(0, len(chunks), batch_size):
    batch = chunks[start:start + batch_size]

    vectorstore.add_documents(batch)

    print(f"Saved {min(start + batch_size, len(chunks))}/{len(chunks)} chunks")

    if start + batch_size < len(chunks):
        time.sleep(65)

print("Documents successfully saved in ChromaDB!")