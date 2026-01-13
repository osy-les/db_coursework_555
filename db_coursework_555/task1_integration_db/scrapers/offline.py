from __future__ import annotations
from typing import Iterable
from scrapers.common import OfferItem, read_jsonl

def scrape_offline(data_path: str) -> Iterable[OfferItem]:
    yield from read_jsonl(data_path)
