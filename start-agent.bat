@echo off
title P2 night agent - keep this window open
cd /d "%~dp0"
:again
.venv\Scripts\python agent.py
echo Agent stopped. Restarting in 30 seconds. Close this window to stop it for good.
timeout /t 30 /nobreak
goto again
