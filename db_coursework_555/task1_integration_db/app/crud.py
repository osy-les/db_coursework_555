from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app import models

def search_products(db: Session, q: str, limit: int = 50):
    q = (q or "").strip()
    if not q:
        stmt = (
            select(models.Product, func.min(models.Offer.price).label("min_price"))
            .join(models.Offer, models.Offer.product_id == models.Product.id)
            .group_by(models.Product.id)
            .order_by(func.min(models.Offer.price))
            .limit(limit)
        )
        return db.execute(stmt).all()

    # Используем ILIKE для более гибкого поиска, если full-text search не работает
    # Пробуем сначала full-text search
    try:
        ts = func.plainto_tsquery("russian", q)
        stmt = (
            select(models.Product, func.min(models.Offer.price).label("min_price"))
            .join(models.Offer, models.Offer.product_id == models.Product.id)
            .where(func.to_tsvector("russian", models.Product.canonical_name).op("@@")(ts))
            .group_by(models.Product.id)
            .order_by(func.min(models.Offer.price))
            .limit(limit)
        )
        result = db.execute(stmt).all()
        if result:
            return result
    except Exception:
        pass
    
    # Fallback на ILIKE поиск
    search_pattern = f"%{q}%"
    stmt = (
        select(models.Product, func.min(models.Offer.price).label("min_price"))
        .join(models.Offer, models.Offer.product_id == models.Product.id)
        .where(
            (models.Product.canonical_name.ilike(search_pattern)) |
            (models.Product.brand.ilike(search_pattern)) |
            (models.Product.model.ilike(search_pattern))
        )
        .group_by(models.Product.id)
        .order_by(func.min(models.Offer.price))
        .limit(limit)
    )
    return db.execute(stmt).all()

def get_product(db: Session, product_id: int):
    return db.get(models.Product, product_id)

def get_offers(db: Session, product_id: int):
    stmt = (
        select(models.Offer, models.Source.name)
        .join(models.Source, models.Source.id == models.Offer.source_id)
        .where(models.Offer.product_id == product_id)
        .order_by(models.Offer.price)
    )
    return db.execute(stmt).all()
