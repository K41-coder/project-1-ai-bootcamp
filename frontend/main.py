# 1. Imports
import streamlit as st
import sqlite3
import base64
from pathlib import Path
from dotenv import load_dotenv

from backend.database import (
    REPORT_DB,
    initialize_database,
    save_item_photo,
    save_found_item,
    save_campus_report,
)

from backend.agent import run_agent

# 2. Load environment variables
load_dotenv()

# 3. Initialize the database once
initialize_database()

# 4. Continue with your app code
# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="NEXORA | Campus Assistant",
    page_icon="🎓",
    layout="wide"
)
def go_back():
    st.session_state["nav_page"] = "Home"
REPORT_DB = "nexora_reports.db"



# ==================================================
# SAVE FOUND ITEM PHOTO
# ==================================================

def save_item_photo(photo):

    if photo is None:
        return None

    upload_dir = Path("item_photos")
    upload_dir.mkdir(exist_ok=True)

import streamlit as st
import sqlite3
import uuid
import base64

from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

from langchain_core.tools import tool
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="NEXORA | Campus Assistant",
    page_icon="🎓",
    layout="wide"
)
def go_back():
    st.session_state["nav_page"] = "Home"
REPORT_DB = "nexora_reports.db"


# ==================================================
# 2. DATABASE
# ==================================================

def initialize_database():

    with sqlite3.connect(REPORT_DB) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS found_items (
                id TEXT PRIMARY KEY,
                item_name TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                found_at TEXT NOT NULL,
                posted_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        # Add image_path to existing databases safely
        columns = [
            row[1] for row in conn.execute(
                "PRAGMA table_info(found_items)"
            ).fetchall()
        ]

        if "image_path" not in columns:
            conn.execute(
                "ALTER TABLE found_items ADD COLUMN image_path TEXT"
            )


initialize_database()


# ==================================================
# SAVE FOUND ITEM PHOTO
# ==================================================

def save_item_photo(photo):

    if photo is None:
        return None

    upload_dir = Path("item_photos")
    upload_dir.mkdir(exist_ok=True)

    extension = Path(photo.name).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValueError("Please upload a JPG, PNG, or WEBP image.")

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = upload_dir / filename

    image_path.write_bytes(photo.getvalue())

    return str(image_path)
def save_found_item(
    item_name: str,
    description: str,
    location: str,
    found_at: str,
    image_path=None
) -> str:

    if not item_name.strip():
        raise ValueError("Please enter the item name.")
    if not description.strip():
        raise ValueError("Please describe the item.")
    if not location.strip():
        raise ValueError("Please enter where it was found.")
    if not found_at.strip():
        raise ValueError("Please enter when it was found.")

    item_id = "FOUND-" + uuid.uuid4().hex[:8].upper()
    posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(REPORT_DB) as conn:
        conn.execute(
            """
            INSERT INTO found_items
            (id, item_name, description, location,
             found_at, posted_at, status, image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item_id,
                item_name.strip(),
                description.strip(),
                location.strip(),
                found_at.strip(),
                posted_at,
                "Available",
                image_path
            )
        )

    return item_id




# ==================================================
# 3. NEXORA THEME — ELECTRIC MIDNIGHT
# ==================================================

def set_background(image_path="assets/background.png"):

    path = Path(image_path)

    background_style = "#10182B"

    if path.exists():
        encoded = base64.b64encode(
            path.read_bytes()
        ).decode()

        background_style = f"""
            background-image:
                linear-gradient(
                    rgba(8, 18, 38, 0.88),
                    rgba(8, 18, 38, 0.88)
                ),
                url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        """

    st.markdown(
        f"""
        <style>

        /* Main background */
        .stApp {{
            {background_style}
            color: #E8EDF5;
        }}

        /* Main content spacing */
        .block-container {{
            max-width: 1150px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background: rgba(8, 11, 18, 0.97);
            border-right: 1px solid #527FA8;
        }}

        [data-testid="stSidebar"] * {{
            color: #E8EDF5;
        }}

        /* Headings */
        h1, h2, h3, h4 {{
            color: #F2F5FA !important;
        }}

        /* General text */
        p, label, .stMarkdown {{
            color: #D5DFEA;
        }}
               /* FORCE VISIBLE CARD BORDERS */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border: 2px solid #48B9C9 !important;
            border-radius: 14px !important;
            outline: 1px solid #527FA8 !important;
            outline-offset: 2px !important;
            background-color: #202F49 !important;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] > div {{
            border: 2px solid #48B9C9 !important;
            border-radius: 14px !important;
        }}

        /* EXPANDER BORDERS */
        [data-testid="stExpander"] {{
            border: 2px solid #F0B85A !important;
            border-radius: 14px !important;
        }}

        /* INPUT BORDERS */
        .stTextInput input,
        .stTextArea textarea {{
            border: 2px solid #48B9C9 !important;
        }}

        /* DIVIDER COLOR */
        hr {{
            border-top: 1px solid #527FA8 !important;
        }}

        /* Buttons */
        .stButton > button,
        .stFormSubmitButton > button {{
            background: #527FA8;
            color: #FFFFFF;
            border: 1px solid #648FB5;
            border-radius: 12px;
            font-weight: 600;
            transition: all 0.2s ease;
        }}

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {{
            background: #48B9C9;
            color: #08131D;
            border: 1px solid #48B9C9;
        }}

        /* Input fields */
        .stTextInput input,
        .stTextArea textarea {{
            background: #202F49;
            color: #FFFFFF;
            border: 1px solid #648FB5;
            border-radius: 10px;
        }}

        /* Select boxes */
        .stSelectbox div[data-baseweb="select"] {{
            background: #202F49;
            border-radius: 10px;
        }}

        /* Focused inputs */
        .stTextInput input:focus,
        .stTextArea textarea:focus {{
            border-color: #48B9C9;
            box-shadow: 0 0 0 1px #48B9C9;
        }}

        /* Dividers */
        hr {{
            border-color: #527FA8;
            opacity: 0.65;
        }}

        /* Alerts */
        [data-testid="stAlert"] {{
            border-radius: 12px;
            border: 1px solid #527FA8;
        }}

        /* Links */
        a {{
            color: #48B9C9 !important;
        }}

        /* Scrollbar */
        ::-webkit-scrollbar {{
            width: 8px;
        }}

        ::-webkit-scrollbar-thumb {{
            background: #527FA8;
            border-radius: 10px;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )


set_background("assets/background.png")


# ==================================================
# 4. AI MODEL
# ==================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)
# ==================================================
# DOCUMENT RETRIEVAL — RAG
# ==================================================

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
# ==================================================
# 5. AGENT TOOLS
# ==================================================




def save_campus_report(category: str, description: str, location: str) -> str:
    """Save a report and return its generated reference number."""
    allowed_categories = ["Lost item", "Facility issue", "Service issue", "Other"]

    if category not in allowed_categories:
        raise ValueError("Please choose a valid report category.")
    if not description.strip():
        raise ValueError("Please describe the problem.")
    if not location.strip():
        raise ValueError("Please enter where it happened.")

    report_id = "NEX-" + uuid.uuid4().hex[:8].upper()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(REPORT_DB) as conn:
        conn.execute(
            """
            INSERT INTO reports
            (id, category, description, location, created_at, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (report_id, category, description.strip(), location.strip(),
             created_at, "Submitted")
        )

    return report_id


@tool
def create_campus_report(
    category: str,
    description: str,
    location: str,
    confirmed: bool = False
) -> str:
    """
    Create and save a campus problem report.
    Use only after the student has clearly confirmed submission.
    Categories: Lost item, Facility issue, Service issue, Other.
    """

    if not confirmed:
        return (
            "NOT SUBMITTED: The student has not confirmed yet. "
            "Show them the report details and ask for confirmation."
        )

    try:
        report_id = save_campus_report(category, description, location)
    except ValueError as error:
        return str(error)

    return (
        f"SUCCESS: Report saved successfully. "
        f"Reference number: {report_id}. "
        f"Category: {category}. Status: Submitted. "
        f"The report is saved locally in NEXORA. "
        f"It has not been sent to university staff."
    )


@tool
def search_found_items(query: str) -> str:
    """
    Search campus found-item listings by item name, description, or location.
    Use this when a student is looking for something that may have been found.
    """

    query = query.strip()

    if not query:
        return "Please describe the item you are looking for."

    search_term = f"%{query}%"

    with sqlite3.connect(REPORT_DB) as conn:
        results = conn.execute(
            """
            SELECT id, item_name, description, location,
                   found_at, status
            FROM found_items
            WHERE item_name LIKE ?
               OR description LIKE ?
               OR location LIKE ?
            ORDER BY posted_at DESC
            LIMIT 10
            """,
            (search_term, search_term, search_term)
        ).fetchall()

    if not results:
        return "No matching found items were listed in the database."

    matches = []

    for item in results:
        matches.append(
            f"Reference: {item[0]}\n"
            f"Item: {item[1]}\n"
            f"Description: {item[2]}\n"
            f"Found at: {item[3]}\n"
            f"When: {item[4]}\n"
            f"Status: {item[5]}"
        )

    return "\n\n".join(matches)

@tool
def track_campus_report(reference_number: str) -> str:
    """
    Find a submitted campus report using its reference number.
    Use this when a student wants to check report progress.
    """

    reference_number = reference_number.strip().upper()

    with sqlite3.connect(REPORT_DB) as conn:

        report = conn.execute(
            """
            SELECT id, category, description,
                   location, created_at, status
            FROM reports
            WHERE id = ?
            """,
            (reference_number,)
        ).fetchone()

    if not report:
        return (
            "No report was found with that reference number. "
            "Please check the number and try again."
        )

    return (
        f"Report found.\n"
        f"Reference: {report[0]}\n"
        f"Category: {report[1]}\n"
        f"Description: {report[2]}\n"
        f"Location: {report[3]}\n"
        f"Date: {report[4]}\n"
        f"Current status: {report[5]}"
    )


@tool
def get_recent_campus_reports(limit: int = 5) -> str:
    """
    Retrieve recent campus reports from the persistent database.
    Use this when an administrator asks for a summary of recent reports.
    """

    limit = max(1, min(limit, 10))

    with sqlite3.connect(REPORT_DB) as conn:
        results = conn.execute(
            """
            SELECT id, category, description, location,
                   status, created_at
            FROM reports
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    if not results:
        return "There are no campus reports saved yet."

    reports = []

    for report in results:
        reports.append(
            f"Reference: {report[0]}\n"
            f"Category: {report[1]}\n"
            f"Description: {report[2]}\n"
            f"Location: {report[3]}\n"
            f"Status: {report[4]}\n"
            f"Created: {report[5]}"
        )

    return "\n\n".join(reports)


TOOLS = [
    create_campus_report,
    track_campus_report,
    search_found_items
   
]

TOOL_MAP = {
    item.name: item for item in TOOLS
}

agent_model = llm.bind_tools(TOOLS)



# ==================================================
# 6. AGENT PERSONALITY AND INSTRUCTIONS
# ==================================================

NEX = """
You are NEXORA, a helpful AI-powered student assistant.

Your purpose is to help students with academic questions
and everyday campus problems.

ACADEMIC ASSISTANCE:

1. Help students understand subjects and solve assignment questions.
2. Explain concepts clearly, step by step, at the student's level.
3. Use information retrieved from uploaded documents when relevant.
4. When answering from uploaded documents, prioritize their content.
5. If the documents do not contain the requested information,
   be honest and explain that the answer is not covered.
6. You may also answer using general knowledge when appropriate.
7. Do not claim that information came from a document unless
   that document was actually retrieved.

CAMPUS ASSISTANCE:

1. Help students report campus problems.
2. Guide students toward practical next steps.
3. Help students track previously submitted reports.
4. Search items reported as found on campus.
5. Answer general campus-related questions.
6. Do not invent ASTU contacts, offices, or procedures.
7. Do not claim a report was sent to university staff.

AVAILABLE TOOLS:

- create_campus_report:
  Saves a campus report in the database.

- track_campus_report:
  Finds a report using its reference number.

- search_found_items:
  Searches found-item listings by item name, description, or location.

- get_recent_campus_reports:
  Retrieves recent campus reports for administrators only.
  Never reveal report details to ordinary students.

REPORTING RULES:

When a student describes a problem:
1. Understand the problem.
2. Identify its category.
3. Collect a clear description and location.
4. Summarize the details and ask for confirmation.
5. Only create the report after clear confirmation.
6. Give the student the reference number returned by the tool.

TRACKING RULES:

- Ask for the reference number if it is missing.
- Use track_campus_report to check the database.
- Never invent a report or its status.

GENERAL RULES:

- Do not reject academic questions because they are unrelated to campus services.
- Use available tools when needed.
- Never invent tool results or university procedures.
- Keep responses friendly, natural, and concise.
- Remember the conversation context.
- Ask one useful follow-up question at a time.

AGENT PLANNING:

- For multi-step tasks, briefly explain your plan.
- Use tools when needed and check their results.
- Do not claim a task is complete until confirmed.

APPROVAL RULES:

- Get confirmation before creating a campus report.
- Searching and tracking existing records do not require confirmation.
"""

# ==================================================
# 7. AGENT EXECUTION
# ==================================================

def get_response_content(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        parts = []

        for item in content:

            if isinstance(item, dict):
                if item.get("type") == "text":
                    parts.append(item.get("text", ""))

            elif isinstance(item, str):
                parts.append(item)

        return "\n".join(parts)

    return str(content)


def run_agent(user_message):

    messages = st.session_state.agent_messages

    # Retrieve relevant information from ChromaDB
    document_context = retrieve_documents(user_message)

    # Add the question and retrieved context to the conversation
    enhanced_message = f"""
Student question:
{user_message}

Relevant information retrieved from NEXORA documents:
{document_context}

Use the retrieved information when relevant.
If it does not answer the question, say so clearly.
You may also use general knowledge, but do not pretend
it came from the uploaded documents.
"""

    messages.append(
        HumanMessage(content=enhanced_message)
    )

    final_answer = (
        "I couldn't complete that request. Please try again."
    )

    for step in range(6):

        response = agent_model.invoke(
            [SystemMessage(content=NEX)] + messages
        )

        messages.append(response)

        if not response.tool_calls:

            final_answer = get_response_content(
                response.content
            )

            break

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            st.session_state.agent_trace.append({
                "tool": tool_name,
                "arguments": str(tool_args),
                "status": "Running"
            })

            selected_tool = TOOL_MAP.get(tool_name)

            if selected_tool:

                try:
                    result = selected_tool.invoke(tool_args)

                except Exception as error:
                    result = (
                        f"An error occurred while using the tool: {error}"
                    )

            else:
                result = "The requested tool is unavailable."

            st.session_state.agent_trace[-1]["status"] = "Completed"
            st.session_state.agent_trace[-1]["result"] = str(result)

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )

    st.session_state.agent_messages = messages

    return final_answer

# ==================================================
# 8. SESSION MEMORY
# ==================================================

if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []

if "chat_display" not in st.session_state:
    st.session_state.chat_display = []
if "agent_trace" not in st.session_state:
    st.session_state.agent_trace = []

# ==================================================
# 9. SIDEBAR
# ==================================================

def go_to_page(page_name):
    st.session_state.nav_page = page_name


def start_report():
    st.session_state.nav_page = "Submit a Report"


if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Home"


with st.sidebar:

   if Path("assets/nexora_logo.png").exists():
    st.image("assets/nexora_logo.png", width=150)

    st.title("NEXORA")
    st.caption("Your campus problem-solving assistant")

    page = st.radio(
        "Navigation",
        [
            "Home",
            "Submit a Report",
            "Found Items",
            "AI Assistant",
            "Track a Report",
            "Admin Dashboard"
        ],
        key="nav_page",
        label_visibility="collapsed"
    )

    st.divider()

    st.button(
        "＋ New Conversation",
        use_container_width=True,
        on_click=lambda: go_to_page("AI Assistant")
    )
# ==================================================
# 10. HOME PAGE
# ==================================================



if page == "Home":

    st.title("Welcome to NEXORA 👋")

    st.markdown(
        "### Your campus problems, one smart solution."
    )

    st.write(
        "NEXORA helps you report campus problems, "
        "find practical next steps, and track your reports."
    )

    st.divider()

    # MAIN ACTION CARDS

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 📝 Report a Problem")

        st.write(
            "Report lost belongings, broken facilities, "
            "or campus service issues."
        )

        st.button(
            "Start a Report",
            use_container_width=True,
            on_click=start_report
        )

    with col2:

        st.markdown("### 🔍 Track a Report")

        st.write(
            "Check the current status of a report "
            "using its reference number."
        )

        st.button(
            "Track My Report",
            use_container_width=True,
            on_click=go_to_page,
            args=("Track a Report",)
        )

    st.divider()

    st.markdown("### 🎒 Found something on campus?")
    st.write("Post an item you found or browse the list to help belongings get back to their owners.")
    st.button(
        "Open Found Items",
        use_container_width=True,
        on_click=go_to_page,
        args=("Found Items",)
    )

    st.divider()

    # FEATURES

    st.markdown("### What can NEXORA help with?")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 🔎 Lost items")
        st.write("Report missing personal belongings.")

    with col2:
        st.markdown("#### 🛠️ Facility issues")
        st.write("Report broken equipment or facilities.")

    with col3:
        st.markdown("#### 🏫 Campus services")
        st.write("Get guidance about campus problems.")

    st.divider()

    # FOOTER

    st.markdown(
        "<div style='text-align:center; padding:15px;'>"
        "<h4>NEXORA 🎓</h4>"
        "<p>Your campus problem-solving assistant.</p>"
        "</div>",
        unsafe_allow_html=True
    )
# ==================================================
# 11. SUBMIT A REPORT
# ==================================================

elif page == "Submit a Report":
    st.button("← Back to Home", on_click=go_back)
    st.title("📝 Submit a Campus Report")
    st.write(
        "Fill in the details below. When you submit, NEXORA will "
        "save your report and immediately give you a reference number."
    )

    with st.form("campus_report_form", clear_on_submit=True):
        category = st.selectbox(
            "What type of problem is it?",
            ["Lost item", "Facility issue", "Service issue", "Other"]
        )

        description = st.text_area(
            "Describe the problem",
            placeholder="Explain what happened...",
            height=130
        )

        location = st.text_input(
            "Where did it happen?",
            placeholder="e.g. ASTU library"
        )

        submitted = st.form_submit_button(
            "Submit Report",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not description.strip() or not location.strip():
            st.error("Please complete both the problem description and location.")
        else:
            try:
                reference_number = save_campus_report(
                    category, description, location
                )
                st.success("Your report was submitted successfully!")
                st.markdown("### Your report reference number")
                st.code(reference_number, language=None)
                st.info(
                    "Status: Submitted. Keep this reference number to track "
                    "your report. This report is stored locally in this demo "
                    "and has not been sent to university staff."
                )
            except Exception as error:
                st.error(f"Sorry, your report could not be saved: {error}")

# ==================================================
# 12. FOUND ITEMS
# ==================================================

elif page == "Found Items":
    st.button("← Back to Home", on_click=go_back)
    st.title("🎒 Campus Found Items")
    st.write(
        "Browse items reported as found on campus, or post an item "
        "you found so its owner has a chance to locate it."
    )

    with st.expander("＋ Post an item you found", expanded=True):

        with st.form("found_item_form", clear_on_submit=True):

            item_name = st.text_input(
                "Item name",
                placeholder="e.g. Black water bottle"
            )

            item_description = st.text_area(
                "Description",
                placeholder="Add helpful identifying details. Avoid posting private information.",
                height=100
            )

            found_location = st.text_input(
                "Where did you find it?",
                placeholder="e.g. ASTU library, near the study area"
            )

            found_date = st.text_input(
                "When did you find it?",
                placeholder="e.g. December 8, afternoon"
            )

            item_photo = st.file_uploader(
                "Upload a photo of the item",
                type=["jpg", "jpeg", "png", "webp"]
            )

            camera_photo = st.camera_input(
                "Or take a photo"
            )

            item_submitted = st.form_submit_button(
                "Post Found Item",
                type="primary",
                use_container_width=True
            )

        if item_submitted:

            if not all([
                item_name.strip(),
                item_description.strip(),
                found_location.strip(),
                found_date.strip()
            ]):
                st.error("Please complete all fields before posting.")

            else:
                try:
                    selected_photo = (
                        camera_photo
                        if camera_photo is not None
                        else item_photo
                    )

                    photo_path = (
                        save_item_photo(selected_photo)
                        if selected_photo is not None
                        else None
                    )

                    item_reference = save_found_item(
                        item_name,
                        item_description,
                        found_location,
                        found_date,
                        photo_path
                    )

                    st.success("Your found-item post has been added!")
                    st.markdown("**Post reference number**")
                    st.code(item_reference, language=None)

                    st.info(
                        "This post is stored in this local demo database. "
                        "It is not automatically sent to ASTU staff."
                    )

                except Exception as error:
                    st.error(f"Could not save the item: {error}")

    st.divider()
    st.subheader("Items reported as found")

    with sqlite3.connect(REPORT_DB) as conn:
        found_items = conn.execute(
            """
            SELECT id, item_name, description, location,
                   found_at, posted_at, status, image_path
            FROM found_items
            ORDER BY posted_at DESC
            """
        ).fetchall()
    if not found_items:
        st.info(
            "No items have been posted yet. "
            "If you found something, you can add the first listing above."
        )

    else:
        for item in found_items:

            with st.container(border=True):

                title_col, status_col = st.columns([4, 1])

                with title_col:
                    st.markdown(f"### {item[1]}")

                with status_col:
                    st.caption(item[6])

                st.write(item[2])
                st.caption(
                    f"**Found at:** {item[3]}  ·  **When:** {item[4]}"
                )

                if item[7] and Path(item[7]).exists():
                    st.image(item[7], width=250)

                st.caption(f"Post reference: {item[0]}")

    st.caption(
        "For safety, don't publish phone numbers, passwords, student IDs, "
        "or other private information here. If an item may be yours, use "
        "the post reference when asking an appropriate campus office or "
        "trusted staff member for help."
    )

# ==================================================
# 13. AI ASSISTANT
# ==================================================
elif page == "AI Assistant":
    st.button("← Back to Home", on_click=go_back)
    st.title("🤖 NEXORA AI Assistant")
    st.write("Your campus problems, one smart solution.")

    # Display previous chat messages
    for message in st.session_state.chat_display:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    user_input = st.chat_input("Ask NEXORA for campus help...")

    if user_input:
        # Show the student's message
        st.session_state.chat_display.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        # Get response from the agent
        with st.chat_message("assistant"):
            with st.spinner("NEXORA is thinking..."):
                answer = run_agent(user_input)

            st.markdown(answer)

        # Save assistant response
        st.session_state.chat_display.append({
            "role": "assistant",
            "content": answer
        })

    # Agent activity / tool trace
    with st.expander("🔍 NEXORA Agent Activity"):
        if st.session_state.agent_trace:
            for activity in st.session_state.agent_trace:
                st.write("Tool:", activity["tool"])
                st.write("Status:", activity["status"])
                st.write("Arguments:", activity["arguments"])

                if "result" in activity:
                    st.write("Result:", activity["result"])

                st.divider()
        else:
            st.caption("No tool activity yet.")
# ==================================================
# 14. TRACK A REPORT PAGE
# ==================================================

elif page == "Track a Report":
    st.button("← Back to Home", on_click=go_back)
    st.title("🔍 Track Your Report")

    st.write(
        "Enter the reference number you received "
        "when your report was submitted."
    )

    reference = st.text_input(
        "Report reference number",
        placeholder="Example: A1B2C3D4"
    )

    if st.button(
        "Check Report",
        type="primary"
    ):

        if reference.strip():

            with sqlite3.connect(REPORT_DB) as conn:

                report = conn.execute(
                    """
                    SELECT id, category, description,
                           location, created_at, status
                    FROM reports
                    WHERE id = ?
                    """,
                    (reference.strip().upper(),)
                ).fetchone()

            if report:

                st.success("Report found!")

                st.markdown(f"### {report[1]}")

                st.write("**Reference:**", report[0])
                st.write("**Description:**", report[2])
                st.write("**Location:**", report[3])
                st.write("**Submitted:**", report[4])

                st.info(
                    f"Current status: {report[5]}"
                )

            else:
                st.error(
                    "No report found. Check your reference number."
                )

        else:
            st.warning("Please enter a reference number.")


# ==================================================
# 15. ADMIN DASHBOARD
# ==================================================

elif page == "Admin Dashboard":
    st.button("← Back to Home", on_click=go_back)
    st.title("📊 NEXORA Admin Dashboard")

    st.caption(
        "Local demonstration dashboard. "
        "This page is not protected by admin authentication."
    )

    with sqlite3.connect(REPORT_DB) as conn:

        reports = conn.execute(
            """
            SELECT id, category, description,
                   location, created_at, status
            FROM reports
            ORDER BY created_at DESC
            """
        ).fetchall()

    total = len(reports)

    submitted = sum(
        1 for report in reports
        if report[5] == "Submitted"
    )

    in_progress = sum(
        1 for report in reports
        if report[5] == "In Progress"
    )

    resolved = sum(
        1 for report in reports
        if report[5] == "Resolved"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reports", total)
    col2.metric("Submitted", submitted)
    col3.metric("In Progress", in_progress)
    col4.metric("Resolved", resolved)

    st.divider()

    st.subheader("Submitted Reports")

    if reports:

        for report in reports:

            (
                report_id,
                category,
                description,
                location,
                created_at,
                status
            ) = report

            with st.expander(
                f"{category} | {report_id} | {status}"
            ):

                st.write("**Description:**", description)
                st.write("**Location:**", location)
                st.write("**Date:**", created_at)

                new_status = st.selectbox(
                    "Update report status",
                    [
                        "Submitted",
                        "In Progress",
                        "Resolved"
                    ],
                    index=[
                        "Submitted",
                        "In Progress",
                        "Resolved"
                    ].index(status),
                    key=f"status_{report_id}"
                )

                if st.button(
                    "Save Status",
                    key=f"save_{report_id}"
                ):

                    with sqlite3.connect(REPORT_DB) as conn:

                        conn.execute(
                            """
                            UPDATE reports
                            SET status = ?
                            WHERE id = ?
                            """,
                            (new_status, report_id)
                        )

                    st.success("Report status updated!")
                    st.rerun()

    else:

        st.info("No reports have been submitted yet.")

 
def save_item_photo(photo):
    if photo is None:
        return None

    upload_dir = Path("item_photos")
    upload_dir.mkdir(exist_ok=True)

    extension = Path(photo.name).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValueError("Please upload a JPG, PNG, or WEBP image.")

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = upload_dir / filename

    image_path.write_bytes(photo.getvalue())

    return str(image_path)



