# AI Code Explainer

> **Live demo:** [ai-code-explainer-5vkk.onrender.com](https://ai-code-explainer-5vkk.onrender.com) · **Repository:** [OlehDatsyk/ai-code-explainer](https://github.com/OlehDatsyk/ai-code-explainer)
>
> Hosted on Render's free plan, so the first visit after a quiet spell can take up to a minute while the service wakes up.

An AI-powered web application that explains source code in plain English.
Paste any code snippet, pick (or auto-detect) the programming language, and
get a full breakdown: a narrative explanation, line-by-line commentary,
detected functions and classes, a complexity analysis, potential bugs, and
concrete improvement suggestions - rendered live with Markdown and syntax
highlighting, in a responsive UI with dark mode.

Built with **Python, Flask, the OpenAI Responses API, HTML, CSS, and
JavaScript.**

This README is written for complete beginners. Follow it top to bottom and
you will have the app running locally in Visual Studio Code, even if you've
never used Python, virtual environments, or an AI API before.

---

## Table of Contents

1. [What This Project Demonstrates](#what-this-project-demonstrates)
2. [Project Structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Step 1 - Installing Python](#step-1--installing-python)
5. [Step 2 - Installing Visual Studio Code](#step-2--installing-visual-studio-code)
6. [Step 3 - Opening the Project in VS Code](#step-3--opening-the-project-in-vs-code)
7. [Step 4 - Creating a Virtual Environment](#step-4--creating-a-virtual-environment)
8. [Step 5 - Installing Dependencies](#step-5--installing-dependencies)
9. [Step 6 - Configuring Your OpenAI API Key](#step-6--configuring-your-openai-api-key)
10. [Step 7 - Running the App Locally](#step-7--running-the-app-locally)
11. [Using the App](#using-the-app)
12. [Folder / File Explanation](#folder--file-explanation)
13. [How the OpenAI Responses API Is Used](#how-the-openai-responses-api-is-used)
14. [Common Errors & Troubleshooting](#common-errors--troubleshooting)
15. [Expected Output Example](#expected-output-example)
16. [Security Notes](#security-notes)
17. [License](#license)

---

## What This Project Demonstrates

This project was built to showcase, in a single real application, the core
capabilities of the OpenAI **Responses API**:

| Requirement | Where it lives |
|---|---|
| ✅ Responses API | `explainer.py` - `client.responses.create` / `.parse` / `.stream` |
| ✅ Streaming | `explainer.py: stream_narrative_explanation()` + `/api/explain/stream` (Server-Sent Events) |
| ✅ Structured Output | `explainer.py` - `CodeAnalysis` Pydantic schema passed as `text_format` |
| ✅ Function Calling | `functions.py` (tool definitions + local execution) called from `explainer.py` |
| ✅ System Prompt | `explainer.py: SYSTEM_PROMPT` |
| ✅ Temperature | `config.py: OPENAI_TEMPERATURE`, applied to every API call |

Function calling is used to:

- **Detect the programming language** (`detect_programming_language`)
- **Calculate complexity** (`calculate_complexity` - cyclomatic complexity
  and a rough time/space Big-O estimate)
- **Format the explanation** (`format_explanation_section` - normalizes
  markdown text)
- **Organize the output into structured sections** (`organize_output_sections`)

---

## Project Structure

```
ai-code-explainer/
├── app.py # Flask application & HTTP routes
├── explainer.py # OpenAI Responses API logic (streaming, structured output, function calling)
├── functions.py # Function-calling tool schemas + local implementations
├── config.py # Environment variable loading & validation
├── templates/
│   └── index.html # Main HTML page
├── static/
│   ├── css/
│   │   └── style.css # Styling, dark/light theme, responsive layout
│   └── js/
│       └── main.js # Frontend logic: streaming, rendering, tabs, dark mode
├── requirements.txt # Python dependencies
├── .env.example # Template for environment variables (copy to .env)
├── .gitignore # Files/folders excluded from version control
└── README.md # This file
```

---

## Prerequisites

You will need:

- A computer running Windows, macOS, or Linux
- An internet connection
- An [OpenAI account](https://platform.openai.com/) with billing enabled and
  an API key (the app calls a paid API - new accounts usually get some free
  trial credit, but you may need to add a payment method)

No prior Python or Flask experience is required - every step below is
spelled out explicitly.

---

## Step 1 - Installing Python

The app requires **Python 3.10 or newer**.

### Windows

1. Go to [python.org/downloads](https://www.python.org/downloads/).
2. Download the latest Python 3.x installer.
3. Run the installer. **Important:** on the first screen, check the box
   labeled **"Add python.exe to PATH"** before clicking "Install Now".
4. After installation, open **Command Prompt** (search "cmd" in the Start
   menu) and verify it worked:
   ```
   python --version
   ```
   You should see something like `Python 3.12.4`.

### macOS

1. Go to [python.org/downloads](https://www.python.org/downloads/) and
   download the macOS installer, **or** install via [Homebrew](https://brew.sh/):
   ```
   brew install python
   ```
2. Verify:
   ```
   python3 --version
   ```

### Linux (Debian/Ubuntu)

```
sudo apt update
sudo apt install python3 python3-venv python3-pip
python3 --version
```

> **Note:** On macOS/Linux, the command is usually `python3`, not `python`.
> The rest of this README uses `python`/`pip` for brevity - substitute
> `python3`/`pip3` if that's what your system uses.

---

## Step 2 - Installing Visual Studio Code

1. Go to [code.visualstudio.com](https://code.visualstudio.com/).
2. Download the installer for your operating system and run it, accepting
   the defaults.
3. Open VS Code once installed.
4. Install the official **Python extension**:
   - Click the Extensions icon in the left sidebar (or press
     `Ctrl+Shift+X` / `Cmd+Shift+X`).
   - Search for **"Python"** (published by Microsoft).
   - Click **Install**.

This extension gives you Python IntelliSense, debugging, and lets VS Code
automatically detect and use your virtual environment (created in Step 4).

---

## Step 3 - Opening the Project in VS Code

1. Extract/place the `ai-code-explainer` folder somewhere on your computer,
   e.g. `Documents/ai-code-explainer`.
2. In VS Code: **File -> Open Folder...** and select the `ai-code-explainer`
   folder.
3. Open the built-in terminal: **Terminal -> New Terminal** (or `` Ctrl+` ``).
   All commands below are typed into this terminal, from inside the project
   folder.

---

## Step 4 - Creating a Virtual Environment

A virtual environment ("venv") is an isolated Python installation just for
this project, so its dependencies don't clash with anything else on your
system.

In the VS Code terminal, inside the `ai-code-explainer` folder:

### Windows

```
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```
python3 -m venv venv
source venv/bin/activate
```

After activating, your terminal prompt should now start with `(venv)`,
e.g. `(venv) C:\Users\you\ai-code-explainer>`. This confirms the virtual
environment is active.

> **VS Code tip:** After creating the venv, VS Code may show a popup asking
> "Select a Python Interpreter". Choose the one inside `venv` (e.g.
> `./venv/bin/python` or `.\venv\Scripts\python.exe`). If it doesn't ask,
> press `Ctrl+Shift+P` (`Cmd+Shift+P` on Mac), type **"Python: Select
> Interpreter"**, and pick the `venv` entry.

To deactivate the virtual environment later, simply run `deactivate`.

---

## Step 5 - Installing Dependencies

With the virtual environment **activated** (you see `(venv)` in the
prompt), install all required packages:

```
pip install -r requirements.txt
```

This installs:

- `flask` - the web framework
- `openai` - the official OpenAI Python SDK (Responses API client)
- `python-dotenv` - loads `.env` files into environment variables
- `pydantic` - defines and validates the structured output schema

If installation succeeds, you'll see a summary ending in something like
`Successfully installed flask-... openai-... python-dotenv-... pydantic-...`.

---

## Step 6 - Configuring Your OpenAI API Key

1. Get an API key from
   [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   (sign in -> **Create new secret key**). Copy it immediately - you won't be
   able to view it again later.
2. In the project root, copy `.env.example` to a new file named `.env`:

   **Windows (Command Prompt):**
   ```
   copy .env.example .env
   ```
   **macOS / Linux:**
   ```
   cp .env.example .env
   ```
3. Open `.env` in VS Code and replace the placeholder with your real key:

   ```
   OPENAI_API_KEY=sk-your-real-key-here
   ```
4. Save the file.

> ⚠️ **Never commit `.env` to Git or share it publicly.** It is already
> listed in `.gitignore` so it won't be tracked by version control. All
> secrets in this project come exclusively from environment variables -
> nothing is hardcoded in the source code.

You can also adjust other values in `.env`, such as `OPENAI_MODEL` (default
`gpt-4o-mini`) or `OPENAI_TEMPERATURE` (default `0.3`), but the defaults
work fine to get started.

---

## Step 7 - Running the App Locally

With the virtual environment still activated and dependencies installed:

```
python app.py
```

You should see log output similar to:

```
2026-07-08 10:00:00 | INFO     | werkzeug | * Running on http://127.0.0.1:8000
```

Open your browser and go to:

```
http://127.0.0.1:8000
```

You should see the **AI Code Explainer** interface.

To stop the server, go back to the terminal and press `Ctrl+C`.

---

## Using the App

1. Paste a code snippet into the left-hand textarea.
2. (Optional) Choose a language from the dropdown, or leave it on
   **Auto-detect** and let the AI's `detect_programming_language` tool
   figure it out.
3. Click **Explain Code**.
4. Watch the **Narrative** tab stream in live, word by word.
5. Switch tabs to see:
   - **Line-by-Line** - an explanation for every meaningful line
   - **Functions & Classes** - every top-level function/class detected
   - **Complexity** - cyclomatic complexity, estimated time/space
     complexity, and a low/moderate/high rating
   - **Bugs & Fixes** - potential bugs and concrete improvement suggestions
6. Click **Copy** to copy the narrative explanation to your clipboard.
7. Use the moon/sun icon in the header to toggle dark/light mode (your
   preference is remembered between visits).

---

## Folder / File Explanation

| Path | Purpose |
|---|---|
| `app.py` | Flask entry point. Defines routes `/`, `/api/explain`, `/api/explain/stream`, `/healthz`, and wires up error handling. Run this file to start the server. |
| `explainer.py` | The heart of the AI integration. Defines the `CodeAnalysis` structured-output schema, the system prompt, the function-calling loop, and the streaming generator - all built on the OpenAI Responses API. |
| `functions.py` | Defines the JSON schemas for the four callable tools (`detect_programming_language`, `calculate_complexity`, `format_explanation_section`, `organize_output_sections`) and their local Python implementations, plus a dispatcher (`execute_function`). |
| `config.py` | Loads and validates environment variables (via `python-dotenv`), and configures logging. No other file reads `os.environ` directly. |
| `templates/index.html` | The single-page UI: code input, language selector, tabbed output panels. |
| `static/css/style.css` | All styling: CSS custom properties for theming, responsive grid layout, tab/badge/card styles. |
| `static/js/main.js` | Frontend logic: sends requests to the Flask API, consumes the Server-Sent Events stream, renders Markdown (via `marked.js`) and syntax highlighting (via `highlight.js`), manages tabs and dark mode. |
| `requirements.txt` | Pinned minimum versions of all Python dependencies. |
| `.env.example` | Template listing every environment variable the app understands. Copy to `.env` and fill in real values. |
| `.gitignore` | Prevents `.env`, virtual environments, caches, and other local artifacts from being committed. |

---

## How the OpenAI Responses API Is Used

`explainer.py` makes two distinct kinds of calls:

### 1. Structured analysis (function calling + structured output)

```python
response = self._client.responses.create(
    model=self._config.openai_model,
    input=conversation,
    temperature=self._config.openai_temperature,
    tools=FUNCTION_SCHEMAS,
    tool_choice="auto",
)
```

The model may respond with one or more `function_call` items. The app
executes the matching local Python function from `functions.py` and appends
a `function_call_output` back into the conversation. This repeats (bounded
by `max_iterations`) until the model stops requesting tools. Then a final
call is made with `responses.parse(..., text_format=CodeAnalysis)`, which
guarantees the response matches the `CodeAnalysis` Pydantic schema exactly
(Structured Output).

### 2. Streaming narrative explanation

```python
with self._client.responses.stream(
    model=self._config.openai_model,
    input=[...],
    temperature=self._config.openai_temperature,
) as stream:
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
```

Each text delta is forwarded to the browser as a Server-Sent Event, so the
Markdown explanation appears to "type itself" in real time.

Both calls share the same `SYSTEM_PROMPT` (defining the AI's role and
rules) and both use the configurable `OPENAI_TEMPERATURE`.

---

## Common Errors & Troubleshooting

### `ConfigurationError: OPENAI_API_KEY is not set`
You haven't created a `.env` file, or it's missing/empty `OPENAI_API_KEY`.
Re-check [Step 6](#step-6--configuring-your-openai-api-key).

### `ModuleNotFoundError: No module named 'flask'` (or `openai`, `pydantic`, etc.)
Your virtual environment isn't activated, or dependencies weren't
installed. Run:
```
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### `python` / `python3` not recognized as a command
Python isn't installed correctly or isn't on your PATH. On Windows,
reinstall Python and make sure **"Add python.exe to PATH"** is checked. On
macOS/Linux try `python3` instead of `python`.

### `openai.AuthenticationError: Incorrect API key provided`
Your API key in `.env` is invalid, has extra spaces, or was revoked. Get a
fresh key from the OpenAI dashboard and update `.env`, then restart the
server (`Ctrl+C`, then `python app.py` again).

### `openai.RateLimitError` or `429` errors
You've hit your OpenAI plan's rate limit or run out of quota. Check your
usage and billing at [platform.openai.com/usage](https://platform.openai.com/usage).

### The page loads but clicking "Explain Code" does nothing / shows a network error
- Make sure the Flask server is still running in the terminal.
- Open the browser's Developer Tools (`F12`) -> **Console** and **Network**
  tabs to inspect the failing request.
- Confirm you're visiting `http://127.0.0.1:8000` and not a different port.

### `Address already in use` / port 8000 busy
Another process is using port 8000 (common on macOS with AirPlay Receiver).
Either stop that process, or change the port in `.env`:
```
FLASK_PORT=5050
```
then restart the app and visit `http://127.0.0.1:5050`.

### Streaming output stops abruptly or never starts
- Corporate proxies/VPNs sometimes buffer Server-Sent Events. Try a direct
  connection or a different network.
- Check the terminal running `python app.py` for a full stack trace/error
  log - it will show the underlying exception.

### `pip install` fails with permission errors
Make sure your virtual environment is activated (`(venv)` should be visible
in your prompt) before running `pip install`. Never use `sudo pip install`.

### Changes to `.env` aren't taking effect
Environment variables are loaded once, at startup. Stop the server
(`Ctrl+C`) and restart it (`python app.py`) after editing `.env`.

---

## Expected Output Example

Given this Python snippet:

```python
def factorial(n):
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 1
    return n * factorial(n - 1)
```

The app produces output similar to (abbreviated):

- **Narrative:** "This function computes the factorial of a non-negative
  integer `n` using recursion. It validates its input, handles the base
  case, and recurses for all other values..."
- **Line-by-Line:** a row per line, e.g. line 3 -> *"Raises a `ValueError`
  if `n` is negative, since factorial is undefined for negative numbers."*
- **Functions & Classes:** `factorial(n)` - *"Recursively computes n!
  with input validation and a base case at n == 0."*
- **Complexity:** Cyclomatic Complexity `3`, Time Complexity `O(n)`, Space
  Complexity `O(n)` (due to recursion stack), Rating **low**.
- **Bugs & Fixes:** *"No upper bound on `n` - very large inputs will hit
  Python's recursion limit and raise `RecursionError`."*
- **Improvements:** *"Consider an iterative implementation or
  `functools.lru_cache` to avoid recursion-depth issues."*

Exact wording will vary between runs since it's generated by the model.

---

## Security Notes

- All secrets (API keys, Flask secret key) are read exclusively from
  environment variables via `config.py` - never hardcoded.
- `.env` is excluded from version control via `.gitignore`.
- Request bodies are capped (`MAX_CONTENT_LENGTH`, `MAX_CODE_LENGTH`) to
  reduce abuse/cost risk.
- The Flask debug server (`app.run(debug=...)`) is for **local development
  only**. For production deployment, run behind a production WSGI server
  (e.g. `gunicorn`) and a reverse proxy, and set `FLASK_DEBUG=False`.

---

## License

This project is provided as-is for educational purposes. Add your own
license (e.g. MIT) before distributing publicly.
