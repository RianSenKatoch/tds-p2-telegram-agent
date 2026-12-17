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
5. **AI keys: your own first, AI Pipe as backup.**
   - **Your own AI (used first):** a free **Google Gemini API key**. Go to **aistudio.google.com**, sign in, click
     **Get API key**, then **Create API key**, and copy it. Double-click `set-gemini-key.bat` and paste it (it stays invisible).
     Note: a ChatGPT, Gemini or Claude app subscription cannot be plugged into an agent. Only an API key works, and Gemini's is free.
   - **Backup: AI Pipe**, free for IITM students. Log in at **aipipe.org** with your IITM Google account and copy your token.
     Double-click `renew-key.bat` and paste it. It lasts about a week, so repeat this when it runs out.
   - If Gemini fails or runs out, the agent switches to AI Pipe by itself.
6. **Telegram app ID:** log in at **my.telegram.org**, go to "API development tools" and create an app (any name).
   Keep the page open.
7. **Double-click `login.bat`.** Paste the `api_id` and `api_hash` from step 6, then your phone number and the code
   Telegram sends you. Pick our P2 group from the list.
8. **Double-click `start-agent.bat`.** Leave that window open.

## Use your own AI subscription (strongest option)

The agent tries the AIs in `config.json` > `models` in order, skips any that are not set up, and falls back to the next.
The order is: Claude (your own subscription), then Gemini (your free key), then AI Pipe (backup).

- **Claude Pro or Max:** install Claude Code (the official one-line installer from Anthropic's docs), run `claude` once
  in a terminal and log in with your Claude account. That's all: the agent finds it and uses Claude Sonnet first.
- **ChatGPT Plus or Pro:** an app subscription has no API key, but OpenAI's **Codex CLI** logs in with your ChatGPT account.
  Ask your AI assistant to: "add a `codex` place to llm.py modeled on the `claude()` function. Run `codex exec` with the
  conversation and the tool list, ask for JSON {calls:[{name, arguments}]} only, parse it into OpenAI-style tool_calls,
  and put `codex:<model>` first in config.json models." Test it with one task before relying on it.
- **Gemini (free, or Google AI Pro):** the free API key from step 5 already works. For your Google AI Pro subscription,
  the same can be done with the **Gemini CLI** (`gemini -p`), as above.
- **Nothing paid:** the free Gemini key plus AI Pipe works well.

Never paste a key or login code into a chat with an AI assistant; type them only into the windows the scripts open.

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
