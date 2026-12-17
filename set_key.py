"""Save a new AI Pipe key on this laptop. The key stays hidden while you paste it."""
import getpass
import subprocess

from agent import key_hours_left

key = getpass.getpass("Paste the AI Pipe key (it stays invisible), then press Enter: ").strip()
left = key_hours_left(key)
if key.count(".") != 2 or left <= 0 or left == 9999:
    print("That does not look like a valid, unexpired key. Nothing was changed.")
else:
    ps = "[Environment]::SetEnvironmentVariable('AIPIPE_TOKEN',[Console]::In.ReadLine(),'User')"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=key, text=True, check=True)
    print(f"Saved. It works for about {left / 24:.1f} days.")
