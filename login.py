"""One-time Telegram login. Run it yourself in a terminal; never paste the code anywhere else."""
import asyncio
import getpass
import json

from common import HOME, SECRETS, SESSION, STATE
from telethon import TelegramClient, utils


async def main():
    HOME.mkdir(exist_ok=True)
    if SECRETS.exists():
        s = json.loads(SECRETS.read_text())
    else:
        print("From https://my.telegram.org -> API development tools:")
        s = {"api_id": int(input("  api_id (a number): ").strip()),
             "api_hash": getpass.getpass("  api_hash (hidden while you paste): ").strip()}
    client = TelegramClient(str(SESSION), s["api_id"], s["api_hash"])
    # Telethon asks here for the phone number, the code Telegram sends, and the 2-step password if set.
    await client.start(password=lambda: getpass.getpass("  Telegram 2-step password (hidden): "))
    if "group_id" not in s:
        groups = [d async for d in client.iter_dialogs() if d.is_group]
        likely = [d for d in groups if "P2" in d.name or "GRP_TDS" in d.name] or groups
        for i, d in enumerate(likely, 1):
            print(f"  {i}. {d.name}")
        pick = int(input("Number of your P2 group: "))
        s["group_id"] = utils.get_peer_id(likely[pick - 1].entity)
    SECRETS.write_text(json.dumps(s))
    STATE.unlink(missing_ok=True)  # start fresh: old messages are never answered
    me = await client.get_me()
    print(f"\nLogged in as {me.first_name}. Now double-click start-agent.bat")
    await client.disconnect()


asyncio.run(main())
