"""SQLite tabanlı ürün kataloğu deposu, arama ve UTM link üretici."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from niimbot_agent.models import Product, ProductType


class CatalogStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    series TEXT NOT NULL,
                    product_type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price_try REAL NOT NULL,
                    discount_percent INTEGER NOT NULL DEFAULT 0,
                    in_stock INTEGER NOT NULL DEFAULT 1,
                    stock_qty INTEGER NOT NULL DEFAULT 0,
                    is_new INTEGER NOT NULL DEFAULT 0,
                    is_trending INTEGER NOT NULL DEFAULT 0,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def upsert_products(self, products: list[Product]) -> int:
        with self._connect() as conn:
            for p in products:
                conn.execute(
                    """
                    INSERT INTO products (
                        sku, name, series, product_type, category,
                        price_try, discount_percent, in_stock, stock_qty,
                        is_new, is_trending, payload_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(sku) DO UPDATE SET
                        name=excluded.name,
                        series=excluded.series,
                        product_type=excluded.product_type,
                        category=excluded.category,
                        price_try=excluded.price_try,
                        discount_percent=excluded.discount_percent,
                        in_stock=excluded.in_stock,
                        stock_qty=excluded.stock_qty,
                        is_new=excluded.is_new,
                        is_trending=excluded.is_trending,
                        payload_json=excluded.payload_json,
                        updated_at=excluded.updated_at
                    """,
                    (
                        p.sku,
                        p.name,
                        p.series,
                        p.product_type.value,
                        p.category,
                        p.price_try,
                        p.discount_percent,
                        1 if p.in_stock else 0,
                        p.stock_qty,
                        1 if p.is_new else 0,
                        1 if p.is_trending else 0,
                        p.model_dump_json(),
                        p.updated_at,
                    ),
                )
        return len(products)

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS c FROM products").fetchone()
            return int(row["c"]) if row else 0

    def list_all(self, in_stock_only: bool = False) -> list[Product]:
        query = "SELECT payload_json FROM products"
        if in_stock_only:
            query += " WHERE in_stock = 1"
        query += " ORDER BY is_trending DESC, discount_percent DESC, name ASC"
        with self._connect() as conn:
            rows = conn.execute(query).fetchall()
        return [Product.model_validate_json(r["payload_json"]) for r in rows]

    def get_by_sku(self, sku: str) -> Product | None:
        with self._connect() as conn:
            row = conn.execute("SELECT payload_json FROM products WHERE sku = ?", (sku,)).fetchone()
        return Product.model_validate_json(row["payload_json"]) if row else None

    def find_by_series(self, series_list: list[str], in_stock_only: bool = True) -> list[Product]:
        if not series_list:
            return []
        placeholders = ",".join("?" for _ in series_list)
        sql = f"SELECT payload_json FROM products WHERE series IN ({placeholders})"
        if in_stock_only:
            sql += " AND in_stock = 1"
        with self._connect() as conn:
            rows = conn.execute(sql, series_list).fetchall()
        order = {series: idx for idx, series in enumerate(series_list)}
        products = [Product.model_validate_json(r["payload_json"]) for r in rows]
        products.sort(key=lambda p: (order.get(p.series, 999), not p.is_trending, -p.discount_percent))
        return products

    def find_compatible_consumables(self, printer_series: str) -> list[Product]:
        """Bir yazıcı serisiyle uyumlu stoktaki etiket/ribonları döndürür."""
        results: list[Product] = []
        for product in self.list_all(in_stock_only=True):
            if product.product_type in (ProductType.LABEL_ROLL, ProductType.RIBBON):
                if printer_series.upper() in [s.upper() for s in product.compatible_series]:
                    results.append(product)
        return results

    def search(self, query: str, limit: int = 5) -> list[Product]:
        """Türkçe/anahtar kelime duyarlı basit skorlamalı katalog araması."""
        from niimbot_agent.text_utils import turkish_lower

        tokens = [t.strip() for t in turkish_lower(query).split() if len(t.strip()) >= 2]
        if not tokens:
            return self.list_all(in_stock_only=True)[:limit]

        scored: list[tuple[int, Product]] = []
        for product in self.list_all(in_stock_only=True):
            haystack = turkish_lower(
                " ".join(
                    [
                        product.sku,
                        product.name,
                        product.series,
                        product.category,
                        " ".join(product.use_cases),
                        " ".join(product.highlights),
                        json.dumps(product.compatible_series, ensure_ascii=False),
                    ]
                )
            )
            name_low = turkish_lower(product.name)
            series_low = turkish_lower(product.series)
            score = sum(3 if tok in name_low or tok in series_low else 1 for tok in tokens if tok in haystack)
            if score > 0:
                scored.append((score, product))

        scored.sort(key=lambda item: (item[0], item[1].is_trending, item[1].discount_percent), reverse=True)
        return [p for _, p in scored[:limit]]

    @staticmethod
    def build_utm_url(
        url: str,
        campaign: str,
        source: str = "instagram",
        medium: str = "ai_agent",
        content: str | None = None,
    ) -> str:
        parsed = urlparse(url)
        params = dict(parse_qsl(parsed.query))
        params["utm_source"] = source
        params["utm_medium"] = medium
        params["utm_campaign"] = campaign
        if content:
            params["utm_content"] = content
        return urlunparse(parsed._replace(query=urlencode(params)))
