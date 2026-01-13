from __future__ import annotations
import argparse
import os
from typing import Iterable

from sqlalchemy import text, select
from sqlalchemy.orm import Session

from app.db import SessionLocal, engine
from app import models
from scrapers.common import OfferItem, normalized_key
from scrapers.offline import scrape_offline

from pipeline.dedupe import is_same_product

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

OFFLINE_SOURCES = {
    "catalog-a": os.path.join("data", "catalog_a.jsonl"),
    "catalog-b": os.path.join("data", "catalog_b.jsonl"),
    "catalog-c": os.path.join("data", "catalog_c.jsonl"),
}


def ensure_schema():
    schema_path = os.path.join(os.path.dirname(__file__), "..", "sql", "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        sql = f.read()
    with engine.begin() as conn:
        conn.execute(text(sql))

def get_or_create_source(db: Session, name: str) -> models.Source:
    src = db.execute(select(models.Source).where(models.Source.name == name)).scalar_one_or_none()
    if src:
        return src
    src = models.Source(name=name, base_url=None)
    db.add(src)
    db.flush()
    return src

def find_product_candidate(db: Session, category: str, key: str) -> models.Product | None:
    stmt = select(models.Product).where(models.Product.category == category, models.Product.normalized_key == key)
    return db.execute(stmt).scalar_one_or_none()

def load_items(db: Session, items: Iterable[OfferItem]):
    for it in items:
        src = get_or_create_source(db, it.source)
        key = normalized_key(it.brand, it.model, it.raw_title)
        product = find_product_candidate(db, it.category, key)

        # fallback: если ключ совпал по нормализации, но заголовки «слишком разные» — создаём отдельный продукт
        if product and not is_same_product(product.canonical_name, it.raw_title):
            product = None

        if not product:
            product = models.Product(
                category=it.category,
                canonical_name=it.raw_title,
                brand=it.brand,
                model=it.model,
                normalized_key=key,
                specs=it.specs or {},
            )
            db.add(product)
            db.flush()

        offer = models.Offer(
            product_id=product.id,
            source_id=src.id,
            source_url=it.source_url,
            image_url=it.image_url,
            raw_title=it.raw_title,
            price=it.price,
            currency=it.currency or "RUB",
        )
        db.add(offer)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="использовать data/*.jsonl вместо реального парсинга")
    args = parser.parse_args()

    ensure_schema()

    with SessionLocal() as db:
        if args.offline:
            for src, rel in OFFLINE_SOURCES.items():
                path = os.path.join(os.path.dirname(__file__), "..", rel)
                items = list(scrape_offline(path))
                load_items(db, items)
                db.commit()
                print(f"[offline] {src}: loaded {len(items)} offers")
        else:
            raise SystemExit("Online парсинг — в этой заготовке. См. scrapers/sources/*.py и настройте URL категории.")

if __name__ == "__main__":
    main()
