# TDS P2 Telegram agent (free setup)

A night agent for TDS 2026-09 Project 2. It watches @tdsiitmbot and your P2 group on Telegram, solves tasks with
an AI model (code runs in a locked box), answers, checks the bot's reply, and retries. Shared by RianSenKatoch for
our P2 group; credit it if you use it, as the course asks.

Everything is free: AI Pipe is free for IITM students, Telegram's app ID is free, and it runs on your own laptop.

## Setup (about 30-40 minutes, once, on Windows)

1. **Python:** install it from python.org. On the first screen tick **"Add Python to PATH"**.
2. **Ubuntu (WSL), the locked box the agent runs code in:** open **PowerShell as administrator**, run
   `wsl --install -d Ubuntu`, restart the laptop, open "Ubuntu" from the Start menu once, and choose a username and password.
3. **Download this repo:** the green **Code** button, then **Download ZIP**. Unzip it somewhere easy, such as Documents.
4. **Double-click `setup.bat`.** It installs everything. Type your Ubuntu password if it asks.
5. **AI key:** log in at **aipipe.org** with your IITM Google account and copy your token. Double-click `renew-key.bat`
   and paste it (it stays invisible). The token lasts about a week, so repeat this step when it runs out.
   Optional, a second free AI: make a key at aistudio.google.com and save it as the user environment variable `GEMINI_API_KEY`.
6. **Telegram app ID:** log in at **my.telegram.org**, go to "API development tools" and create an app (any name).
   Keep the page open.
7. **Double-click `login.bat`.** Paste the `api_id` and `api_hash` from step 6, then your phone number and the code
   Telegram sends you. Pick our P2 group from the list.
8. **Double-click `start-agent.bat`.** Leave that window open.

## Every night

- Keep the laptop **on, plugged in and awake** (Settings > Power: "Sleep: never" when plugged in), with the
  `start-agent.bat` window open.
- In Telegram **Saved Messages**, write `agent status`, `agent pause` or `agent resume` to control it.
  It also writes notes there when it starts and finishes a task.

## Safety

- Run **only one copy** per Telegram account.
- Never share the folder `C:\Users\<you>\.p2-agent`. It holds your Telegram login.
- Never paste your api_hash, Telegram code or AI token into any chat.
- Team games (like Agent Relay) need **every** member's agent running, so keep yours on at night.
