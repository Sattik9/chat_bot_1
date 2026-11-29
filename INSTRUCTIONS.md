# Step-by-step guide: Student Enrollment Assistant

This guide takes you from zero to a live app link. Follow the steps in order and copy the commands exactly.

**What the app does:** you type a sentence like *"please add a student name is Rahul from kolkata..."*. The LLM (Groq, through LangChain) understands it, and the app saves the data into the SQLite database `studentsDB.sqlite3`. It can **insert, read, update and delete** students.

> 🪟 **Using Windows?** Do Step 1, then follow **[Windows: set up and run](#windows-set-up-and-run)** instead of Steps 2–3. Steps 4–6 are the same on Windows.

---

## What is in the folder

| File / folder | What it is |
|---|---|
| `app.py` | The Streamlit app (the screen you see) |
| `llm_parser.py` | LangChain + LLM code that turns your sentence into data |
| `db.py` | Creates the database and runs insert / read / update / delete |
| `requirements.txt` | Python packages that Streamlit Cloud installs |
| `.streamlit/secrets.toml.example` | Template for your API key |
| `.gitignore` | Stops secret and junk files from going to GitHub |
| `README.md` | Project description for GitHub |
| `.venv/` | Python environment with all packages already installed (only on this Mac) |
| `studentsDB.sqlite3` | The database. **Created automatically** the first time the app runs |

---

## Step 1: Make a new Groq API key

The old key was pasted into a chat, so treat it as leaked. Replace it:

1. Open https://console.groq.com/keys
2. Click the 🗑️ next to the old key to delete it.
3. Click **Create API Key** and **copy** the key (it starts with `gsk_`).

> ⚠️ Never paste the key into a chat, an email, or the code. It goes in only two places: the secrets file (Step 2) and Streamlit Cloud secrets (Step 5).

---

## Step 2: Save the key on your Mac

Open the **Terminal** app and use **one** of these options.

**Option A (easiest):** run this line, paste the key when it asks, and press Enter. Nothing shows while you paste, which is expected.

```bash
cd ~/Downloads/streamlit_project && read -rs "key?Paste your Groq key, then press Enter: " && printf 'GROQ_API_KEY = "%s"\n' "$key" > .streamlit/secrets.toml && unset key && echo "\nSaved."
```

**Option B (TextEdit):**

```bash
cd ~/Downloads/streamlit_project
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
open -e .streamlit/secrets.toml
```

Put your key **inside the quotes**, like `GROQ_API_KEY = "gsk_your_real_key_here"`, then save with **Cmd + S**.

✅ `secrets.toml` is in `.gitignore`, so it will **not** go to GitHub.

---

## Step 3: Run the app on your Mac

```bash
cd ~/Downloads/streamlit_project
.venv/bin/streamlit run app.py
```

Your browser opens at **http://localhost:8501**. The left sidebar shows:
- **LLM provider:** Groq. The app uses Groq's free `openai/gpt-oss-120b` model.
- the **API key box**. Leave it empty, and the app uses the key from Step 2.
- the **4 assignment prompts**

To stop the app, press **Ctrl + C** in the Terminal.

> On a different computer, create the environment first:
> ```bash
> python3 -m venv .venv
> .venv/bin/pip install -r requirements.txt
> ```

---

## Windows: set up and run

Use **PowerShell** (Start menu → type `PowerShell`). The app code is the same; only these commands differ.

**1. Install Python and Git (once)**

- **Python 3.12** from https://www.python.org/downloads/windows/: choose **"Windows installer (64-bit)"**. On the first screen, tick **"Add python.exe to PATH"**.
  Use the 64-bit installer even on Snapdragon/ARM laptops, because the ARM64 Python can't install Streamlit.
- **Git** from https://git-scm.com/download/win (needed for cloning and pushing).
- Or install both with winget: `winget install -e --id Python.Python.3.12` and `winget install -e --id Git.Git`

Close PowerShell, open it again, and check that `py -3.12 --version` shows Python 3.12.

**2. Get the project onto the Windows PC**

- **Easiest:** after you push to GitHub (Step 5), clone it:
  ```powershell
  mkdir C:\projects -Force
  cd C:\projects
  git clone https://github.com/YOUR-USERNAME/student-crud-app.git
  cd student-crud-app
  ```
- **Or** copy the project folder from the Mac (USB or zip) **without the `.venv` folder**, which only works on a Mac.

Keep the project in a short path like `C:\projects\student-crud-app`, **not** in OneDrive. Desktop and Documents are often synced, and syncing can lock the database file.

**3. Create the Python environment and install the packages (once)**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**4. Save your Groq key**

```powershell
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
notepad .streamlit\secrets.toml
```

Put your key **inside the quotes**, press **Ctrl + S**, and close Notepad.
⚠️ Create the file exactly like this. Don't use `echo ... > file` in PowerShell: it saves the file in an encoding the app can't read. You can also skip the file and paste the key into the app's sidebar each time.

**5. Run the app**

```powershell
.venv\Scripts\python -m streamlit run app.py
```

The browser opens at **http://localhost:8501**. If Windows Firewall asks about Python, either button is fine for local use. To stop, press **Ctrl + C**. Next time, just `cd` into the project folder and run this one command.

Now continue with **Step 4**. The git commands in Step 5 work the same in PowerShell; just `cd` into your Windows project folder instead of `~/Downloads/streamlit_project`.

---

## Step 4: Test the 4 assignment prompts

For each prompt in the sidebar, hover over it and click the **copy icon** (top-right of the box). Paste it into the chat box at the bottom and press **Enter**. Do them **in this order**, and watch the **Database tables** on the right.

| # | Prompt | What you should see |
|---|---|---|
| 1 | Insert (*please add a student name is Rahul…*) | "✅ Added **Rahul** as student id **1**." All three tables get a row: `students`, `courses` (React, ₹15000) and `enrollments` (today's date). |
| 2 | Read (*want to see student id 1…*) | A table with name, address, email, course, fees, enrollment_id and enrollment_date. |
| 3 | Update (*update student id 1 name should be Ronit…*) | "✏️ Updated student id **1**." The table shows **Ronit**, **Bihar**, **Angular**, and the **same email**. |
| 4 | Delete (*delete student whose id is 1*) | "🗑️ Deleted student id **1**…" The student's rows are gone from `students` and `enrollments`. |

Under each answer, open **What the LLM understood** to see the fields the LLM extracted.

**Good to know**
- After a delete, ids start again from 1, so you can repeat the 4 prompts.
- On the second round, React is already in `courses`, so the app reuses it instead of adding a duplicate.
- To start completely fresh, stop the app, delete `studentsDB.sqlite3`, and start it again.

---

## Step 5: Put the code on GitHub, then deploy

**A. GitHub**

1. Create a **public** repository at https://github.com/new, for example `student-crud-app`. **Don't** tick "Add a README".
2. In the Terminal (replace `YOUR-USERNAME`):

```bash
cd ~/Downloads/streamlit_project
git init -b main
git add .
git status
```

3. Check the list. You should see only: `app.py`, `db.py`, `llm_parser.py`, `requirements.txt`, `README.md`, `INSTRUCTIONS.md`, `.gitignore` and `.streamlit/secrets.toml.example`.
   You must **not** see `.streamlit/secrets.toml`, `.venv` or `studentsDB.sqlite3`.

4. Commit and push:

```bash
git commit -m "Student enrollment CRUD POC with LangChain, Groq and Streamlit"
git remote add origin https://github.com/YOUR-USERNAME/student-crud-app.git
git push -u origin main
```

If the push asks for a password, run `gh auth login` once, then run `git push -u origin main` again.

**B. Streamlit Community Cloud**

1. Open https://share.streamlit.io and sign in **with GitHub**.
2. Click **Create app** and choose to deploy from GitHub. Fill in:
   - **Repository:** `YOUR-USERNAME/student-crud-app`
   - **Branch:** `main`
   - **Main file path:** `app.py`
3. Open **Advanced settings**:
   - **Python version:** 3.12 or newer
   - **Secrets:** `GROQ_API_KEY = "gsk_your_real_key_here"`
4. Click **Deploy** and wait a few minutes. Then test the 4 prompts again (Step 4).

> The live app's database resets when Streamlit restarts the app. That's normal for SQLite on Streamlit Cloud.

---

## Step 6: Add the links and submit

1. In `README.md`, replace the **Live app** and **GitHub repo** placeholder lines with your real links.
2. Push the change. Streamlit redeploys automatically:

```bash
git add README.md
git commit -m "Add live app and repo links"
git push
```

3. Submit **both links**: the Streamlit app link (`https://….streamlit.app`) and the GitHub repo link.

---

## Using OpenAI or Gemini (optional)

Change **LLM provider** in the sidebar, then paste that key into the sidebar box. You can also add it to `secrets.toml` and to Streamlit Cloud secrets: `OPENAI_API_KEY = "sk-..."` or `GOOGLE_API_KEY = "AIza..."`.

---

## Troubleshooting

| You see | What to do |
|---|---|
| "⚠️ Add your Groq API key in the sidebar." | `secrets.toml` is missing, the name isn't exactly `GROQ_API_KEY`, or the key isn't in quotes. Redo Step 2 (then restart the app), or paste the key into the sidebar. |
| "… Invalid API Key" (401) | The key is wrong or was deleted. Make a new one (Step 1). |
| "… model … not found / not available" | Open https://console.groq.com/playground and check that `openai/gpt-oss-120b` is in the model menu for your account. |
| "… rate limit" (429) | The free Groq plan allows about 30 requests per minute. Wait a minute and try again. |
| "… Connection error" | Your network blocks `api.groq.com` (some office networks or VPNs do). Try another network, or test on the deployed app. |
| "⚠️ No student found with id 1" | That student was deleted or never added. Run the Insert prompt first. |
| `streamlit: command not found` | Use the full path: `.venv/bin/streamlit run app.py` |
| "Port 8501 is already in use" | The app is already running in another Terminal. Close it, or add `--server.port 8502`. |
| Streamlit Cloud build fails | Open **Manage app → Logs**. Check that the Python version is 3.12 or newer. |
| **Windows:** `py` is not recognized | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. Reinstall with it ticked and reopen PowerShell. |
| **Windows:** "No matching distribution found for pandas==3.1.1" | Your Python is too old (3.11+ is needed). Install Python 3.12, delete the `.venv` folder, and redo Windows step 3. |
| **Windows:** pip fails while building `pyarrow` | You installed the ARM64 Python. Install the 64-bit (x64) Python instead, delete `.venv`, and redo Windows step 3. |
| **Windows:** "running scripts is disabled on this system" | You ran `Activate.ps1`. You don't need it: use the `.venv\Scripts\python -m …` commands as shown. |
| **Windows:** "database is locked" | Close any program that has `studentsDB.sqlite3` open, and keep the project outside OneDrive. |

---

## Safety checklist

- [ ] The old key (shared in chat) is deleted at console.groq.com/keys
- [ ] The key is only in `.streamlit/secrets.toml` (local) and Streamlit Cloud **Secrets**
- [ ] `git status` didn't list `secrets.toml` before you pushed
- [ ] Anyone who opens your public app uses your Groq free quota. That's fine for a demo; delete the key when the course is over.
