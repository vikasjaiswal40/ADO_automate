@echo off
echo Starting PBI Creation Tool...
echo --------------------------------
echo Starting Backend...
start "PBI Backend" cmd /k python backend/main.py
timeout /t 5
echo Starting Frontend...
start "PBI Frontend" cmd /k python -m streamlit run frontend/streamlit_app.py --server.port 8501
echo --------------------------------
echo Application started!
echo Frontend: http://localhost:8501
echo Backend: http://localhost:8000
pause
