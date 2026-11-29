"""LangChain: turn a plain-English request into a structured StudentCommand."""

from typing import Literal, Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, field_validator

# Provider -> (secret holding its API key, model). Groq's free plan includes the gpt-oss models.
PROVIDERS = {
    "Groq": ("GROQ_API_KEY", "openai/gpt-oss-120b"),
    "OpenAI": ("OPENAI_API_KEY", "gpt-4.1-mini"),
    "Gemini": ("GOOGLE_API_KEY", "gemini-2.5-flash"),
}

SYSTEM_PROMPT = """You turn requests about a student database into a structured command.

Tables: students(student_id, name, address, email), courses(course_id, course_name, course_fees, duration),
enrollments(enrollment_id, enroll_date, course_id, student_id).

Rules:
- Fill only what the user says. Never invent values.
- update: fill only the fields that must CHANGE. A field the user says stays the same or unchanged must be null.
- "from <place>" is the address. "X instead of Y" for a course means course_name = X.
- Capitalize names, places and courses ("rahul" -> "Rahul", "kolkata" -> "Kolkata", "react" -> "React").
  Copy emails exactly."""

PROMPT = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{request}")])


class StudentCommand(BaseModel):
    """One CRUD action extracted from the user's request."""

    action: Literal["insert", "read", "update", "delete", "unknown"] = Field(
        description="insert = add, read = show, update = change, delete = remove, unknown = anything else"
    )
    student_id: Optional[int] = Field(None, description="Student id, e.g. 'student id 1' -> 1")
    name: Optional[str] = Field(None, description="Student name (for update: the new name)")
    address: Optional[str] = Field(None, description="City or address (for update: the new address)")
    email: Optional[str] = Field(None, description="Email (for update: only if it changes)")
    course_name: Optional[str] = Field(None, description="Course taken (for update: the new course)")

    @field_validator("student_id", "name", "address", "email", "course_name", mode="before")
    @classmethod
    def _placeholder_to_none(cls, value):
        """Some models write 'unchanged' or 'null' instead of leaving a field empty."""
        if isinstance(value, str) and value.strip().lower() in {"", "null", "none", "same", "unchanged"}:
            return None
        return value


def _build_llm(provider, api_key):
    model = PROVIDERS[provider][1]
    if provider == "Groq":
        # gpt-oss is a reasoning model; low effort is enough here and stays within the free token limit.
        return ChatGroq(model=model, api_key=api_key, reasoning_effort="low")
    if provider == "OpenAI":
        return ChatOpenAI(model=model, api_key=api_key, temperature=0)
    return ChatGoogleGenerativeAI(model=model, api_key=api_key, temperature=0)


def parse_command(request, provider, api_key):
    """Ask the chosen LLM to turn the request into a StudentCommand."""
    llm = _build_llm(provider, api_key).with_structured_output(StudentCommand, method="function_calling")
    command = (PROMPT | llm).invoke({"request": request})
    if command is None:
        raise ValueError("The model did not return a command. Please try again.")
    return command
