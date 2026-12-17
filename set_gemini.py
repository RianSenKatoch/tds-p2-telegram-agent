"""Save your own Google Gemini API key (from aistudio.google.com) on this laptop. It stays hidden while you paste it."""
import getpass
import subprocess

key = getpass.getpass("Paste the Gemini API key (it stays invisible), then press Enter: ").strip()
if not key.startswith("AIza") or len(key) < 30:
    print("That does not look like a Gemini API key (it should start with AIza). Nothing was changed.")
else:
    ps = "[Environment]::SetEnvironmentVariable('GEMINI_API_KEY',[Console]::In.ReadLine(),'User')"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=key, text=True, check=True)
    print("Saved. The agent uses Gemini first, and AI Pipe as the backup.")
