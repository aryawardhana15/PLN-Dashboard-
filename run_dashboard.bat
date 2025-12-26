@echo off
echo ==========================================
echo Setting up MTU Dashboard Environment...
echo ==========================================

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

echo Installing dependencies...
venv\Scripts\pip install -r requirements.txt

echo ==========================================
echo Starting Dashboard...
echo ==========================================
venv\Scripts\python -m streamlit run app.py
