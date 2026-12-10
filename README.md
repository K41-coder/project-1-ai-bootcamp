# doci

## About the Project
doci is a Retrieval-Augmented Generation (RAG) chatbot that helps students interact with PDF study materials. Users can upload PDF documents and ask questions about their content.

## Features
- Upload PDF documents.
- Extract text from PDFs.
- Split documents into smaller chunks.
- Generate embeddings using Google Gemini.
- Store document embeddings in ChromaDB.
- Retrieve relevant document passages.
- Generate answers using Gemini.
- Interactive Streamlit interface.

## Technologies Used
- Python
- Streamlit
- LangChain
- Google Gemini API
- ChromaDB
- PyPDF

## How It Works
1. Upload a PDF document.
2. Extract its text.
3. Split the text into chunks.
4. Generate embeddings.
5. Store embeddings in ChromaDB.
6. Retrieve relevant chunks when a question is asked.
7. Use Gemini to generate an answer based on the retrieved context.

## Installation

Clone the repository:

```bash
git clone https://github.com/K41-coder/project-1-ai-bootcamp.git
cd project-1-ai-bootcamp
```

Create a virtual environment and install dependencies:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add your Gemini API key:

```env
GOOGLE_API_KEY=your_api_key_here
```

Run the chatbot:

```bash
streamlit run app.py
```

## Project Status
Core RAG functionality and PDF upload interface implemented.
