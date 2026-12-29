@echo off
title J.A.R.V.I.S.
cd /d "%~dp0"
start "" pythonw main.py
if errorlevel 1 (
    python main.py
    pause
)
