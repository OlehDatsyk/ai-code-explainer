# INSTRUCTION.md - Complete Beginner's Guide to Running AI Code Explainer

This guide assumes you have **never** used Python, Visual Studio Code, Git, a
virtual environment, a terminal, Flask, or an API before. Every step is
spelled out. Just follow along from the top.

> ⚠️ **Before you start:** This project currently has one known issue - the
> `index.html`, `style.css`, and `main.js` files need to live inside
> `templates/` and `static/` subfolders for Flask to find them (see
> `PROJECT_REVIEW.md`, issue #1, for the full explanation). Step 5 below
> walks you through creating those folders and moving the files, which
> takes about 30 seconds.

---

## Table of Contents

1. [What You're Installing and Why](#1-what-youre-installing-and-why)
2. [Step 1 - Install Python](#step-1--install-python)
3. [Step 2 - Install Git](#step-2--install-git)
4. [Step 3 - Install Visual Studio Code](#step-3--install-visual-studio-code)
5. [Step 4 - Install Recommended VS Code Extensions](#step-4--install-recommended-vs-code-extensions)
6. [Step 5 - Open the Project and Fix the Folder Structure](#step-5--open-the-project-and-fix-the-folder-structure)
7. [Step 6 - Create a Virtual Environment](#step-6--create-a-virtual-environment)
8. [Step 7 - Activate the Virtual Environment](#step-7--activate-the-virtual-environment)
9. [Step 8 - Install Dependencies](#step-8--install-dependencies)
10. [Step 9 - Create Your `.env` File](#step-9--create-your-env-file)
11. [Step 10 - Get an OpenAI API Key](#step-10--get-an-openai-api-key)
12. [Step 11 - Run the Application](#step-11--run-the-application)
13. [Step 12 - Test the Application](#step-12--test-the-application)
14. [Using Every Feature](#using-every-feature)
15. [Troubleshooting](#troubleshooting)
16. [FAQ](#faq)
17. [Common Mistakes](#common-mistakes)
18. [Security Recommendations](#security-recommendations)
19. [Next Learning Steps](#next-learning-steps)

---

## 1. What You're Installing and Why

| Tool | What it is | Why you need it |
|---|---|---|
| **Python** | The programming language this app's backend (`app.py`) is written in | Runs the Flask web server |
| **Git** | A tool for tracking changes to code | Lets you download (clone) and version this project |
| **Visual Studio Code (VS Code)** | A free code editor | Where you'll open, read, and edit the project's files |
| **A virtual environment** | An isolated folder of Python packages just for this project | Keeps this project's dependencies separate from every other Python project on your computer |
| **An OpenAI API key** | A password-like string that lets this app talk to OpenAI's AI models | The whole app is powered by OpenAI, so it will not work without one |

A **terminal** (also called a command line or console) is just a text-based
way to type commands to your computer instead of clicking icons. VS Code has
one built in - you don't need a separate program.

---

## Step 1 - Install Python

1. Go to **https://www.python.org/downloads/**
2. Click the big **"Download Python 3.x.x"** button (any version 3.10 or
   newer works fine).
3. Run the installer.
   - **On Windows:** On the very first installer screen, **check the box
     that says "Add python.exe to PATH"** before clicking Install. This
     step is easy to miss and causes most beginner problems later.
   - **On macOS:** Run the downloaded `.pkg` file and click through the
     installer with default options.
4. To confirm it worked, open a terminal:
   - **Windows:** Press the Windows key, type `cmd`, press Enter.
   - **macOS:** Press `Cmd + Space`, type `terminal`, press Enter.
5. Type this and press Enter:
   ```
   python --version
   ```
   (On macOS, if that doesn't work, try `python3 --version` instead.)
6. You should see something like `Python 3.12.4`. If you see an error like
   "command not found," see [Troubleshooting](#troubleshooting).

---

## Step 2 - Install Git

1. Go to **https://git-scm.com/downloads**
2. Download the installer for your operating system and run it.
3. On Windows, it's safe to click "Next" through every screen using the
   default options.
4. Confirm it worked by opening a terminal and typing:
   ```
   git --version
   ```
   You should see something like `git version 2.45.0`.

> You only need Git if you're downloading this project from GitHub. If you
> already have the project folder on your computer (e.g., you unzipped it),
> you can skip straight to Step 3.

---

## Step 3 - Install Visual Studio Code

1. Go to **https://code.visualstudio.com/**
2. Click **Download** for your operating system and run the installer with
   default options.
3. Open VS Code once installed to confirm it launches.

---

## Step 4 - Install Recommended VS Code Extensions

Inside VS Code:

1. Click the **Extensions icon** in the left sidebar (it looks like four
   squares, one detached).
2. Search for and click **Install** on each of these:
   - **Python** (by Microsoft) - adds Python syntax highlighting, linting,
     and lets VS Code know how to run/debug Python files.
   - **Pylance** (by Microsoft) - usually installs automatically with the
     Python extension; gives you smarter autocomplete.

That's all you need for this project.

---

## Step 5 - Open the Project and Fix the Folder Structure

1. In VS Code, go to **File -> Open Folder...** and select the
   `ai-code-explainer` project folder.
2. You'll see all the project files listed in the sidebar on the left.
3. **Create the two folders this project expects:**
   - Right-click in the empty space of the file explorer sidebar -> **New
     Folder** -> name it `templates`
   - Right-click again -> **New Folder** -> name it `static`
   - Inside `static`, create two more folders: `css` and `js`
4. **Move the files into place** (drag-and-drop in the VS Code sidebar, or
   use the terminal commands below):
   - Move `index.html` -> into `templates/`
   - Move `style.css` -> into `static/css/`
   - Move `main.js` -> into `static/js/`

   **Or**, open a terminal inside VS Code (**Terminal -> New Terminal**) and
   run:

   **Windows (Command Prompt):**
   ```
   mkdir templates
   mkdir static\css
   mkdir static\js
   move index.html templates\
   move style.css static\css\
   move main.js static\js\
   ```

   **macOS/Linux (Terminal):**
   ```
   mkdir -p templates static/css static/js
   mv index.html templates/
   mv style.css static/css/
   mv main.js static/js/
   ```

5. Your folder should now look like this:
   ```
   ai-code-explainer/
   ├── app.py
   ├── config.py
   ├── explainer.py
   ├── functions.py
   ├── requirements.txt
   ├── .env.example
   ├── .gitignore
   ├── README.md
   ├── templates/
   │   └── index.html
   └── static/
       ├── css/
       │   └── style.css
       └── js/
           └── main.js
   ```

This matches exactly what `app.py` and `index.html` already expect - no
code changes needed, just this one-time file reorganization.

---

## Step 6 - Create a Virtual Environment

Open a terminal **inside your project folder** (in VS Code: **Terminal ->
New Terminal** - it opens already pointed at your project folder).

**Windows:**
```
python -m venv venv
```

**macOS:**
```
python3 -m venv venv
```

This creates a new subfolder called `venv/` containing an isolated copy of
Python just for this project. You'll see it appear in the VS Code sidebar
(you can ignore it - `.gitignore` already excludes it from Git).

---

## Step 7 - Activate the Virtual Environment

You must do this **every time** you open a new terminal to work on this
project.

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
venv\Scripts\Activate.ps1
```
> If PowerShell blocks this with a script-execution error, see
> [Troubleshooting](#troubleshooting).

**macOS/Linux:**
```
source venv/bin/activate
```

You'll know it worked because your terminal prompt now starts with
`(venv)`.

---

## Step 8 - Install Dependencies

With your virtual environment **activated** (you see `(venv)` in the
prompt), run:

```
pip install -r requirements.txt
```

This reads `requirements.txt` and installs `flask`, `openai`,
`python-dotenv`, and `pydantic` into your virtual environment. It should
take under a minute.

---

## Step 9 - Create Your `.env` File

1. In the VS Code sidebar, find `.env.example`.
2. Right-click it -> **Copy**, then right-click the folder -> **Paste**.
3. Rename the copy to exactly `.env` (no `.example` at the end).
4. Open `.env` and you'll see placeholder values - you'll fill in the API
   key in the next step.

> `.env` is already listed in `.gitignore`, so it will never accidentally
> get uploaded to GitHub. Never remove it from `.gitignore`.

---

## Step 10 - Get an OpenAI API Key

1. Go to **https://platform.openai.com/api-keys**
2. Sign up or log in.
3. Click **"Create new secret key"**, give it a name, and click Create.
4. **Copy the key immediately** - OpenAI only shows it to you once.
5. OpenAI API usage is billed separately from ChatGPT Plus; you'll need to
   add billing details on the OpenAI platform for API calls to succeed.
6. Open your `.env` file in VS Code and replace the placeholder:
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```
   with your real key:
   ```
   OPENAI_API_KEY=sk-abc123...your-real-key...
   ```
7. Save the file (`Ctrl+S` / `Cmd+S`).

---

## Step 11 - Run the Application

With your virtual environment activated (`(venv)` visible in the prompt)
and your `.env` file filled in, run:

```
python app.py
```

You should see output ending with something like:
```
* Running on http://127.0.0.1:8000
```

Leave this terminal window open - closing it stops the server.

---

## Step 12 - Test the Application

1. Open your web browser.
2. Go to **http://127.0.0.1:8000**
3. You should see the AI Code Explainer interface.
4. Paste a small snippet of code (a few lines is fine to start) into the
   input box, pick a language or leave it on "Auto-detect," and click the
   Explain button.
5. If you get a full analysis back with a summary, line-by-line
   explanation, and complexity info, everything is working correctly.

---

## Using Every Feature

- **Language selector:** Choose a specific language, or leave it on
  "Auto-detect" and the AI will detect it for you using the
  `detect_programming_language` tool.
- **Explain button:** Sends your code to the backend and triggers two
  things at once: a streaming narrative explanation (appears live, word by
  word) and a structured breakdown (summary, line-by-line, functions,
  classes, complexity, bugs, improvements) shown in tabs.
- **Tabs:** Switch between the narrative explanation and the structured
  sections (line-by-line, structure, complexity, bugs) using the tab bar.
- **Dark mode toggle:** The moon/sun icon in the top-right switches between
  dark and light themes; your preference is remembered in your browser.
- **Copy button:** Copies the current output to your clipboard.
- **Clear button:** Empties the code input box to start fresh.
- **Character counter:** Shows how close you are to the maximum code length
  (20,000 characters by default, configurable via `MAX_CODE_LENGTH` in
  `.env`).

---

## Troubleshooting

**`'python' is not recognized as an internal or external command` (Windows)**
Python wasn't added to PATH during install. Re-run the Python installer,
choose "Modify," and make sure "Add python.exe to PATH" is checked. Or
reinstall from scratch and check that box on the first screen.

**`command not found: python` (macOS)**
Use `python3` instead of `python` for every command in this guide.

**PowerShell error: "running scripts is disabled on this system"**
Run this once in PowerShell (as your normal user, not admin), then try
activating again:
```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**`ModuleNotFoundError: No module named 'flask'` (or `openai`, `pydantic`, etc.)**
Your virtual environment isn't activated, or dependencies weren't
installed. Go back to Step 7 (activate) and Step 8 (install).

**`ConfigurationError: OPENAI_API_KEY is not set`**
Your `.env` file is missing, misnamed, or the key field is still the
placeholder value. Confirm the file is named exactly `.env` (not
`.env.example` or `.env.txt`) and sits in the same folder as `app.py`.

**`jinja2.exceptions.TemplateNotFound: index.html`**
You haven't completed Step 5 (creating `templates/` and `static/` and
moving the files into them). Go back and do that first.

**Browser shows a broken/unstyled page (no CSS)**
Same root cause as above - `style.css` needs to be inside
`static/css/style.css` exactly, matching what `index.html` requests.

**"Address already in use" / port 8000 error**
Something else is already using port 8000. Either close that program, or
change `FLASK_PORT` in your `.env` file to something like `5050`, then
open `http://127.0.0.1:5050` instead.

**API calls fail with an authentication error**
Double-check you copied the full API key with no extra spaces, and that
you've added a valid payment method on platform.openai.com - OpenAI
requires billing to be set up even for small amounts of usage.

**Nothing happens when I click "Explain"**
Open your browser's Developer Tools (`F12` or right-click -> Inspect) and
check the Console tab for errors - this usually reveals whether it's a
network issue, a missing file (see the Jinja/static errors above), or an
API error.

---

## FAQ

**Do I need to pay for anything?**
VS Code, Python, and Git are all free. The OpenAI API is pay-as-you-go -
you only pay for what you use, and costs for short code snippets are
typically fractions of a cent per request, but you do need a funded OpenAI
account.

**Can I use a different AI provider instead of OpenAI?**
Not without code changes - `explainer.py` is written specifically against
the OpenAI Responses API (`client.responses.create/.parse/.stream`).
Switching providers would require rewriting that file.

**Do I need to run Step 7 (activate) every single time?**
Yes, every time you open a new terminal window/tab to work on this
project. If you close VS Code and reopen it later, activate again before
running `python app.py`.

**Is my API key safe?**
Yes, as long as you never commit your real `.env` file to Git (it's
already excluded via `.gitignore`) and never share it publicly.

**Can I change which OpenAI model it uses?**
Yes - edit `OPENAI_MODEL` in your `.env` file. It defaults to
`gpt-4o-mini`. Any model that supports tools and structured outputs will
work.

---

## Common Mistakes

- Forgetting to activate the virtual environment before running `pip
  install` or `python app.py` (you'll get `ModuleNotFoundError`).
- Naming the environment file `.env.txt` or `env` instead of exactly
  `.env`.
- Leaving the placeholder value `sk-your-api-key-here` in `.env` instead of
  a real key.
- Skipping Step 5 (creating `templates/`/`static/` folders) - this is the
  single most common reason the app won't start correctly for this
  particular project.
- Committing the real `.env` file to Git by force-adding it - never do
  this, even if Git seems to be ignoring it unexpectedly (check
  `.gitignore` is correctly in place first).
- Closing the terminal running `python app.py` and expecting the site to
  still work - the server has to stay running.

---

## Security Recommendations

- **Never** commit your real `.env` file, and never paste your API key
  into a public chat, screenshot, or GitHub issue.
- Rotate (regenerate) your OpenAI API key immediately if you ever
  accidentally expose it.
- Keep `FLASK_DEBUG=False` unless you're actively debugging locally - debug
  mode can leak stack traces and internals if the server is ever exposed
  beyond your own machine.
- If you ever deploy this app publicly (not just on your own computer),
  put it behind rate limiting to prevent abuse of your OpenAI billing (see
  `PROJECT_REVIEW.md` for details).
- Set `FLASK_SECRET_KEY` in `.env` to a long random string rather than the
  default placeholder if you deploy this anywhere beyond localhost.

---

## Next Learning Steps

Once you're comfortable running this project, here are natural next steps:

1. **Learn Flask basics** - official tutorial at
   https://flask.palletsprojects.com/en/latest/tutorial/
2. **Learn about environment variables and the 12-factor app methodology**
   - helps explain why `config.py` is structured the way it is.
3. **Learn Git fundamentals** - committing, branching, and pushing to
   GitHub, so you can save your own changes and share this project.
4. **Explore the OpenAI Responses API docs** -
   https://platform.openai.com/docs/api-reference/responses - to
   understand exactly what `explainer.py` is doing under the hood.
5. **Try writing a test** for `functions.py`'s `detect_programming_language`
   function using Python's built-in `unittest` or the `pytest` package -
   a great first testing exercise since it requires no API key.
6. **Read `PROJECT_REVIEW.md`** in this project for a full technical audit,
   including the one bug you already fixed in Step 5 and other
   improvement ideas.
