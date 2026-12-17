@echo off
cd /d "%~dp0"
echo Making the Python environment (one time)...
py -3 -m venv .venv || python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip telethon
echo.
echo Setting up the safe code box in Ubuntu (WSL). It may ask for your Ubuntu password.
wsl -d Ubuntu --exec bash -c "sudo apt-get update -y && sudo apt-get install -y python3 python3-pip && mkdir -p ~/p2sandbox/pkgs && python3 -m pip install --target ~/p2sandbox/pkgs numpy pandas scipy sympy requests beautifulsoup4 pillow"
echo.
echo Done. Next: set-gemini-key.bat (your own AI), renew-key.bat (AI Pipe backup), then login.bat.
pause
