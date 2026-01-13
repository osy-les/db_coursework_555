from __future__ import annotations
from dataclasses import dataclass
from difflib import SequenceMatcher
import re
from typing import Iterable

WORD_RE = re.compile(r"[0-9a-zа-я+./-]{2,}", re.IGNORECASE)

def tokens(s: str) -> set[str]:
    return set(WORD_RE.findall((s or "").lower().replace("ё","е")))

def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0

def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()

@dataclass
class DedupeDecision:
    keep_existing: bool
    reason: str

def is_same_product(title_a: str, title_b: str, threshold: float = 0.84) -> bool:
    ta, tb = tokens(title_a), tokens(title_b)
    if jaccard(ta, tb) < 0.55:
        return False
    return similarity(title_a.lower(), title_b.lower()) >= threshold
