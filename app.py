
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

st.set_page_config(page_title="PDF Chatbot", page_icon="📚")
st.title("📚 Document RAG Chatbot")
st.write("Upload a PDF and ask questions about it.")

DB_DIR = "chroma_db"

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vectorstore = Chroma(
    persist_directory=DB_DIR,
    embedding_function=embeddings,
    collection_name="documents"
)

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)

# PDF upload
uploaded_files = st.file_uploader(
    "Upload your PDF documents",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Process PDFs"):
    if uploaded_files:
        all_documents = []

        for uploaded_file in uploaded_files:
            reader = PdfReader(uploaded_file)

            for page_number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""

                if text.strip():
                    all_documents.append(
                        Document(
                            page_content=text,
                            metadata={
                                "source": uploaded_file.name,
                                "page": page_number
                            }
                        )
                    )

        if all_documents:
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=150
            )

            chunks = splitter.split_documents(all_documents)

            vectorstore.add_documents(chunks)

            st.success(
                f"Successfully processed {len(uploaded_files)} PDF(s)!"
            )
        else:
            st.warning("No readable text was found in the uploaded PDFs.")
    else:
        st.warning("Please upload at least one PDF.")

# Ask questions
question = st.chat_input("Ask a question about your PDFs")

if question:
    st.chat_message("user").write(question)

    with st.spinner("Searching your documents..."):
        docs = vectorstore.similarity_search(question, k=3)

        if not docs:
            answer = "No relevant information was found."
        else:
            context = "\n\n".join(
                doc.page_content for doc in docs
            )

            prompt = f"""
            Answer using only the following document context.
            If the answer is not available, say so.

            Context:
            {context}

            Question:
            {question}
            """

            response = llm.invoke(prompt)
            answer = response.content

    st.chat_message("assistant").write(answer)
