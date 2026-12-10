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
    Esegue tutti e 3 i controlli.
    LIVE/OFFLINE viene assegnato solo con almeno 2 risposte concordi.
    None indica che non è stato possibile ottenere una maggioranza.
    """
    true_count = 0
    false_count = 0
    errors = []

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
                true_count += 1
            elif live is False:
                false_count += 1
            else:
                errors.append(f"Risposta inattesa: {live!r}")

        except asyncio.TimeoutError:
            error = f"Timeout dopo {CHECK_TIMEOUT_SECONDS} secondi"
            errors.append(error)
            print(f"[{name}] tentativo {attempt}/{MAX_ATTEMPTS}: {error}")
        except Exception as error:
            message = f"{type(error).__name__}: {error}"
            errors.append(message)
            print(f"[{name}] tentativo {attempt}/{MAX_ATTEMPTS}: {message}")

        if attempt < MAX_ATTEMPTS:
            await asyncio.sleep(RETRY_DELAY_SECONDS)

    print(
        f"[{name}] riepilogo: LIVE={true_count}, "
        f"OFFLINE={false_count}, errori={len(errors)}"
    )

    if true_count >= 2:
        return {"username": username, "live": True}

    if false_count >= 2:
        return {"username": username, "live": False}

    reason = "; ".join(errors) if errors else "Nessuna maggioranza nei 3 controlli"
    return {"username": username, "live": None, "error": reason}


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


