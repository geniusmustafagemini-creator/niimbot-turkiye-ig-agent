"""Ajan 4: Görsel Şablon Ajanı (Pillow tabanlı 1080x1350 Instagram kart üretici).

Marka kimliğine uygun tipografi, indirim rozeti, ürün teknik özet kartları ve
carousel kapakları üretir. Gerçek ürün fotoğrafı yerel dosya veya URL olarak
verilirse şablonun görsel alanına yerleştirir.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from niimbot_agent.models import ContentDraft, Product


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


class VisualTemplateAgent:
    """Instagram 4:5 (1080x1350) ve Story 9:16 (1080x1920) marka kartları üretir."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def render_draft_cover(
        self,
        draft: ContentDraft,
        product: Product | None = None,
        filename: str | None = None,
    ) -> Path:
        is_story = draft.format.value == "story"
        width, height = (1080, 1920) if is_story else (1080, 1350)

        # Niimbot modern marka paleti (koyu lacivert + turkuaz vurgu + temiz beyaz kart)
        bg_color = (15, 23, 42)
        accent_color = (14, 165, 233)
        badge_color = (239, 68, 68)
        card_color = (248, 250, 252)
        text_dark = (15, 23, 42)
        text_muted = (71, 85, 105)

        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        font_brand = _load_font(34, bold=True)
        font_badge = _load_font(30, bold=True)
        font_title = _load_font(54, bold=True)
        font_body = _load_font(34, bold=False)
        font_price = _load_font(48, bold=True)
        font_footer = _load_font(28, bold=True)

        # Üst marka şeridi
        draw.rounded_rectangle([(60, 60), (width - 60, 145)], radius=22, fill=(30, 41, 59))
        draw.text((95, 85), "NIIMBOT TÜRKİYE  |  RESMİ DİSTRİBÜTÖR", fill=(255, 255, 255), font=font_brand)

        # Format rozeti
        fmt_label = draft.format.value.upper()
        draw.rounded_rectangle([(60, 185), (300, 245)], radius=18, fill=accent_color)
        draw.text((92, 198), fmt_label, fill=(255, 255, 255), font=font_badge)

        # İndirim rozeti (varsa)
        if product and product.discount_percent > 0:
            draw.rounded_rectangle([(width - 310, 185), (width - 60, 245)], radius=18, fill=badge_color)
            draw.text(
                (width - 275, 198),
                f"%{product.discount_percent} İNDİRİM",
                fill=(255, 255, 255),
                font=font_badge,
            )

        # Ana başlık (Hook)
        y = 290
        for line in textwrap.wrap(draft.hook, width=28)[:4]:
            draw.text((64, y), line, fill=(255, 255, 255), font=font_title)
            y += 72

        # Orta beyaz içerik kartı
        card_top = max(y + 40, 620)
        card_bottom = height - 220
        draw.rounded_rectangle([(60, card_top), (width - 60, card_bottom)], radius=32, fill=card_color)

        cy = card_top + 48
        if product:
            draw.text((100, cy), f"MODEL: {product.series}", fill=accent_color, font=font_badge)
            cy += 54
            for line in textwrap.wrap(product.name, width=38)[:2]:
                draw.text((100, cy), line, fill=text_dark, font=font_body)
                cy += 48
            cy += 16
            draw.text((100, cy), f"{product.price_try:,.2f} TL", fill=text_dark, font=font_price)
            cy += 76

        # Slayt / öne çıkan maddeler
        bullets = draft.slides_or_scenes[:3] if draft.slides_or_scenes else (product.highlights[:3] if product else [])
        for bullet in bullets:
            wrapped = textwrap.wrap(f"• {bullet}", width=44)[:2]
            for line in wrapped:
                if cy < card_bottom - 90:
                    draw.text((100, cy), line, fill=text_muted, font=font_body)
                    cy += 44
            cy += 12

        # Alt CTA şeridi
        draw.rounded_rectangle([(60, height - 165), (width - 60, height - 70)], radius=24, fill=accent_color)
        draw.text(
            (95, height - 135),
            "niimbotturkiye.com  •  Yoruma 'LİNK' yaz, DM'den gelsin!",
            fill=(255, 255, 255),
            font=font_footer,
        )

        safe_name = filename or f"{draft.format.value}_{(draft.featured_skus[0] if draft.featured_skus else 'post').lower()}.png"
        out_path = self.output_dir / safe_name
        img.save(out_path, format="PNG")
        return out_path
