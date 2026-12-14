from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from dotenv import load_dotenv

load_dotenv()
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vectorstore = Chroma(
    collection_name="documents",
    persist_directory="chroma_db",
    embedding_function=embeddings
)


def retrieve_documents(question):
    try:
        results = vectorstore.similarity_search(
            question,
            k=4
        )

        if not results:
            return "No relevant information was found in the uploaded documents."

        context = []

        for doc in results:
            source = doc.metadata.get("source", "Unknown document")
            page = doc.metadata.get("page", "Unknown page")

            context.append(
                f"Source: {source}, Page: {page}\n"
                f"{doc.page_content}"
            )

        return "\n\n".join(context)

    except Exception as error:
        return f"Document retrieval failed: {error}"