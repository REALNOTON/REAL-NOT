import re
from collections import Counter
from typing import Iterable

GENERIC_PATTERNS = [re.compile(r"^(bot|soldier|recruit|enemy|player|vector)[_ -]?\d*$", re.I)]


def is_bot_like(name: str) -> bool:
    compact = name.strip().replace("#", "")
    return any(pattern.match(compact) for pattern in GENERIC_PATTERNS)


def estimate(names_by_upload: Iterable[Iterable[str]], lobby_capacity: int, upload_count: int, different_votes: int = 0) -> dict:
    all_names = [name for names in names_by_upload for name in names]
    counts = Counter(name.lower().strip() for name in all_names if name.strip())
    confirmed = sum(1 for name, count in counts.items() if count >= 2 and not is_bot_like(name))
    probable = sum(1 for name, count in counts.items() if count == 1 and not is_bot_like(name))
    suspected = sum(1 for name in counts if is_bot_like(name))
    known = confirmed + probable + suspected
    unknown = max(lobby_capacity - known, 0)
    confidence = min(0.95, 0.18 + upload_count * 0.14 + (known / max(lobby_capacity, 1)) * 0.45)
    confidence = max(0.05, confidence - different_votes * 0.08)
    return {
        "confirmed_humans": confirmed,
        "probable_humans": probable,
        "unknown": unknown,
        "suspected_bot_like": suspected,
        "confidence_score": round(confidence, 2),
    }
