import os

from dotenv import load_dotenv

load_dotenv()

def _required_env(name: str) -> str:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        raise SystemExit(f"FATAL: Missing required environment variable `{name}`.")
    return value


def _required_int_env(name: str) -> int:
    value = _required_env(name)
    try:
        return int(value)
    except ValueError as exc:
        raise SystemExit(f"FATAL: Environment variable `{name}` must be an integer.") from exc


def _optional_env(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


API_ID = _required_int_env("API_ID")
API_HASH = _required_env("API_HASH")

BOT_TOKEN = _required_env("BOT_TOKEN")
STRING_SESSION = _required_env("STRING_SESSION")
MONGO_URI = _required_env("MONGO_URI")
MONGO_DB_NAME = _optional_env("MONGO_DB_NAME", "tg_bridge_calls")

OWNER_ID = _required_int_env("OWNER_ID")
LOGGER_ID = _required_int_env("LOGGER_ID")

SUPPORT_CHANNEL = _optional_env("SUPPORT_CHANNEL", "https://t.me/TwsAssociation")
SUPPORT_GROUP = _optional_env("SUPPORT_GROUP", "https://t.me/TwsSupportGroup")
START_IMAGE = os.getenv("START_IMAGE", "").strip() or None

# Agar lag ho toh ye lagao, quality me jyada farq nahi dikhega aur stream makkhan chalegi
AUDIO_BITRATE = 128000
AUDIO_CHANNELS = 2
