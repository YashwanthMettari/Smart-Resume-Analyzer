@echo off
CLS
echo Starting Smart Resume Analyzer...

IF NOT EXIST venv (
    echo ❌ Setup not completed.
    echo Please run setup.bat first.
    pause
    exit /b
)

call venv\Scripts\activate
streamlit run app.py

pause
