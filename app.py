"""Streamlit chat app: plain-English CRUD on studentsDB.sqlite3 with LangChain + Groq / OpenAI / Gemini."""

import pandas as pd
import streamlit as st

import db
import llm_parser

EXAMPLES = [
    "please add a student name is Rahul from kolkata with email rahul@gmail.com course taken React",
    "want to see student id 1 's enrollment details",
    "update student id 1 name should be Ronit not rahul email should be same unchanged, "
    "address should be bihar, course taken Angular instead of React",
    "delete student whose id is 1",
]

st.set_page_config(page_title="Student Enrollment Assistant", page_icon="🎓", layout="wide")
db.init_db()
st.session_state.setdefault("messages", [])


def secret(name):
    try:
        return st.secrets.get(name)
    except FileNotFoundError:  # no (or unreadable) .streamlit/secrets.toml
        return None


def run(cmd):
    """Run the parsed command on the database; returns the reply text and the rows to show."""
    if cmd.action == "insert":
        student_id = db.insert_student(cmd.name, cmd.address, cmd.email, cmd.course_name)
        return f"✅ Added **{cmd.name}** as student id **{student_id}**.", db.get_enrollment_details(student_id)
    if cmd.action == "unknown":
        return "I can only add, show, update or delete students.", []
    if cmd.student_id is None:
        raise ValueError("Please mention the student id, e.g. 'student id 1'.")
    if cmd.action == "read":
        rows = db.get_enrollment_details(cmd.student_id)
        if not rows:
            raise ValueError(f"No student found with id {cmd.student_id}.")
        return f"📋 Enrollment details for student id **{cmd.student_id}**:", rows
    if cmd.action == "update":
        db.update_student(cmd.student_id, cmd.name, cmd.address, cmd.email, cmd.course_name)
        return f"✏️ Updated student id **{cmd.student_id}**.", db.get_enrollment_details(cmd.student_id)
    db.delete_student(cmd.student_id)
    return f"🗑️ Deleted student id **{cmd.student_id}** from `students` and `enrollments`.", []


with st.sidebar:
    provider = st.selectbox("LLM provider", list(llm_parser.PROVIDERS))
    key_name = llm_parser.PROVIDERS[provider][0]
    typed_key = st.text_input(f"{provider} API key", type="password", placeholder="Uses secrets.toml if empty")
    # strip(): a stray space from copy-paste makes the request fail with a misleading "Connection error".
    api_key = str(typed_key or secret(key_name) or "").strip()
    st.caption("Assignment prompts: copy one into the chat box.")
    for example in EXAMPLES:
        st.code(example, language=None, wrap_lines=True)

st.title("🎓 Student Enrollment Assistant")
chat_col, tables_col = st.columns([3, 2], gap="large")
prompt = st.chat_input("Ask me to add, show, update or delete a student")

with chat_col:
    if prompt:
        reply = {"role": "assistant"}
        try:
            if not api_key:
                raise ValueError(f"Add your {provider} API key in the sidebar.")
            with st.spinner("Thinking…"):
                cmd = llm_parser.parse_command(prompt, provider, api_key)
            reply["command"] = cmd.model_dump(exclude_none=True)
            reply["content"], reply["rows"] = run(cmd)
        except Exception as exc:  # show LLM and database errors in the chat
            reply["content"] = f"⚠️ {exc}"
        st.session_state.messages += [{"role": "user", "content": prompt}, reply]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("rows"):
                st.dataframe(pd.DataFrame(message["rows"]), hide_index=True)
            if message.get("command"):
                with st.expander("What the LLM understood"):
                    st.json(message["command"])

with tables_col:
    st.subheader("Database tables")
    for tab, table in zip(st.tabs(list(db.TABLES)), db.TABLES):
        tab.dataframe(db.fetch_table(table), hide_index=True)
