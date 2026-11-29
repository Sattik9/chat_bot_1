# 🎓 Student Enrollment Assistant: natural-language CRUD on SQLite (POC)

Type a request in plain English. An LLM (via **LangChain**) extracts the details, and the app runs the matching SQL on **`studentsDB.sqlite3`**. Built with **Streamlit**. Works with **Groq** (default), **OpenAI** or **Gemini**.

- **Live app:** _add your Streamlit Cloud link here_
- **GitHub repo:** _add your repo link here_
- **Step-by-step setup and deploy guide:** [INSTRUCTIONS.md](INSTRUCTIONS.md)

## Database: `studentsDB.sqlite3`

| Table | Columns |
|---|---|
| `students` | student_id, name, address, email |
| `courses` | course_id, course_name, course_fees, duration |
| `enrollments` | enrollment_id, enroll_date `DEFAULT CURRENT_DATE`, course_id, student_id (`ON DELETE CASCADE`) |

The app creates the tables on first run. A course is added to `courses` the first time it's mentioned, with fees from the list in `db.py` (React ₹15000, Angular ₹14000, …).

## The four prompts

| Prompt | Result |
|---|---|
| *please add a student name is Rahul from kolkata with email rahul@gmail.com course taken React* | The data is split into `students`, `courses` (React, if new) and `enrollments`. |
| *want to see student id 1 's enrollment details* | Shows name, address, email, course, fees, enrollment_id and enrollment_date. |
| *update student id 1 name should be Ronit not rahul email should be same unchanged, address should be bihar, course taken Angular instead of React* | Name → Ronit, address → Bihar, course → Angular. The email doesn't change. |
| *delete student whose id is 1* | Deletes the student from `students` and their rows from `enrollments`. |

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit chat UI and the live view of the three tables |
| `llm_parser.py` | LangChain prompt plus structured output (`StudentCommand`) for Groq / OpenAI / Gemini |
| `db.py` | SQLite schema and insert / read / update / delete (parameterized SQL) |

The LLM only extracts fields (`action`, `student_id`, `name`, `address`, `email`, `course_name`). It never writes SQL.

## Run locally

macOS / Linux:

```bash
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # paste your GROQ_API_KEY inside the quotes
streamlit run app.py
```

Windows (PowerShell, 64-bit Python 3.12):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # then: notepad .streamlit\secrets.toml
.venv\Scripts\python -m streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

Push to a public GitHub repo. At [share.streamlit.io](https://share.streamlit.io), click **Create app** and choose `app.py` with Python 3.12 or newer. Add `GROQ_API_KEY = "your-key"` under **Advanced settings → Secrets**, then deploy. The SQLite file on Streamlit Cloud resets whenever the app restarts.
