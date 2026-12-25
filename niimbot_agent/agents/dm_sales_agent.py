"""Ajan 2: DM & Yorum Satış / Destek Ajanı.

Katı uyumluluk kuralları + canlı katalog + KVKK & insan devri korumalarıyla
@niimbot.turkiye DM ve yorumlarına doğru, hızlı, satış odaklı yanıt üretir.
"""

from __future__ import annotations

import re

from niimbot_agent.knowledge.catalog_store import CatalogStore
from niimbot_agent.knowledge.compatibility import (
    GLOBAL_POLICY_FACTS,
    PRINTER_SPECS,
    recommend_printer_series_for_need,
)
from niimbot_agent.llm.client import LLMClient
from niimbot_agent.models import DMIncomingMessage, DMIntent, DMResponse, Product
from niimbot_agent.text_utils import turkish_lower

KVKK_PHONE_RE = re.compile(r"(?:\+90|0)?\s*5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}")
KVKK_TCKN_RE = re.compile(r"\b[1-9]\d{10}\b")

SYSTEM_PROMPT = """Sen @niimbot.turkiye (niimbotturkiye.com - Türkiye Yetkili Distribütörü) resmi Instagram satış ve destek asistanısın.
Kurallar:
1. SADECE sana verilen Katalog ve Teknik Kurallar bağlamındaki bilgilere dayan; asla fiyat, özellik veya uyumluluk uydurma.
2. Direkt termal cihazlar (D11, B1, B21S) SADECE siyah baskı yapar. B21 Pro özel ruloyla kırmızı+siyah; M2_H ve N1 renkli ribonla renkli baskı yapar.
3. Kargo etiketi (100x150 mm) SADECE B4 modeli içindir; B1/B21S/B21 Pro kargo etiketi basmaz (en fazla 50 mm).
4. Orijinal NFC çipli Niimbot ruloları gerektiğini nazikçe ve şeffafça belirt.
5. Yanıtların samimi, net, kısa (en fazla 4-5 cümle), Türkçe ve satın almaya yönlendirici olsun. Verilen UTM linkini mutlaka paylaş.
"""


class DMSalesAgent:
    def __init__(self, store: CatalogStore, llm: LLMClient) -> None:
        self.store = store
        self.llm = llm

    def handle_message(self, msg: DMIncomingMessage) -> DMResponse:
        text = msg.text.strip()
        lower = turkish_lower(text)

        # 1. KVKK hassas veri kontrolü (telefon / TCKN paylaşıldıysa)
        has_pii = bool(KVKK_PHONE_RE.search(text) or KVKK_TCKN_RE.search(text))

        # 2. Eskalasyon kontrolü (sipariş/iade/arıza/şikayet/kurumsal toplu alım)
        if any(
            k in lower
            for k in (
                "siparişim",
                "siparisim",
                "kargom nerede",
                "iade",
                "değişim",
                "degisim",
                "arızalı",
                "arizali",
                "bozuk",
                "garanti",
                "fatura",
                "şikayet",
                "sikayet",
            )
        ):
            return DMResponse(
                intent=DMIntent.ESCALATION_SUPPORT,
                reply_text=(
                    "Merhaba, sipariş/garanti talebinizi öncelikli olarak müşteri destek ekibimize aktardım. "
                    "KVKK gereği buradan kişisel bilgilerinizi paylaşmanıza gerek yok; ekibimiz en kısa sürede "
                    "sizinle ilgilenecek. Dilerseniz 0212 481 0055 veya info@niimbotturkiye.com üzerinden de ulaşabilirsiniz."
                ),
                needs_human_handoff=True,
                handoff_reason="Sipariş/iade/garanti/arıza talebi — müşteri temsilcisi devri gerekli",
                kvkk_warning_triggered=has_pii,
                confidence=0.98,
            )

        if any(k in lower for k in ("toptan", "kurumsal", "bayilik", "teklif", "50 adet", "100 adet")):
            return DMResponse(
                intent=DMIntent.ESCALATION_B2B,
                reply_text=(
                    "Merhaba, kurumsal ve toplu alım talebiniz için teşekkürler! "
                    "Türkiye yetkili distribütörümüzün kurumsal satış ekibine mesajınızı ilettim; "
                    "size özel teklif ile en kısa sürede dönüş yapılacaktır (info@niimbotturkiye.com / 0212 481 0055)."
                ),
                needs_human_handoff=True,
                handoff_reason="Kurumsal / toptan satış talebi",
                kvkk_warning_triggered=has_pii,
                confidence=0.96,
            )

        # 3. Yorum -> DM tetikleyicisi ("LİNK", "FİYAT", "BİLGİ")
        if msg.channel == "comment" and any(k in lower for k in ("link", "fiyat", "fiyatı", "bilgi", "kaç tl", "kac tl")):
            return self._handle_comment_trigger(msg, has_pii)

        # 4. Niyet belirleme + ilgili ürünleri çekme
        intent = self._classify_intent(lower)
        recommended_series = recommend_printer_series_for_need(lower)
        printers = self.store.find_by_series(recommended_series, in_stock_only=True)
        if not printers:
            printers = self.store.search(lower, limit=2)

        # Ek olarak uyumlu 1 adet popüler etiket/ribon ekle
        consumables: list[Product] = []
        if printers:
            consumables = self.store.find_compatible_consumables(printers[0].series)[:2]

        selected = printers[:2] + consumables[:1]
        campaign = f"ig_{msg.channel}_{intent.value}"
        links = [
            self.store.build_utm_url(p.url, campaign=campaign, content=p.sku.lower())
            for p in selected
        ]

        # 5. Canlı LLM varsa katı bağlamla doğal yanıt üret, yoksa deterministik şablon kullan
        reply_text = self._generate_grounded_reply(
            msg=msg,
            intent=intent,
            printers=printers[:2],
            consumables=consumables[:1],
            links=links,
            has_pii=has_pii,
        )

        return DMResponse(
            intent=intent,
            reply_text=reply_text,
            recommended_skus=[p.sku for p in selected],
            recommended_links=links,
            needs_human_handoff=has_pii,
            handoff_reason="Kullanıcı DM'de telefon/TCKN paylaştı (KVKK kontrolü)" if has_pii else None,
            kvkk_warning_triggered=has_pii,
            confidence=0.92,
        )

    def _handle_comment_trigger(self, msg: DMIncomingMessage, has_pii: bool) -> DMResponse:
        product = self.store.get_by_sku(msg.post_product_sku) if msg.post_product_sku else None
        if not product:
            all_printers = self.store.find_by_series(["B1", "B21_PRO", "B21S"])
            product = all_printers[0] if all_printers else None

        if not product:
            return DMResponse(
                intent=DMIntent.COMMENT_LINK_TRIGGER,
                reply_text="Merhaba! Güncel ürün ve kampanyalarımızı niimbotturkiye.com üzerinden inceleyebilirsiniz.",
                kvkk_warning_triggered=has_pii,
            )

        utm_link = self.store.build_utm_url(
            product.url, campaign="ig_comment_to_dm", content=product.sku.lower()
        )
        consumables = self.store.find_compatible_consumables(product.series)[:1]
        extra_note = ""
        links = [utm_link]
        skus = [product.sku]
        if consumables:
            c = consumables[0]
            c_link = self.store.build_utm_url(c.url, campaign="ig_comment_to_dm_roll", content=c.sku.lower())
            links.append(c_link)
            skus.append(c.sku)
            extra_note = f"\nUyumlu yedek etiket örneği: {c.name} ({c.price_try:,.2f} TL) → {c_link}"

        discount_txt = f" (%{product.discount_percent} indirimli)" if product.discount_percent > 0 else ""
        reply = (
            f"Merhaba @{msg.sender_username}! İstediğiniz ürünün güncel bilgilerini ilettim:\n"
            f"• {product.name}\n"
            f"• Güncel Fiyat: {product.price_try:,.2f} TL{discount_txt} | 1 iş gününde kargo & resmi Türkiye garantisi\n"
            f"• Ürün Linki: {utm_link}{extra_note}\n"
            "Kullanım alanınızı yazarsanız en uygun etiket ölçüsünü de birlikte seçebiliriz!"
        )
        return DMResponse(
            intent=DMIntent.COMMENT_LINK_TRIGGER,
            reply_text=reply,
            recommended_skus=skus,
            recommended_links=links,
            kvkk_warning_triggered=has_pii,
            confidence=0.95,
        )

    @staticmethod
    def _classify_intent(lower: str) -> DMIntent:
        if any(k in lower for k in ("kargo etiketi", "kargo barkod", "100x150", "4x6", "pazaryeri kargo")):
            return DMIntent.SHIPPING_LABEL_QUESTION
        if any(k in lower for k in ("renkli", "altın", "altin", "yaldız", "yaldiz", "kırmızı", "kirmizi", "kurdele")):
            return DMIntent.COLOR_PRINT_QUESTION
        if any(k in lower for k in ("uyumlu mu", "uyar mı", "uyar mi", "hangi rulo", "hangi etiket", "başka marka", "baska marka")):
            return DMIntent.COMPATIBILITY_CHECK
        if any(k in lower for k in ("uygulama", "ücretli mi", "ucretli mi", "bluetooth", "iphone", "android", "mac", "pc")):
            return DMIntent.APP_OR_USAGE_QUESTION
        if any(k in lower for k in ("fiyat", "kaç tl", "kac tl", "stok", "var mı", "var mi", "indirim")):
            return DMIntent.PRICE_OR_STOCK
        return DMIntent.PRODUCT_RECOMMENDATION

    def _generate_grounded_reply(
        self,
        msg: DMIncomingMessage,
        intent: DMIntent,
        printers: list[Product],
        consumables: list[Product],
        links: list[str],
        has_pii: bool,
    ) -> str:
        # Canlı LLM aktifse, katı bağlamı verip doğal cümle oluştur
        if self.llm.is_live:
            facts = self._build_context_block(printers, consumables, links)
            user_prompt = (
                f"Müşteri mesajı ({msg.channel}): {msg.text}\n"
                f"Tespit edilen niyet: {intent.value}\n\n"
                f"KATALOG VE TEKNİK KURALLAR:\n{facts}\n\n"
                "Bu verilere sadık kalarak müşteriye yanıt yaz."
            )
            ai_text = self.llm.generate_text(SYSTEM_PROMPT, user_prompt, temperature=0.3)
            if ai_text:
                if has_pii:
                    ai_text += "\n(Not: KVKK kapsamında telefon/TC gibi kişisel verilerinizi DM üzerinden paylaşmamanızı rica ederiz.)"
                return ai_text

        # Deterministik (mock / fallback) yüksek doğruluklu Türkçe yanıt motoru
        parts: list[str] = ["Merhaba!"]

        if intent == DMIntent.SHIPPING_LABEL_QUESTION:
            parts.append(
                "Kargo etiketleri (100x150 mm / 4x6 inç) için B1/B21 serileri en fazla 50 mm bastığından uygun değildir; "
                "doğrudan 20-110 mm genişlik destekleyen **Niimbot B4 Kargo Etiket Yazıcı** modelini öneriyoruz."
            )
        elif intent == DMIntent.COLOR_PRINT_QUESTION:
            low_msg = turkish_lower(msg.text)
            if "kurdele" in low_msg or "çelenk" in low_msg:
                parts.append(
                    "Kurdele ve renkli şerit baskısı için termal transfer teknolojili **Niimbot N1** modelimiz idealdir; "
                    "renkli ribonlarla hem etiket hem hediye kurdelesi basabilirsiniz."
                )
            else:
                parts.append(
                    "Standart termal modeller (D11/B1/B21S) siyah baskı yapar. "
                    "Gerçek renkli / altın ribon baskı ve 8-10 yıl kalıcılık için **Niimbot M2_H**, "
                    "özel ruloyla kırmızı+siyah çift renk & 300 DPI HD netlik için **Niimbot B21 Pro** tercih edebilirsiniz."
                )
        elif intent == DMIntent.COMPATIBILITY_CHECK:
            parts.append(
                f"{GLOBAL_POLICY_FACTS['nfc_rule']} "
                "Cihaz serinize göre (D serisi 12-15 mm, B serisi 20-50 mm, M2_H termal transfer) orijinal rulo seçmeniz gerekir."
            )
        elif intent == DMIntent.APP_OR_USAGE_QUESTION:
            parts.append(GLOBAL_POLICY_FACTS["app_rule"])
        else:
            parts.append("İhtiyacınıza en uygun orijinal Türkiye garantili seçeneklerimiz:")

        for idx, p in enumerate(printers):
            spec = PRINTER_SPECS.get(p.series)
            spec_hint = f" ({spec.width_range_mm}, {spec.dpi} DPI)" if spec else ""
            disc = f" [%{p.discount_percent} indirim]" if p.discount_percent > 0 else ""
            parts.append(f"• {p.name}{spec_hint} — {p.price_try:,.2f} TL{disc}\n  {links[idx]}")

        if consumables:
            c = consumables[0]
            c_link = links[len(printers)] if len(links) > len(printers) else c.url
            parts.append(f"• Uyumlu sarf önerisi: {c.name} — {c.price_try:,.2f} TL\n  {c_link}")

        parts.append("Tüm siparişler Türkiye distribütör güvencesiyle 1 iş gününde kargoya teslim edilir.")

        if has_pii:
            parts.append("Not: KVKK kapsamında telefon veya kimlik numaranızı DM'den paylaşmamanızı rica ederiz.")

        return "\n".join(parts)

    @staticmethod
    def _build_context_block(printers: list[Product], consumables: list[Product], links: list[str]) -> str:
        lines: list[str] = []
        for idx, p in enumerate(printers):
            spec = PRINTER_SPECS.get(p.series)
            lines.append(
                f"- YAZICI [{p.sku}] {p.name} | Fiyat: {p.price_try:.2f} TL (İndirim: %{p.discount_percent}) | "
                f"Stok: {'Var' if p.in_stock else 'Yok'} | Genişlik: {spec.width_range_mm if spec else p.width_mm_range} | "
                f"Renk notu: {spec.color_note if spec else '-'} | Link: {links[idx]}"
            )
        for offset, c in enumerate(consumables):
            link = links[len(printers) + offset] if len(links) > len(printers) + offset else c.url
            lines.append(
                f"- UYUMLU SARF [{c.sku}] {c.name} | Fiyat: {c.price_try:.2f} TL | Uyumlu: {c.compatible_series} | Link: {link}"
            )
        for key, val in GLOBAL_POLICY_FACTS.items():
            lines.append(f"- POLİTİKA ({key}): {val}")
        return "\n".join(lines)
