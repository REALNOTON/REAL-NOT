import hashlib
from datetime import datetime, timedelta
from typing import Iterable, Optional

from .privacy import normalize_name


def round_time_to_5min(value: Optional[datetime]) -> str:
    if not value:
        return "unknown-time"
    rounded = value - timedelta(minutes=value.minute % 5, seconds=value.second, microseconds=value.microsecond)
    return rounded.isoformat(timespec="minutes")


def make_fingerprint(match_time: Optional[datetime], game: str, mode: str, map_name: str, names: Iterable[str]) -> str:
    key_names = sorted({normalize_name(n) for n in names if n.strip()})[:12]
    raw = "|".join([
        round_time_to_5min(match_time),
        game.lower().strip(),
        mode.lower().strip(),
        map_name.lower().strip(),
        ",".join(key_names),
    ])
    return hashlib.sha256(raw.encode()).hexdigest()


def room_code(map_name: str, region: str, match_time: Optional[datetime], fingerprint: str) -> str:
    map_part = (map_name or "LOBBY").upper().replace(" ", "")[:8] or "LOBBY"
    region_part = (region or "GLOBAL").upper().replace(" ", "")[:6] or "GLOBAL"
    time_part = match_time.strftime("%H%M") if match_time else "TIME"
    return f"RN-{map_part}-{region_part}-{time_part}-{fingerprint[:4].upper()}"
