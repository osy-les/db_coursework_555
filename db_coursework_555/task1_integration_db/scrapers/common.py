from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Iterable, Optional
import json
import re

WS_RE = re.compile(r"\s+")
TRASH_WORDS = {"ноутбук", "ультрабук", "laptop", "notebook"}

def normalize_text(s: str) -> str:
    s = (s or "").strip().lower()
    s = s.replace("ё", "е")
    s = re.sub(r"[\[\]{}()]", " ", s)
    s = re.sub(r"[^0-9a-zа-я\s\-+./]", " ", s)
    s = WS_RE.sub(" ", s).strip()
    return s

def normalized_key(brand: str | None, model: str | None, title: str) -> str:
    if brand and model:
        return normalize_text(f"{brand} {model}")
    t = normalize_text(title)
    tokens = [x for x in t.split() if x not in TRASH_WORDS]
    return " ".join(tokens[:12])  # ограничение для стабильности

@dataclass
class OfferItem:
    source: str
    category: str
    raw_title: str
    brand: Optional[str]
    model: Optional[str]
    price: float
    currency: str
    source_url: str
    image_url: Optional[str] = None
    specs: dict | None = None

    def to_json(self) -> str:
        d = asdict(self)
        d["specs"] = d.get("specs") or {}
        return json.dumps(d, ensure_ascii=False)

def read_jsonl(path: str) -> Iterable[OfferItem]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            yield OfferItem(**obj)

def write_jsonl(path: str, items: Iterable[OfferItem]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for it in items:
            f.write(it.to_json() + "\n")
