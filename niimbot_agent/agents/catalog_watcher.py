"""Ajan 1: Katalog & Fırsat Takip Ajanı.

niimbotturkiye.com üzerindeki yüksek indirimli ürünleri, yeni gelen modelleri
ve yüksek talep gören yazıcı+rulo kombinasyonlarını tespit ederek
İçerik Stratejisti Ajanı için öncelikli fırsat listesi üretir.
"""

from __future__ import annotations

from niimbot_agent.knowledge.catalog_store import CatalogStore
from niimbot_agent.models import CatalogOpportunity, ProductType


class CatalogWatcherAgent:
    def __init__(self, store: CatalogStore) -> None:
        self.store = store

    def detect_opportunities(self, limit: int = 5) -> list[CatalogOpportunity]:
        products = self.store.list_all(in_stock_only=True)
        opportunities: list[CatalogOpportunity] = []

        # 1. Yüksek indirimli yazıcılar (%18+)
        for p in products:
            if p.product_type == ProductType.PRINTER and p.discount_percent >= 18:
                opportunities.append(
                    CatalogOpportunity(
                        opportunity_type="high_discount",
                        sku=p.sku,
                        product_name=p.name,
                        summary=f"%{p.discount_percent} indirimde ({p.price_try:,.2f} TL)",
                        suggested_angle="Story + Reels kampanya vurgusu: 'Fiyat düşüşünü kaçırma' + DM'den 'LİNK' tetikleyicisi",
                        metadata={"price_try": p.price_try, "discount_percent": p.discount_percent},
                    )
                )

        # 2. Yeni gelen ürünler
        for p in products:
            if p.is_new and p.product_type == ProductType.PRINTER:
                if any(o.sku == p.sku for o in opportunities):
                    continue
                opportunities.append(
                    CatalogOpportunity(
                        opportunity_type="new_arrival",
                        sku=p.sku,
                        product_name=p.name,
                        summary=f"Yeni gelen model ({p.category}) — {p.price_try:,.2f} TL",
                        suggested_angle="Kutu açılımı / ilk baskı Reels + 'Hangi alanda kullanırsın?' anketli Story",
                        metadata={"category": p.category, "price_try": p.price_try},
                    )
                )

        # 3. Yazıcı + Şeffaf/Özel Rulo çapraz satış fırsatları
        b21_pro = next((p for p in products if p.series == "B21_PRO"), None)
        if b21_pro:
            consumables = self.store.find_compatible_consumables("B21_PRO")
            if consumables:
                opportunities.append(
                    CatalogOpportunity(
                        opportunity_type="trending_bundle",
                        sku=b21_pro.sku,
                        product_name=f"{b21_pro.name} + Uyumlu Şeffaf/Çift Renk Rulolar",
                        summary=f"B21 Pro için {len(consumables)} uyumlu rulo stokta",
                        suggested_angle="'B21S mi B21 Pro mu?' karşılaştırma Carousel + doğru rulo seçimi rehberi",
                        metadata={"compatible_count": len(consumables)},
                    )
                )

        return opportunities[:limit]
