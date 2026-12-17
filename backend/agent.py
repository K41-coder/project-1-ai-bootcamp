import sqlite3
import streamlit as st # pyright: ignore[reportMissingImports]

from langchain_core.tools import tool # pyright: ignore[reportMissingImports]
from langchain_core.messages import ( # pyright: ignore[reportMissingImports]
    SystemMessage,
    HumanMessage,
    ToolMessage
)
from langchain_google_genai import ChatGoogleGenerativeAI # pyright: ignore[reportMissingImports]

from .database import REPORT_DB, save_campus_report
from .rag import retrieve_documents


# ==========================================
# GEMINI MODEL
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# ==========================================
# AGENT TOOLS
# ==========================================

@tool
def create_campus_report(
    category: str,
    description: str,
    location: str,
    confirmed: bool = False
) -> str:
    """Create a campus report after the student confirms submission."""

    if not confirmed:
        return (
            "NOT SUBMITTED: The student has not confirmed yet. "
            "Show the report details and ask for confirmation."
        )

    try:
        report_id = save_campus_report(
            category,
            description,
            location
        )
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
    """Search found-item listings by name, description, or location."""

    query = query.strip()

    if not query:
        return "Please describe the item you are looking for."

    search_term = f"%{query}%"

    with sqlite3.connect(REPORT_DB) as conn:
        results = conn.execute("""
            SELECT id, item_name, description, location,
                   found_at, status
            FROM found_items
            WHERE item_name LIKE ?
               OR description LIKE ?
               OR location LIKE ?
            ORDER BY posted_at DESC
            LIMIT 10
        """, (
            search_term,
            search_term,
            search_term
        )).fetchall()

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
    """Find a submitted campus report using its reference number."""

    reference_number = reference_number.strip().upper()

    with sqlite3.connect(REPORT_DB) as conn:
        report = conn.execute("""
            SELECT id, category, description,
                   location, created_at, status
            FROM reports
            WHERE id = ?
        """, (reference_number,)).fetchone()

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


# Admin-only helper. It is deliberately NOT included in student tools.
@tool
def get_recent_campus_reports(limit: int = 5) -> str:
    """Retrieve recent campus reports for administrators."""

    limit = max(1, min(limit, 10))

    with sqlite3.connect(REPORT_DB) as conn:
        results = conn.execute("""
            SELECT id, category, description, location,
                   status, created_at
            FROM reports
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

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


# Only student-facing tools are registered here.
TOOLS = [
    create_campus_report,
    track_campus_report,
    search_found_items
]

TOOL_MAP = {
    item.name: item for item in TOOLS
}

agent_model = llm.bind_tools(TOOLS)


# ==========================================
# AGENT INSTRUCTIONS
# ==========================================

NEX = """
You are NEXORA, a helpful AI-powered student assistant.

Your purpose is to help students with academic questions
and everyday campus problems.

ACADEMIC ASSISTANCE:
1. Help students understand subjects and solve assignment questions.
2. Explain concepts clearly and step by step.
3. Use retrieved documents when relevant.
4. Prioritize uploaded document content when answering from it.
5. If the documents do not cover a question, say so honestly.
6. You may also use general knowledge when appropriate.
7. Never claim a document contains information unless it was retrieved.

CAMPUS ASSISTANCE:
1. Help students report campus problems.
2. Guide students toward practical next steps.
3. Help students track submitted reports.
4. Search items reported as found on campus.
5. Do not invent ASTU contacts, offices, or procedures.
6. Do not claim reports were sent to university staff.

AVAILABLE STUDENT TOOLS:
- create_campus_report: saves a campus report.
- track_campus_report: finds a report by reference number.
- search_found_items: searches found-item listings.

REPORTING RULES:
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
- Answer academic questions, even when unrelated to campus services.
- Use available tools when needed.
- Never invent tool results or university procedures.
- Keep responses friendly, natural, and concise.
- Remember the conversation context.
- Ask one useful follow-up question at a time.
- Do not reveal administrator report data to students.

APPROVAL RULES:
- Get confirmation before creating a campus report.
- Searching and tracking existing records do not require confirmation.
"""


# ==========================================
# AGENT EXECUTION
# ==========================================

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

    document_context = retrieve_documents(user_message)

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