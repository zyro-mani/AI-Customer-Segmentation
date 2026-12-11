
@echo off
cd /d "%~dp0"
echo Starting AI Customer Segmentation Backend...
.venv\Scripts\python.exe -m uvicorn main:app --reload
pause
