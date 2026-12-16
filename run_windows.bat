@echo off
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
pause
