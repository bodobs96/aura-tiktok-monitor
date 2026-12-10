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

MAX_ATTEMPTS = 3
CHECK_TIMEOUT_SECONDS = 30
RETRY_DELAY_SECONDS = 5


async def check_channel(name, username):
    """
    Controlla lo stato LIVE con tentativi ripetuti.
    True = LIVE, False = OFFLINE confermato dalla libreria,
    None = controllo non riuscito (errore/timeout).
    """
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        client = TikTokLiveClient(unique_id=f"@{username}")

        try:
            live = await asyncio.wait_for(
                client.is_live(),
                timeout=CHECK_TIMEOUT_SECONDS,
            )

            print(
                f"[{name}] tentativo {attempt}/{MAX_ATTEMPTS}: "
                f"is_live()={live!r} (tipo: {type(live).__name__})"
            )

            if live is True:
                return {"username": username, "live": True}

            if live is False:
                # Ritenta anche in caso di False: alcune risposte TikTok
                # possono essere temporanee o non aggiornate.
                if attempt < MAX_ATTEMPTS:
                    await asyncio.sleep(RETRY_DELAY_SECONDS)
                    continue
                return {"username": username, "live": False}

            last_error = f"Risposta inattesa: {live!r}"

        except asyncio.TimeoutError:
            last_error = f"Timeout dopo {CHECK_TIMEOUT_SECONDS} secondi"
            print(f"[{name}] tentativo {attempt}/{MAX_ATTEMPTS}: {last_error}")
        except Exception as error:
            last_error = f"{type(error).__name__}: {error}"
            print(f"[{name}] tentativo {attempt}/{MAX_ATTEMPTS}: {last_error}")

        if attempt < MAX_ATTEMPTS:
            await asyncio.sleep(RETRY_DELAY_SECONDS)

    print(f"[{name}] controllo non riuscito: {last_error}")
    return {"username": username, "live": None, "error": last_error}


async def main():
    results = {}

    for name, username in CHANNELS.items():
        results[name] = await check_channel(name, username)

    output = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "platform": "tiktok",
        "channels": results,
    }

    with open("status.json", "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())

