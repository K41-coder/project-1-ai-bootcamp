# 🎓 NEXORA — Connecting Campus to Solutions

**Your campus problems, one smart solution.**

NEXORA is an AI-powered campus problem-solving assistant designed to help students report campus issues, find lost belongings, track submitted reports, and access practical campus support through one simple interface.

Built as part of the **ASTU Excellence Club AI Bootcamp**, NEXORA combines an AI assistant with practical campus management features.

---

## 🚀 Features

### 🤖 AI Campus Assistant
- Answers campus-related questions.
- Guides students through reporting problems.
- Uses available tools to perform specific tasks.
- Maintains conversation context during a session.

### 📝 Campus Problem Reporting
- Submit reports for lost items, facility issues, service issues, and other problems.
- Automatically generates a unique reference number.
- Stores reports in a local SQLite database.

### 🔍 Report Tracking
- Check report details using a reference number.
- View the current report status.
- Supports statuses such as Submitted, In Progress, and Resolved.

### 🎒 Found Items
- Post items found around campus.
- Add descriptions, locations, and dates.
- Upload a photo or take one using the camera.
- Browse and search found-item listings.

### 📊 Admin Dashboard
- View submitted reports.
- See report statistics.
- Update report statuses.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| Google Gemini | AI model |
| LangChain | AI agent and tool integration |
| SQLite | Local database |
| Python-dotenv | Environment variable management |

---

## 📁 Project Structure

```text
NEXORA/
├── app.py
├── ingest.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
├── background.png
├── nexora_logo.png
├── documents/
└── chroma_db/
```

**Note:** Private files such as `.env`, local databases, virtual environments, and uploaded photos should not be committed to GitHub. The structure above shows files and folders used locally; some are intentionally excluded from the repository.

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/K41-coder/project-1-ai-bootcamp.git
```

### 2. Open the project folder

```bash
cd project-1-ai-bootcamp
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure your Gemini API key

Create a `.env` file in the project directory:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own API key. Never publish your actual API key.

### 6. Run NEXORA

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 🔐 Privacy and Limitations

- The current version stores reports locally using SQLite.
- Reports are not automatically sent to ASTU university staff.
- The Admin Dashboard is a demonstration feature and does not yet have authentication.
- The application is a bootcamp prototype and requires additional security and deployment work before real-world use.

---

## 🌟 Project Goal

NEXORA aims to make campus problem-solving more accessible by bringing AI assistance, campus reporting, lost-and-found listings, and report tracking into one platform.

**NEXORA — Connecting Campus to Solutions.**

---

## 👨‍💻 Developed for

**ASTU Excellence Club — AI Bootcamp**