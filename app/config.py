import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

def _csv_ints(value: str) -> set[int]:
    result = set()
    for item in value.split(","):
        item = item.strip()
        if item:
            try:
                result.add(int(item))
            except ValueError as exc:
                raise ValueError(f"ADMIN_IDS contains a non-integer value: {item}") from exc
    return result

@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_ids: set[int]
    database_url: str
    midtrans_server_key: str
    midtrans_is_production: bool
    medanpedia_api_url: str
    medanpedia_api_key: str

def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is missing. Copy .env.example to .env and configure it.")
    return Settings(
        bot_token=token,
        admin_ids=_csv_ints(os.getenv("ADMIN_IDS", "")),
        database_url=os.getenv("DATABASE_URL", "").strip(),
        midtrans_server_key=os.getenv("MIDTRANS_SERVER_KEY", "").strip(),
        midtrans_is_production=os.getenv("MIDTRANS_IS_PRODUCTION", "false").lower() == "true",
        medanpedia_api_url=os.getenv("MEDANPEDIA_API_URL", "https://medanpedia.id/api").strip(),
        medanpedia_api_key=os.getenv("MEDANPEDIA_API_KEY", "").strip(),
    )
