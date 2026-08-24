#!/bin/bash
# AI Code Explainer - macOS Launcher
# Double-click this file to run it (after allowing it in System Settings
# if macOS blocks it the first time - see INSTRUCTION.md Troubleshooting).

# Move into the folder this script lives in, regardless of where it was
# double-clicked from.
cd "$(dirname "$0")"

echo "================================================================"
echo "  AI Code Explainer - macOS Launcher (Was made by Oleh Datsyk)"
echo "================================================================"
echo ""

# ---------------------------------------------------------------
# 1. Verify Python is installed
# ---------------------------------------------------------------
echo "[1/6] Checking for Python..."
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo ""
    echo "ERROR: Python was not found on this system."
    echo "Please install Python from https://www.python.org/downloads/"
    echo ""
    read -p "Press Enter to close this window..."
    exit 1
fi
PYVER=$("$PYTHON_CMD" --version 2>&1)
echo "      Found $PYVER"
echo ""

# ---------------------------------------------------------------
# 2. Create a virtual environment if it doesn't exist yet
# ---------------------------------------------------------------
echo "[2/6] Checking for virtual environment..."
if [ ! -f "venv/bin/activate" ]; then
    echo "      No virtual environment found. Creating one now..."
    "$PYTHON_CMD" -m venv venv
    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to create the virtual environment."
        read -p "Press Enter to close this window..."
        exit 1
    fi
    echo "      Virtual environment created."
else
    echo "      Virtual environment already exists."
fi
echo ""

# ---------------------------------------------------------------
# 3. Activate the virtual environment
# ---------------------------------------------------------------
echo "[3/6] Activating virtual environment..."
source "venv/bin/activate"
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to activate the virtual environment."
    read -p "Press Enter to close this window..."
    exit 1
fi
echo "      Activated."
echo ""

# ---------------------------------------------------------------
# 4. Install missing dependencies
# ---------------------------------------------------------------
echo "[4/6] Checking dependencies from requirements.txt..."
if [ ! -f "requirements.txt" ]; then
    echo ""
    echo "ERROR: requirements.txt not found in this folder."
    read -p "Press Enter to close this window..."
    exit 1
fi
pip install -r requirements.txt --quiet --disable-pip-version-check
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to install one or more dependencies."
    echo "Try running 'pip install -r requirements.txt' manually to see details."
    read -p "Press Enter to close this window..."
    exit 1
fi
echo "      Dependencies OK."
echo ""

# ---------------------------------------------------------------
# 5. Verify the .env file exists
# ---------------------------------------------------------------
echo "[5/6] Checking for .env configuration file..."
if [ ! -f ".env" ]; then
    echo ""
    echo "WARNING: No .env file found."
    if [ -f ".env.example" ]; then
        echo "      Creating .env from .env.example..."
        cp ".env.example" ".env"
        echo ""
        echo "      A new .env file was created for you."
        echo "      You MUST open it and set your real OPENAI_API_KEY"
        echo "      before the app will work. See INSTRUCTION.md, Step 10."
        echo ""
        read -p "Press Enter to continue once you're ready..."
    else
        echo "ERROR: .env.example not found either. Cannot continue."
        read -p "Press Enter to close this window..."
        exit 1
    fi
else
    if grep -q "sk-your-api-key-here" ".env" 2>/dev/null; then
        echo ""
        echo "WARNING: Your .env file still has the placeholder API key."
        echo "Please edit .env and set OPENAI_API_KEY to your real key."
        echo "See INSTRUCTION.md, Step 10, for how to get one."
        echo ""
        read -p "Press Enter to continue anyway..."
    else
        echo "      .env file found and looks configured."
    fi
fi
echo ""

# ---------------------------------------------------------------
# 6. Launch the application
# ---------------------------------------------------------------
echo "[6/6] Starting AI Code Explainer..."
echo ""
echo "      Once the server starts, open this URL in your browser:"
echo "      http://127.0.0.1:8000"
echo ""
echo "      Press CTRL+C in this window to stop the server."
echo "============================================"
echo ""

"$PYTHON_CMD" app.py
APP_EXIT_CODE=$?

echo ""
echo "============================================"
echo "The application has stopped."
if [ $APP_EXIT_CODE -ne 0 ]; then
    echo "It looks like an error occurred. Scroll up to review the message."
fi
echo "============================================"
read -p "Press Enter to close this window..."
