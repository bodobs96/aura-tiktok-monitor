
import asyncio
import json
from datetime import datetime, timezone
from TikTokLive import TikTokLiveClient

CHANNELS = {
    "RAZZ": "mikeytv00",
    "PEPPE": "zafiracod",
    "ITSFLAM": "itsflam",
    "KETCH": "ketch.wz",
}

async def check_channel(name, username):
    client = TikTokLiveClient(unique_id=f"@{username}")

    try:
        live = await asyncio.wait_for(client.is_live(), timeout=30)
        print(f"{name} (@{username}): {'LIVE' if live else 'OFFLINE'}")
        return {
            "username": username,
            "live": bool(live)
        }
    except Exception as error:
        print(f"Errore controllo {name}: {error}")
        return {
            "username": username,
            "live": None
        }

async def main():
    results = {}

    for name, username in CHANNELS.items():
        results[name] = await check_channel(name, username)

    output = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "platform": "tiktok",
        "channels": results
    }

    with open("status.json", "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print(json.dumps(output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(main())
