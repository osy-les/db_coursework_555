
-- Интеграционная база данных (PostgreSQL)

CREATE TABLE IF NOT EXISTS sources (
  id            SERIAL PRIMARY KEY,
  name          TEXT NOT NULL UNIQUE,
  base_url      TEXT
);

CREATE TABLE IF NOT EXISTS products (
  id             BIGSERIAL PRIMARY KEY,
  category       TEXT NOT NULL,
  canonical_name TEXT NOT NULL,
  brand          TEXT,
  model          TEXT,
  normalized_key TEXT NOT NULL,
  specs          JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_products_category_key
  ON products (category, normalized_key);

CREATE TABLE IF NOT EXISTS offers (
  id          BIGSERIAL PRIMARY KEY,
  product_id  BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  source_id   INT NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
  source_url  TEXT NOT NULL,
  image_url   TEXT,
  raw_title   TEXT NOT NULL,
  price       NUMERIC(12,2) NOT NULL,
  currency    TEXT NOT NULL DEFAULT 'RUB',
  scraped_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_offers_product_price
  ON offers (product_id, price);

CREATE INDEX IF NOT EXISTS ix_offers_source
  ON offers (source_id);

CREATE INDEX IF NOT EXISTS ix_products_canonical_name
  ON products USING gin (to_tsvector('russian', canonical_name));
