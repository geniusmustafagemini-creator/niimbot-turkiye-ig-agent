"""Ajan 3: İçerik Stratejisti & Metin Yazarı Ajanı.

niimbotturkiye.com ürün kataloğu ve Katalog Takip Ajanı'nın bulduğu fırsatlara göre
haftalık Instagram Reels, Carousel ve Story taslakları üretir.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone

from niimbot_agent.knowledge.catalog_store import CatalogStore
from niimbot_agent.knowledge.compatibility import PRINTER_SPECS
from niimbot_agent.llm.client import LLMClient
from niimbot_agent.models import (
    CatalogOpportunity,
    ContentDraft,
    ContentFormat,
    Product,
)

STRATEGIST_SYSTEM_PROMPT = """Sen @niimbot.turkiye (Niimbot Türkiye Yetkili Distribütörü) için çalışan kıdemli Instagram içerik stratejistisin.
Hedef kitle:
1) Ev/mutfak düzeni ve organizasyon meraklıları
2) Küçük işletmeler, butikler, kozmetik/parfüm/mum üreticileri, kuyumcular
3) Ofis, IT/kablo düzeni ve e-ticaret satıcıları

Kurallar:
- Teknik gerçeklere %100 sadık kal (Direkt termal = siyah baskı; M2_H/N1 = renkli ribon; B4 = kargo etiketi).
- Yorum tetikleyici güçlü bir CTA ekle (ör. "Yoruma 'LİNK' yaz, güncel fiyat ve uyumlu rulo rehberini DM'den gönderelim").
- Çıktıyı SADECE geçerli JSON formatında döndür: {"title", "hook", "caption", "slides_or_scenes", "hashtags", "cta"}.
"""


class ContentStrategistAgent:
    def __init__(self, store: CatalogStore, llm: LLMClient) -> None:
        self.store = store
        self.llm = llm

    def generate_draft_for_opportunity(
        self,
        opportunity: CatalogOpportunity,
        fmt: ContentFormat = ContentFormat.CAROUSEL,
        days_from_now: int = 1,
    ) -> ContentDraft:
        product = self.store.get_by_sku(opportunity.sku)
        if not product:
            all_products = self.store.list_all(in_stock_only=True)
            product = all_products[0]

        consumables = self.store.find_compatible_consumables(product.series)[:2]
        utm_url = self.store.build_utm_url(
            product.url,
            campaign=f"ig_{fmt.value}_{opportunity.opportunity_type}",
            content=product.sku.lower(),
        )
        scheduled_at = (
            datetime.now(timezone.utc) + timedelta(days=days_from_now)
        ).replace(hour=16, minute=30, second=0, microsecond=0).isoformat()

        if self.llm.is_live:
            ai_draft = self._try_llm_draft(product, consumables, opportunity, fmt, utm_url, scheduled_at)
            if ai_draft:
                return ai_draft

        return self._build_template_draft(product, consumables, opportunity, fmt, utm_url, scheduled_at)

    def generate_weekly_plan(self, opportunities: list[CatalogOpportunity]) -> list[ContentDraft]:
        """Haftalık dengeli format dağılımı (Carousel, Reels, Story) üretir."""
        format_cycle = [ContentFormat.CAROUSEL, ContentFormat.REELS, ContentFormat.STORY]
        drafts: list[ContentDraft] = []
        for idx, opp in enumerate(opportunities[:3]):
            fmt = format_cycle[idx % len(format_cycle)]
            drafts.append(self.generate_draft_for_opportunity(opp, fmt=fmt, days_from_now=idx + 1))
        return drafts

    def _try_llm_draft(
        self,
        product: Product,
        consumables: list[Product],
        opportunity: CatalogOpportunity,
        fmt: ContentFormat,
        utm_url: str,
        scheduled_at: str,
    ) -> ContentDraft | None:
        spec = PRINTER_SPECS.get(product.series)
        prompt = (
            f"Format: {fmt.value}\n"
            f"Fırsat: {opportunity.opportunity_type} — {opportunity.summary}\n"
            f"Önerilen Açı: {opportunity.suggested_angle}\n"
            f"Ürün: {product.name} | Fiyat: {product.price_try:.2f} TL | İndirim: %{product.discount_percent}\n"
            f"Teknik: {spec.print_tech if spec else '-'}, {spec.width_range_mm if spec else '-'}, {spec.color_note if spec else '-'}\n"
            f"Uyumlu Rulolar: {[c.name for c in consumables]}\n"
            f"UTM Link: {utm_url}"
        )
        raw = self.llm.generate_text(STRATEGIST_SYSTEM_PROMPT, prompt, temperature=0.6)
        if not raw:
            return None

        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return None
        try:
            data = json.loads(match.group(0))
            return ContentDraft(
                format=fmt,
                title=str(data["title"]),
                hook=str(data["hook"]),
                caption=str(data["caption"]),
                slides_or_scenes=[str(s) for s in data.get("slides_or_scenes", [])],
                hashtags=[str(h) for h in data.get("hashtags", [])],
                cta=str(data.get("cta", "Yoruma 'LİNK' yazın, DM'den iletelim!")),
                featured_skus=[product.sku] + [c.sku for c in consumables[:1]],
                product_url_with_utm=utm_url,
                scheduled_for=scheduled_at,
            )
        except (ValueError, KeyError, TypeError):
            return None

    @staticmethod
    def _build_template_draft(
        product: Product,
        consumables: list[Product],
        opportunity: CatalogOpportunity,
        fmt: ContentFormat,
        utm_url: str,
        scheduled_at: str,
    ) -> ContentDraft:
        spec = PRINTER_SPECS.get(product.series)
        roll_names = ", ".join(c.name.split("İçin")[0].strip() for c in consumables) or "orijinal Niimbot etiket ruloları"
        short_model = spec.display_name if spec else product.series

        if fmt == ContentFormat.REELS:
            hook = f"3 saniyede mürekkepsiz profesyonel etiket: {short_model} ile tanışın!"
            slides = [
                f"Sahne 1 (0-3 sn): Kanca — '{hook}' + cihazdan etiket çıkış yakın çekimi",
                f"Sahne 2 (3-8 sn): Mobil uygulamadan şablon seçimi (barkod, QR veya şık font)",
                f"Sahne 3 (8-14 sn): {spec.width_range_mm if spec else '20-50 mm'} baskı netliği ve su/yağ dayanımı testi",
                f"Sahne 4 (14-20 sn): {opportunity.summary} + Türkiye Yetkili Distribütörü garantisi ve 1 iş gününde kargo",
                "Sahne 5 (20-25 sn): CTA — 'Yoruma LİNK yaz, güncel fiyat + uyumlu rulo listesini DM'den gönderelim!'",
            ]
            title = f"{short_model} Hızlı Kullanım Reels"
        elif fmt == ContentFormat.STORY:
            hook = f"Bugünün Fırsatı: {short_model} — {opportunity.summary}"
            slides = [
                f"Story 1: Ürün görseli + '{opportunity.summary}' etiketi + Anket ('Ev düzeni mi? İşletme mi?')",
                f"Story 2: Teknik özet — {spec.print_tech if spec else 'Termal baskı'} | {spec.width_range_mm if spec else ''}",
                f"Story 3: Link Sticker → niimbotturkiye.com (1 iş gününde kargo & resmi distribütör garantisi)",
            ]
            title = f"{short_model} Kampanya Story Serisi"
        else:
            hook = f"Yanlış etiket makinesi almayın: {short_model} kimler için ideal?"
            slides = [
                f"Slayt 1 (Kapak): {hook}",
                f"Slayt 2 (Teknoloji): {spec.print_tech if spec else 'Direkt Termal'} — {spec.color_note if spec else ''}",
                f"Slayt 3 (Kullanım Alanları): {', '.join(product.use_cases[:4])}",
                f"Slayt 4 (Uyumlu Rulolar): {roll_names} (NFC çipli %100 orijinal Niimbot ruloları)",
                f"Slayt 5 (Fırsat & Güvence): {opportunity.summary} | Resmi Türkiye garantisi + 1 iş gününde kargo",
            ]
            title = f"{short_model} Seçim & Uyumluluk Rehberi"

        cta = "Yoruma 'LİNK' yazın, güncel fiyat ve bu cihazla uyumlu rulo listesini anında DM'den gönderelim!"
        caption = (
            f"{hook}\n\n"
            f"{product.name} ile mürekkep ve kartuş derdi olmadan saniyeler içinde düzenli ve dayanıklı etiketler hazırlayın.\n"
            f"• Teknoloji: {spec.print_tech if spec else 'Termal Baskı'}\n"
            f"• Öne çıkanlar: {' | '.join(product.highlights[:3])}\n"
            f"• Yetkili Distribütör: niimbotturkiye.com (1 iş gününde kargoya teslim)\n\n"
            f"{cta}\n\n"
            f"Hızlı incele: {utm_url}"
        )

        hashtags = [
            "#NiimbotTurkiye",
            "#Niimbot",
            f"#Niimbot{product.series.replace('_', '')}",
            "#EtiketMakinesi",
            "#TermalYazici",
            "#KucukIsletme",
            "#EvDuzeni",
            "#Organizasyon",
        ]

        return ContentDraft(
            format=fmt,
            title=title,
            hook=hook,
            caption=caption,
            slides_or_scenes=slides,
            hashtags=hashtags,
            cta=cta,
            featured_skus=[product.sku] + [c.sku for c in consumables[:1]],
            product_url_with_utm=utm_url,
            scheduled_for=scheduled_at,
        )
