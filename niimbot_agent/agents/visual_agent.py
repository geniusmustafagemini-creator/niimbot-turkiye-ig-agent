"""Ajan 4: Sanat Yönetmeni & Stüdyo Görsel Tasarım Ajanı.

Ajans kalitesinde Instagram görselleri üretir:
- 5 marka tasarım teması (Lüks Krem, Gece Pro, Nane Minimal, Uzay Mavi, Kampanya)
- Modern tipografi (Montserrat Display + Inter UI, tam Türkçe karakter desteği)
- Gerçek niimbotturkiye.com ürün fotoğrafı yerleştirme + stüdyo gölgesi & ışık halesi
  (fotoğraf yoksa ürünün gerçek renginde şık donanım illüstrasyonu)
- 3 slaytlık tam Carousel seti (Kapak + 2x2 Bento Özellik Kartları + Fiyat/CTA),
  2 slaytlık Story seti ve 4:5 güvenli alanlı Reels kapağı
- Opsiyonel Gemini AI stüdyo arka plan üretimi (metinsiz fotogerçekçi sahne + keskin Türkçe tipografi)
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import re
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from niimbot_agent.knowledge.compatibility import PRINTER_SPECS
from niimbot_agent.models import ContentDraft, ContentFormat, Product
from niimbot_agent.text_utils import turkish_lower


@dataclass(frozen=True)
class DesignTheme:
    key: str
    label: str
    bg_top: tuple[int, int, int]
    bg_bottom: tuple[int, int, int]
    glow_color: tuple[int, int, int]
    surface: tuple[int, int, int]
    surface_alt: tuple[int, int, int]
    border: tuple[int, int, int]
    accent: tuple[int, int, int]
    accent_2: tuple[int, int, int]
    badge_bg: tuple[int, int, int]
    badge_text: tuple[int, int, int]
    text_primary: tuple[int, int, int]
    text_secondary: tuple[int, int, int]
    is_dark: bool
    ai_backdrop_prompt: str


DESIGN_THEMES: dict[str, DesignTheme] = {
    "midnight_pro": DesignTheme(
        key="midnight_pro",
        label="Gece Pro (300 DPI HD)",
        bg_top=(8, 13, 26),
        bg_bottom=(15, 23, 42),
        glow_color=(14, 165, 233),
        surface=(22, 33, 56),
        surface_alt=(30, 44, 74),
        border=(56, 82, 122),
        accent=(56, 189, 248),
        accent_2=(129, 140, 248),
        badge_bg=(244, 63, 94),
        badge_text=(255, 255, 255),
        text_primary=(248, 250, 252),
        text_secondary=(148, 163, 184),
        is_dark=True,
        ai_backdrop_prompt=(
            "Sleek dark obsidian studio product photography background, soft electric cyan and deep indigo "
            "rim lighting, subtle dark slate podium texture, ultra clean minimalist tech aesthetic, "
            "shallow depth of field, NO text, NO letters, NO logos, NO products."
        ),
    ),
    "nordic_mint": DesignTheme(
        key="nordic_mint",
        label="Nane Minimal (Ev & Mutfak)",
        bg_top=(243, 249, 246),
        bg_bottom=(225, 242, 234),
        glow_color=(16, 185, 129),
        surface=(255, 255, 255),
        surface_alt=(236, 248, 242),
        border=(187, 224, 207),
        accent=(5, 150, 105),
        accent_2=(16, 185, 129),
        badge_bg=(15, 23, 42),
        badge_text=(255, 255, 255),
        text_primary=(15, 23, 42),
        text_secondary=(71, 85, 105),
        is_dark=False,
        ai_backdrop_prompt=(
            "Bright Scandinavian minimalist studio background, soft sage green and warm alabaster plaster wall, "
            "gentle morning window shadow streaks, clean matte white surface, editorial lifestyle mood, "
            "NO text, NO letters, NO logos, NO products."
        ),
    ),
    "editorial_cream": DesignTheme(
        key="editorial_cream",
        label="Lüks Krem & Altın (Butik)",
        bg_top=(252, 248, 241),
        bg_bottom=(242, 232, 216),
        glow_color=(212, 168, 83),
        surface=(255, 253, 249),
        surface_alt=(247, 240, 228),
        border=(224, 206, 178),
        accent=(180, 130, 42),
        accent_2=(146, 98, 28),
        badge_bg=(28, 25, 23),
        badge_text=(250, 243, 224),
        text_primary=(28, 25, 23),
        text_secondary=(107, 94, 78),
        is_dark=False,
        ai_backdrop_prompt=(
            "Luxury warm travertine marble and soft cream linen editorial studio background, warm golden hour "
            "sunlight shadows, boutique perfume & packaging aesthetic, ultra refined minimal composition, "
            "NO text, NO letters, NO logos, NO products."
        ),
    ),
    "space_blue": DesignTheme(
        key="space_blue",
        label="Uzay Mavi (Ofis & Ticari)",
        bg_top=(241, 246, 253),
        bg_bottom=(222, 235, 252),
        glow_color=(37, 99, 235),
        surface=(255, 255, 255),
        surface_alt=(235, 243, 255),
        border=(191, 214, 246),
        accent=(29, 78, 216),
        accent_2=(14, 165, 233),
        badge_bg=(29, 78, 216),
        badge_text=(255, 255, 255),
        text_primary=(15, 23, 42),
        text_secondary=(71, 85, 105),
        is_dark=False,
        ai_backdrop_prompt=(
            "Clean modern architectural studio background in cool icy blue-white tones, soft cobalt ambient glow, "
            "minimalist geometric shadow play on matte desk surface, crisp tech editorial style, "
            "NO text, NO letters, NO logos, NO products."
        ),
    ),
    "campaign_coral": DesignTheme(
        key="campaign_coral",
        label="Kampanya Flaş (İndirim)",
        bg_top=(17, 17, 28),
        bg_bottom=(31, 18, 34),
        glow_color=(244, 63, 94),
        surface=(32, 28, 46),
        surface_alt=(45, 34, 58),
        border=(92, 54, 86),
        accent=(251, 113, 133),
        accent_2=(245, 158, 11),
        badge_bg=(244, 63, 94),
        badge_text=(255, 255, 255),
        text_primary=(255, 255, 255),
        text_secondary=(203, 188, 210),
        is_dark=True,
        ai_backdrop_prompt=(
            "High-fashion dark studio campaign background with dramatic coral-rose and warm amber soft spotlight, "
            "smooth matte charcoal velvet gradient, modern e-commerce launch mood, "
            "NO text, NO letters, NO logos, NO products."
        ),
    ),
}


def pick_theme_for_product(product: Product | None, fmt: ContentFormat, requested: str = "auto") -> DesignTheme:
    if requested in DESIGN_THEMES:
        return DESIGN_THEMES[requested]
    if fmt == ContentFormat.STORY and product and product.discount_percent >= 18:
        return DESIGN_THEMES["campaign_coral"]
    if product:
        s = product.series.upper()
        name_low = turkish_lower(product.name)
        if s in ("N1",) or "altın" in name_low or "kurdele" in name_low:
            return DESIGN_THEMES["editorial_cream"]
        if s in ("B21_PRO", "M2_H"):
            return DESIGN_THEMES["midnight_pro"]
        if s == "B21S" or "yeşil" in name_low or "nane" in name_low or s == "D11":
            return DESIGN_THEMES["nordic_mint"]
        if s in ("B1", "B4") or "mavi" in name_low:
            return DESIGN_THEMES["space_blue"]
    return DESIGN_THEMES["midnight_pro"]


BUNDLED_FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"


def _load_font(size: int, style: str = "regular") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Gömülü Montserrat (display) ve Inter (ui) font yükleyici (tam Türkçe destekli)."""
    candidates_map = {
        "display_black": [
            str(BUNDLED_FONTS_DIR / "Montserrat-Black.otf"),
            str(BUNDLED_FONTS_DIR / "Montserrat-ExtraBold.otf"),
            "/usr/share/fonts/opentype/montserrat/Montserrat-Black.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "display_bold": [
            str(BUNDLED_FONTS_DIR / "Montserrat-ExtraBold.otf"),
            str(BUNDLED_FONTS_DIR / "Montserrat-Black.otf"),
            "/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "bold": [
            str(BUNDLED_FONTS_DIR / "Inter-Bold.otf"),
            str(BUNDLED_FONTS_DIR / "Inter-SemiBold.otf"),
            "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "semibold": [
            str(BUNDLED_FONTS_DIR / "Inter-SemiBold.otf"),
            str(BUNDLED_FONTS_DIR / "Inter-Medium.otf"),
            "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "regular": [
            str(BUNDLED_FONTS_DIR / "Inter-Medium.otf"),
            str(BUNDLED_FONTS_DIR / "Inter-SemiBold.otf"),
            "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
    }
    for path in candidates_map.get(style, candidates_map["regular"]):
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _format_tr_price(price: float) -> str:
    whole = f"{price:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if whole.endswith(",00"):
        whole = whole[:-3]
    return f"{whole} TL"


def _clean_headline(raw: str, product: Product | None = None) -> str:
    cleaned = re.sub(r"^(?:Slayt|Sahne|Story)\s*\d+\s*(?:\([^)]*\))?\s*:\s*", "", raw, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"\s*\([^)]*\)", "", cleaned).strip()
    if len(cleaned) <= 46:
        return cleaned
    # İki nokta veya tire varsa güçlü ilk kısmı veya model odaklı kısa başlığı al
    for sep in (" — ", " - ", ": "):
        if sep in cleaned:
            left, right = [s.strip() for s in cleaned.split(sep, 1)]
            if 14 <= len(left) <= 44:
                return left
            if 14 <= len(right) <= 44:
                return right
    if product:
        spec = PRINTER_SPECS.get(product.series)
        short = spec.display_name.split("(")[0].strip() if spec else product.series
        return f"Mürekkepsiz Düzen: {short}"
    return cleaned[:46].rsplit(" ", 1)[0].rstrip(" ,;:-")


def _create_gradient_bg(width: int, height: int, theme: DesignTheme) -> Image.Image:
    """Pürüzsüz dikey gradyan + stüdyo ışık halesi + ince mimari nokta dokusu."""
    base = Image.new("RGBA", (width, height))
    # Hızlı 1px şerit gradyan üretip yatay genişlet
    strip = Image.new("RGB", (1, height))
    px = strip.load()
    r1, g1, b1 = theme.bg_top
    r2, g2, b2 = theme.bg_bottom
    for y in range(height):
        t = y / max(height - 1, 1)
        px[0, y] = (
            int(r1 + (r2 - r1) * t),
            int(g1 + (g2 - g1) * t),
            int(b1 + (b2 - b1) * t),
        )
    base.paste(strip.resize((width, height), Image.Resampling.NEAREST))

    # Ambient radial spotlight (üst-sağ ve orta-alt stüdyo ışıltısı)
    glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    gr, gg, gb = theme.glow_color
    alpha_main = 62 if theme.is_dark else 42
    gdraw.ellipse(
        [int(width * 0.48), int(-height * 0.12), int(width * 1.25), int(height * 0.45)],
        fill=(gr, gg, gb, alpha_main),
    )
    gdraw.ellipse(
        [int(-width * 0.18), int(height * 0.48), int(width * 0.85), int(height * 1.05)],
        fill=(theme.accent_2[0], theme.accent_2[1], theme.accent_2[2], 38 if theme.is_dark else 26),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=int(width * 0.14)))
    base = Image.alpha_composite(base, glow_layer)

    # İnce mimari nokta deseni (sağ üst & sol alt köşe vurgusu)
    dots = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ddraw = ImageDraw.Draw(dots)
    dot_col = (255, 255, 255, 20) if theme.is_dark else (15, 23, 42, 18)
    step = 34
    for gx in range(width - 260, width - 48, step):
        for gy in range(150, 360, step):
            ddraw.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=dot_col)
    base = Image.alpha_composite(base, dots)
    return base


def _draw_shadowed_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int],
    border: tuple[int, int, int] | None = None,
    shadow_alpha: int = 48,
    shadow_offset_y: int = 16,
    shadow_blur: int = 28,
) -> None:
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        [x0 + 2, y0 + shadow_offset_y, x1 + 2, y1 + shadow_offset_y],
        radius=radius,
        fill=(0, 0, 0, shadow_alpha),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    canvas.alpha_composite(shadow)

    card_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(card_layer)
    cdraw.rounded_rectangle(
        box,
        radius=radius,
        fill=(*fill, 245),
        outline=(*border, 220) if border else None,
        width=2 if border else 0,
    )
    canvas.alpha_composite(card_layer)


def _draw_pill(
    canvas: Image.Image,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    fg: tuple[int, int, int],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    pad_x: int = 24,
    pad_y: int = 12,
    border: tuple[int, int, int] | None = None,
) -> tuple[int, int]:
    draw = ImageDraw.Draw(canvas)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(layer)
    ldraw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=h // 2,
        fill=(*bg, 245),
        outline=(*border, 200) if border else None,
        width=2 if border else 0,
    )
    canvas.alpha_composite(layer)
    draw = ImageDraw.Draw(canvas)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, fill=fg, font=font)
    return w, h


def _draw_vector_printer_showcase(
    canvas: Image.Image,
    stage_box: tuple[int, int, int, int],
    product: Product | None,
    theme: DesignTheme,
) -> None:
    """Gerçek ürün fotoğrafı yoksa ürün rengine uygun 3D gölgeli Niimbot yazıcı illüstrasyonu çizer."""
    x0, y0, x1, y1 = stage_box
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2 + 28

    name_low = turkish_lower(product.name) if product else ""
    series = product.series.upper() if product else "B21S"

    # Cihaz gövde rengi seçimi
    if "nane" in name_low or "yeşil" in name_low:
        body_col = (128, 198, 173)
        body_dark = (88, 162, 138)
        trim_col = (232, 246, 240)
    elif "mavi" in name_low or series in ("B1", "M2_H", "B4"):
        body_col = (52, 92, 158)
        body_dark = (34, 64, 118)
        trim_col = (186, 214, 250)
    elif "siyah" in name_low:
        body_col = (38, 43, 56)
        body_dark = (20, 24, 34)
        trim_col = (148, 163, 184)
    elif "beyaz" in name_low or series in ("B21_PRO", "N1", "D11"):
        body_col = (244, 246, 250)
        body_dark = (206, 213, 225)
        trim_col = (180, 140, 62) if series == "N1" else (14, 165, 233)
    else:
        body_col = (94, 146, 196)
        body_dark = (62, 104, 152)
        trim_col = (226, 238, 252)

    # Üstten çıkan termal etiket şeridi (barkod + NIIMBOT baskısı)
    label_w, label_h = 200, 145
    lx0, ly0 = cx - label_w // 2, cy - 205
    _draw_shadowed_card(
        canvas,
        (lx0, ly0, lx0 + label_w, ly0 + label_h),
        radius=14,
        fill=(255, 255, 255),
        border=(220, 226, 234),
        shadow_alpha=36,
        shadow_offset_y=8,
        shadow_blur=14,
    )
    draw = ImageDraw.Draw(canvas)
    f_lbl = _load_font(22, "display_bold")
    f_sub = _load_font(16, "semibold")
    draw.text((lx0 + 24, ly0 + 18), "NIIMBOT", fill=(15, 23, 42), font=f_lbl)
    sub_txt = f"{series.replace('_', ' ')} • HD"
    draw.text((lx0 + 24, ly0 + 48), sub_txt, fill=theme.accent, font=f_sub)
    # Barkod çizgileri
    bx = lx0 + 24
    for idx, bw in enumerate((4, 2, 6, 3, 2, 5, 2, 7, 3, 2, 5, 4, 2, 6, 3, 4)):
        if bx + bw < lx0 + label_w - 22:
            draw.rectangle([bx, ly0 + 78, bx + bw, ly0 + 114], fill=(15, 23, 42))
            bx += bw + (4 if idx % 2 == 0 else 5)

    # Yazıcı ana gövdesi (retro-modern Niimbot formu)
    pw, ph = 350, 230
    px0, py0 = cx - pw // 2, cy - 80
    px1, py1 = px0 + pw, py0 + ph

    # Yumuşak zemin gölgesi
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([px0 + 18, py1 - 16, px1 - 18, py1 + 42], fill=(0, 0, 0, 88))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=22))
    canvas.alpha_composite(shadow)

    # Alt derinlik katmanı + üst gövde
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([px0, py0 + 10, px1, py1 + 10], radius=56, fill=body_dark)
    draw.rounded_rectangle([px0, py0, px1, py1], radius=56, fill=body_col, outline=trim_col, width=4)

    # Üst kağıt çıkış yarığı
    draw.rounded_rectangle([cx - 115, py0 + 16, cx + 115, py0 + 28], radius=6, fill=(25, 32, 46))

    # Ön retro detaylar: metalik marka şeridi + güç halkası + LED
    draw.rounded_rectangle([px0 + 36, py0 + 62, px1 - 36, py0 + 166], radius=28, fill=body_dark)
    draw.rounded_rectangle([px0 + 42, py0 + 68, px1 - 42, py0 + 160], radius=24, fill=body_col)

    # Sol güç düğmesi halkası
    btn_cx, btn_cy = px0 + 96, py0 + 114
    draw.ellipse([btn_cx - 26, btn_cy - 26, btn_cx + 26, btn_cy + 26], fill=trim_col)
    draw.ellipse([btn_cx - 18, btn_cy - 18, btn_cx + 18, btn_cy + 18], fill=body_dark)
    draw.ellipse([btn_cx - 6, btn_cy - 6, btn_cx + 6, btn_cy + 6], fill=(56, 189, 248))

    # Sağda NIIMBOT kabartma logosu
    f_hw = _load_font(30, "display_black")
    logo_col = (15, 23, 42) if sum(body_col) > 480 else (255, 255, 255)
    draw.text((px0 + 144, py0 + 96), "NIIMBOT", fill=logo_col, font=f_hw)


def _draw_feature_icon(canvas: Image.Image, cx: int, cy: int, kind: str, color: tuple[int, int, int]) -> None:
    """Bento kartları için keskin geometrik vektör ikonları çizer."""
    draw = ImageDraw.Draw(canvas)
    r = 26
    if kind == "dpi":
        draw.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=12, outline=color, width=4)
        f_hd = _load_font(22, "display_black")
        bbox = draw.textbbox((0, 0), "HD", font=f_hd)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw // 2 - bbox[0], cy - th // 2 - bbox[1]), "HD", fill=color, font=f_hd)
    elif kind == "width":
        draw.rounded_rectangle([cx - 28, cy - 14, cx + 28, cy + 14], radius=6, outline=color, width=4)
        for dx in (-16, -6, 4, 14):
            draw.line([(cx + dx, cy - 14), (cx + dx, cy - 2)], fill=color, width=3)
    elif kind == "inkless":
        draw.polygon([(cx + 4, cy - 24), (cx - 14, cy + 2), (cx + 1, cy + 2), (cx - 6, cy + 24), (cx + 16, cy - 4), (cx + 1, cy - 4)], fill=color)
    else:  # shield / durability
        draw.polygon(
            [(cx, cy - 24), (cx + 20, cy - 14), (cx + 16, cy + 10), (cx, cy + 24), (cx - 16, cy + 10), (cx - 20, cy - 14)],
            outline=color,
            width=4,
        )
        draw.line([(cx - 8, cy), (cx - 2, cy + 7), (cx + 10, cy - 7)], fill=color, width=4)


class VisualTemplateAgent:
    """Stüdyo kalitesinde çok slaytlı Instagram görsel tasarım ajanı."""

    def __init__(self, output_dir: Path, gemini_api_key: str = "") -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir = self.output_dir / "_img_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.gemini_api_key = gemini_api_key

    def _fetch_product_image(self, image_url: str) -> Image.Image | None:
        if not image_url or not image_url.startswith(("http://", "https://")):
            return None
        key = hashlib.md5(image_url.encode("utf-8")).hexdigest()[:12]
        cached = self.cache_dir / f"{key}.png"
        if cached.exists():
            try:
                return Image.open(cached).convert("RGBA")
            except OSError:
                pass
        try:
            req = urllib.request.Request(
                image_url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; NiimbotTurkiye-AIAgent/0.3)"},
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                raw = resp.read()
            im = Image.open(io.BytesIO(raw)).convert("RGBA")
            im.save(cached, format="PNG")
            return im
        except (urllib.error.URLError, OSError, ValueError):
            return None

    def _generate_ai_backdrop(self, theme: DesignTheme, width: int, height: int) -> Image.Image | None:
        """GEMINI_API_KEY varsa metinsiz fotogerçekçi stüdyo arka planı üretir."""
        if not self.gemini_api_key:
            return None
        for model in ("gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_api_key}"
            payload: dict[str, Any] = {
                "contents": [{"parts": [{"text": theme.ai_backdrop_prompt}]}],
                "generationConfig": {"responseModalities": ["IMAGE"]},
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=25) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                parts = data["candidates"][0]["content"]["parts"]
                for part in parts:
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        raw = base64.b64decode(inline["data"])
                        bg = Image.open(io.BytesIO(raw)).convert("RGBA")
                        # En-boy oranını koruyarak hedef boyuta crop-fill yap
                        bg_ratio = bg.width / bg.height
                        tgt_ratio = width / height
                        if bg_ratio > tgt_ratio:
                            new_h = height
                            new_w = int(height * bg_ratio)
                        else:
                            new_w = width
                            new_h = int(width / bg_ratio)
                        bg = bg.resize((new_w, new_h), Image.Resampling.LANCZOS)
                        left = (new_w - width) // 2
                        top = (new_h - height) // 2
                        bg = bg.crop((left, top, left + width, top + height))
                        # Tipografi okunabilirliği için yumuşak renk örtüsü ekle
                        tint = (*theme.bg_top, 145 if theme.is_dark else 135)
                        overlay = Image.new("RGBA", (width, height), tint)
                        return Image.alpha_composite(bg, overlay)
            except (urllib.error.URLError, KeyError, IndexError, ValueError, OSError):
                continue
        return None

    def _prepare_canvas(
        self,
        width: int,
        height: int,
        theme: DesignTheme,
        use_ai_backdrop: bool = False,
    ) -> tuple[Image.Image, bool]:
        if use_ai_backdrop:
            ai_bg = self._generate_ai_backdrop(theme, width, height)
            if ai_bg is not None:
                return ai_bg, True
        return _create_gradient_bg(width, height, theme), False

    def _place_product_stage(
        self,
        canvas: Image.Image,
        stage_box: tuple[int, int, int, int],
        product: Product | None,
        theme: DesignTheme,
    ) -> None:
        x0, y0, x1, y1 = stage_box
        # Stüdyo podyum kartı
        _draw_shadowed_card(
            canvas,
            stage_box,
            radius=40,
            fill=(255, 255, 255) if not theme.is_dark else theme.surface,
            border=theme.border,
            shadow_alpha=54 if theme.is_dark else 26,
            shadow_offset_y=20,
            shadow_blur=34,
        )

        # Podyum içi yumuşak ışık halesi
        inner_glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        rx, ry = int((x1 - x0) * 0.36), int((y1 - y0) * 0.36)
        ImageDraw.Draw(inner_glow).ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry],
            fill=(*theme.glow_color, 44 if theme.is_dark else 28),
        )
        inner_glow = inner_glow.filter(ImageFilter.GaussianBlur(radius=45))
        canvas.alpha_composite(inner_glow)

        # Gerçek ürün fotoğrafı varsa şık yuvarlatılmış çerçeveye yerleştir
        prod_img = self._fetch_product_image(product.image_url) if product else None
        if prod_img is not None:
            pad = 42
            max_w = (x1 - x0) - pad * 2
            max_h = (y1 - y0) - pad * 2
            prod_img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
            pw, ph = prod_img.size
            px = x0 + ((x1 - x0) - pw) // 2
            py = y0 + ((y1 - y0) - ph) // 2

            # Yuvarlatılmış köşeli ürün fotoğrafı maskesi
            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=28, fill=255)
            framed = Image.new("RGBA", (pw, ph), (255, 255, 255, 255))
            framed.paste(prod_img, (0, 0), prod_img)
            framed.putalpha(ImageChops.multiply(framed.getchannel("A"), mask))

            # Fotoğraf gölgesi
            sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([px + 2, py + 14, px + pw + 2, py + ph + 14], radius=28, fill=(0, 0, 0, 52))
            sh = sh.filter(ImageFilter.GaussianBlur(radius=22))
            canvas.alpha_composite(sh)
            canvas.alpha_composite(framed, dest=(px, py))
        else:
            _draw_vector_printer_showcase(canvas, stage_box, product, theme)

        # Sağ alt köşeye zarif teknik etiket rozeti
        if product:
            spec = PRINTER_SPECS.get(product.series)
            chip_txt = f"{spec.dpi} DPI  •  {spec.width_range_mm}" if spec else product.category
            f_chip = _load_font(22, "semibold")
            tmp_d = ImageDraw.Draw(canvas)
            bw = tmp_d.textbbox((0, 0), chip_txt, font=f_chip)[2]
            _draw_pill(
                canvas,
                x1 - bw - 74,
                y1 - 68,
                chip_txt,
                bg=theme.surface_alt if theme.is_dark else (15, 23, 42),
                fg=(255, 255, 255),
                font=f_chip,
                pad_x=22,
                pad_y=11,
                border=theme.accent if theme.is_dark else None,
            )

    def _draw_header_bar(self, canvas: Image.Image, width: int, top_y: int, theme: DesignTheme, right_label: str) -> None:
        draw = ImageDraw.Draw(canvas)
        f_brand = _load_font(26, "display_black")
        f_right = _load_font(20, "semibold")
        draw.text((72, top_y + 10), "NIIMBOT", fill=theme.accent, font=f_brand)
        niim_w = draw.textbbox((0, 0), "NIIMBOT", font=f_brand)[2]
        draw.text((72 + niim_w + 12, top_y + 10), "TÜRKİYE", fill=theme.text_primary, font=f_brand)

        rw = draw.textbbox((0, 0), right_label, font=f_right)[2]
        _draw_pill(
            canvas,
            width - 72 - rw - 40,
            top_y + 2,
            right_label,
            bg=theme.surface,
            fg=theme.text_secondary,
            font=f_right,
            pad_x=20,
            pad_y=10,
            border=theme.border,
        )

    def _render_slide_1_hero(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
        slide_indicator: str,
        use_ai_backdrop: bool,
    ) -> tuple[Image.Image, bool]:
        canvas, ai_used = self._prepare_canvas(width, height, theme, use_ai_backdrop=use_ai_backdrop)
        is_tall = height > 1500
        top_y = 140 if is_tall else 64
        self._draw_header_bar(canvas, width, top_y, theme, "RESMİ DİSTRİBÜTÖR")

        # Üst rozetler (indirim / yeni / kategori)
        pill_y = top_y + 84
        f_pill = _load_font(24, "bold")
        px = 72
        if product and product.discount_percent > 0:
            pw, _ = _draw_pill(canvas, px, pill_y, f"%{product.discount_percent} İNDİRİM", theme.badge_bg, theme.badge_text, f_pill)
            px += pw + 14
        if product and product.is_new:
            pw, _ = _draw_pill(canvas, px, pill_y, "YENİ MODEL", theme.accent, (255, 255, 255), f_pill)
            px += pw + 14
        if px == 72:
            _draw_pill(canvas, px, pill_y, draft.format.value.upper(), theme.accent, (255, 255, 255), f_pill)

        # Editorial büyük başlık (Montserrat ExtraBold)
        headline = _clean_headline(draft.hook, product=product)
        f_title = _load_font(62 if is_tall else 56, "display_black")
        draw = ImageDraw.Draw(canvas)
        hy = pill_y + 78
        for line in textwrap.wrap(headline, width=21)[:3]:
            draw.text((72, hy), line, fill=theme.text_primary, font=f_title)
            hy += 74 if is_tall else 68

        # Alt başlık (kısa model adı)
        if product:
            spec = PRINTER_SPECS.get(product.series)
            subtitle = spec.display_name if spec else product.name[:44]
            f_sub = _load_font(28, "regular")
            draw.text((72, hy + 10), subtitle, fill=theme.text_secondary, font=f_sub)
            hy += 56

        # Ürün vitrini
        stage_top = max(hy + 22, 540 if is_tall else 470)
        stage_bottom = height - (320 if is_tall else 195)
        self._place_product_stage(canvas, (72, stage_top, width - 72, stage_bottom), product, theme)

        # Alt fiyat + kaydır şeridi
        footer_y = height - (235 if is_tall else 142)
        if product:
            f_price = _load_font(54, "display_black")
            price_str = _format_tr_price(product.price_try)
            draw = ImageDraw.Draw(canvas)
            draw.text((72, footer_y), price_str, fill=theme.text_primary, font=f_price)
            if product.original_price_try and product.original_price_try > product.price_try:
                f_old = _load_font(28, "regular")
                old_str = _format_tr_price(product.original_price_try)
                pw_main = draw.textbbox((0, 0), price_str, font=f_price)[2]
                ox, oy = 72 + pw_main + 20, footer_y + 18
                draw.text((ox, oy), old_str, fill=theme.text_secondary, font=f_old)
                ow = draw.textbbox((0, 0), old_str, font=f_old)[2]
                draw.line([(ox - 2, oy + 16), (ox + ow + 2, oy + 16)], fill=theme.badge_bg, width=3)

        f_ind = _load_font(24, "bold")
        iw = ImageDraw.Draw(canvas).textbbox((0, 0), slide_indicator, font=f_ind)[2]
        _draw_pill(
            canvas,
            width - 72 - iw - 44,
            footer_y + 6,
            slide_indicator,
            bg=theme.accent,
            fg=(255, 255, 255),
            font=f_ind,
            pad_x=22,
            pad_y=14,
        )

        # Story ise etkileşimli anket kartı dokunuşu (en altta güvenli alan üstünde)
        if is_tall and draft.format == ContentFormat.STORY:
            poll_y = height - 140
            f_p = _load_font(22, "semibold")
            draw = ImageDraw.Draw(canvas)
            draw.text((72, poll_y), "niimbotturkiye.com  •  1 İş Gününde Kargo & Resmi Garanti", fill=theme.text_secondary, font=f_p)

        return canvas, ai_used

    def _render_slide_2_bento(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
        use_ai_backdrop: bool,
    ) -> Image.Image:
        canvas, _ = self._prepare_canvas(width, height, theme, use_ai_backdrop=False)
        top_y = 64
        self._draw_header_bar(canvas, width, top_y, theme, "02 / 03")

        spec = PRINTER_SPECS.get(product.series) if product else None
        f_kicker = _load_font(24, "bold")
        _draw_pill(canvas, 72, top_y + 84, "TEKNİK ÖZET", theme.surface_alt, theme.accent, f_kicker, border=theme.border)

        f_title = _load_font(54, "display_black")
        draw = ImageDraw.Draw(canvas)
        title_txt = f"{spec.display_name if spec else 'Öne Çıkanlar'}"
        ty = top_y + 162
        for line in textwrap.wrap(title_txt, width=22)[:2]:
            draw.text((72, ty), line, fill=theme.text_primary, font=f_title)
            ty += 66

        # 2x2 Bento Kartları
        cards = [
            (
                "dpi",
                f"{spec.dpi if spec else 300} DPI",
                "Yüksek Baskı Netliği",
                "Barkod, QR kod, ince logo ve metinlerde keskin sonuç.",
            ),
            (
                "width",
                spec.width_range_mm if spec else "20-50 mm",
                "Etiket Genişliği",
                "Kavanoz, fiyat, raf ve butik paketleme için ideal ölçü.",
            ),
            (
                "inkless",
                "RİBONLU" if (spec and "Transfer" in spec.print_tech) else "MÜREKKEPSİZ",
                spec.print_tech.split("(")[0].strip() if spec else "Direkt Termal",
                "Kartuş/toner masrafı olmadan telefonla anında tasarım.",
            ),
            (
                "shield",
                "SU & YAĞ",
                "Yırtılmaz Etiket",
                "Orijinal NFC çipli Niimbot rulolarıyla uzun ömürlü baskı.",
            ),
        ]

        grid_top = ty + 36
        gap = 28
        card_w = (width - 144 - gap) // 2
        card_h = 340
        f_val = _load_font(38, "display_black")
        f_lbl = _load_font(25, "bold")
        f_desc = _load_font(22, "regular")

        for idx, (icon_kind, val, lbl, desc) in enumerate(cards):
            row, col = divmod(idx, 2)
            cx0 = 72 + col * (card_w + gap)
            cy0 = grid_top + row * (card_h + gap)
            _draw_shadowed_card(
                canvas,
                (cx0, cy0, cx0 + card_w, cy0 + card_h),
                radius=32,
                fill=theme.surface,
                border=theme.border,
                shadow_alpha=40 if theme.is_dark else 20,
                shadow_offset_y=12,
                shadow_blur=20,
            )
            # İkon dairesi
            icx, icy = cx0 + 62, cy0 + 62
            icon_bg = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ImageDraw.Draw(icon_bg).ellipse([icx - 38, icy - 38, icx + 38, icy + 38], fill=(*theme.accent, 34))
            canvas.alpha_composite(icon_bg)
            _draw_feature_icon(canvas, icx, icy, icon_kind, theme.accent)

            draw = ImageDraw.Draw(canvas)
            draw.text((cx0 + 30, cy0 + 118), val, fill=theme.text_primary, font=f_val)
            draw.text((cx0 + 30, cy0 + 174), lbl, fill=theme.accent, font=f_lbl)
            dy = cy0 + 216
            for dline in textwrap.wrap(desc, width=28)[:3]:
                draw.text((cx0 + 30, dy), dline, fill=theme.text_secondary, font=f_desc)
                dy += 30

        # Alt uyumluluk notu
        note_y = grid_top + 2 * card_h + gap + 24
        if note_y < height - 150:
            _draw_shadowed_card(
                canvas,
                (72, note_y, width - 72, note_y + 110),
                radius=26,
                fill=theme.surface_alt,
                border=theme.accent,
                shadow_alpha=24,
                shadow_offset_y=8,
                shadow_blur=14,
            )
            draw = ImageDraw.Draw(canvas)
            note_txt = spec.color_note if spec else "Orijinal NFC çipli Niimbot etiket ruloları ile tam uyumlu."
            ny = note_y + 24
            for nline in textwrap.wrap(note_txt, width=54)[:2]:
                draw.text((104, ny), nline, fill=theme.text_primary, font=_load_font(23, "semibold"))
                ny += 32

        return canvas

    def _render_slide_3_cta(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
        slide_indicator: str = "03 / 03",
    ) -> Image.Image:
        canvas, _ = self._prepare_canvas(width, height, theme, use_ai_backdrop=False)
        is_tall = height > 1500
        top_y = 140 if is_tall else 64
        self._draw_header_bar(canvas, width, top_y, theme, slide_indicator)

        # Merkez fiyat kartı
        card_top = top_y + 110
        card_h = 470 if is_tall else 430
        _draw_shadowed_card(
            canvas,
            (72, card_top, width - 72, card_top + card_h),
            radius=40,
            fill=theme.surface,
            border=theme.accent,
            shadow_alpha=54 if theme.is_dark else 26,
            shadow_offset_y=18,
            shadow_blur=32,
        )

        draw = ImageDraw.Draw(canvas)
        f_kicker = _load_font(24, "bold")
        _draw_pill(
            canvas,
            112,
            card_top + 42,
            "RESMİ DİSTRİBÜTÖR FIRSATI",
            theme.badge_bg,
            theme.badge_text,
            f_kicker,
        )

        if product:
            spec = PRINTER_SPECS.get(product.series)
            model_title = spec.display_name if spec else product.name[:34]
            draw.text((112, card_top + 116), model_title, fill=theme.text_secondary, font=_load_font(30, "semibold"))

            # Büyük hero fiyat
            f_hero = _load_font(96, "display_black")
            price_str = _format_tr_price(product.price_try)
            draw.text((112, card_top + 168), price_str, fill=theme.text_primary, font=f_hero)

            if product.original_price_try and product.original_price_try > product.price_try:
                savings = product.original_price_try - product.price_try
                f_old = _load_font(34, "regular")
                old_str = _format_tr_price(product.original_price_try)
                oy = card_top + 300
                draw.text((112, oy), old_str, fill=theme.text_secondary, font=f_old)
                ow = draw.textbbox((0, 0), old_str, font=f_old)[2]
                draw.line([(110, oy + 20), (114 + ow, oy + 20)], fill=theme.badge_bg, width=4)

                _draw_pill(
                    canvas,
                    112 + ow + 24,
                    oy - 6,
                    f"{_format_tr_price(savings)} TASARRUF",
                    theme.accent,
                    (255, 255, 255),
                    _load_font(24, "bold"),
                )

        # 3 Güvence satırı
        trust_items = [
            "1 İş Gününde Hızlı Kargoya Teslim",
            "%100 Orijinal Türkiye Yetkili Distribütör Garantisi",
            "Ücretsiz iOS & Android NIIMBOT Tasarım Uygulaması",
        ]
        ty = card_top + card_h + 44
        f_trust = _load_font(27, "semibold")
        for item in trust_items:
            _draw_shadowed_card(
                canvas,
                (72, ty, width - 72, ty + 84),
                radius=22,
                fill=theme.surface_alt,
                border=theme.border,
                shadow_alpha=20,
                shadow_offset_y=6,
                shadow_blur=12,
            )
            draw = ImageDraw.Draw(canvas)
            draw.ellipse([100, ty + 24, 136, ty + 60], fill=theme.accent)
            draw.line([(110, ty + 42), (116, ty + 48), (127, ty + 35)], fill=(255, 255, 255), width=4)
            draw.text((156, ty + 25), item, fill=theme.text_primary, font=f_trust)
            ty += 102

        # Alt yüksek dönüşümlü CTA kutusu
        cta_y = height - (245 if is_tall else 178)
        _draw_shadowed_card(
            canvas,
            (72, cta_y, width - 72, cta_y + 116),
            radius=30,
            fill=theme.accent,
            border=None,
            shadow_alpha=52,
            shadow_offset_y=12,
            shadow_blur=24,
        )
        draw = ImageDraw.Draw(canvas)
        cta_main = "Yoruma 'LİNK' yaz — DM'den anında gelsin!" if not is_tall else "niimbotturkiye.com  •  Hemen İncele →"
        f_cta = _load_font(31, "display_bold")
        cw = draw.textbbox((0, 0), cta_main, font=f_cta)[2]
        draw.text(((width - cw) // 2, cta_y + 24), cta_main, fill=(255, 255, 255), font=f_cta)
        f_site = _load_font(22, "semibold")
        site_txt = "niimbotturkiye.com  •  @niimbot.turkiye"
        sw = draw.textbbox((0, 0), site_txt, font=f_site)[2]
        draw.text(((width - sw) // 2, cta_y + 68), site_txt, fill=(230, 245, 255), font=f_site)

        return canvas

    def render_draft_assets(
        self,
        draft: ContentDraft,
        product: Product | None = None,
        theme_name: str = "auto",
        use_ai_backdrop: bool = False,
    ) -> tuple[list[Path], str, bool]:
        """Formata göre çok slaytlı Instagram görsel seti üretir."""
        theme = pick_theme_for_product(product, draft.format, requested=theme_name)
        base_slug = f"{draft.format.value}_{(draft.featured_skus[0] if draft.featured_skus else 'post').lower()}_{theme.key}"
        saved: list[Path] = []
        ai_used_any = False

        if draft.format == ContentFormat.CAROUSEL:
            w, h = 1080, 1350
            s1, ai1 = self._render_slide_1_hero(draft, product, theme, w, h, "01 / 03  •  KAYDIR →", use_ai_backdrop)
            ai_used_any = ai_used_any or ai1
            s2 = self._render_slide_2_bento(draft, product, theme, w, h, use_ai_backdrop=False)
            s3 = self._render_slide_3_cta(draft, product, theme, w, h, "03 / 03")
            for idx, im in enumerate((s1, s2, s3), start=1):
                out = self.output_dir / f"{base_slug}_s{idx}.png"
                im.convert("RGB").save(out, format="PNG", optimize=True)
                saved.append(out)
        elif draft.format == ContentFormat.STORY:
            w, h = 1080, 1920
            s1, ai1 = self._render_slide_1_hero(draft, product, theme, w, h, "STORY 1 / 2", use_ai_backdrop)
            ai_used_any = ai_used_any or ai1
            s2 = self._render_slide_3_cta(draft, product, theme, w, h, "STORY 2 / 2")
            for idx, im in enumerate((s1, s2), start=1):
                out = self.output_dir / f"{base_slug}_s{idx}.png"
                im.convert("RGB").save(out, format="PNG", optimize=True)
                saved.append(out)
        else:  # REELS veya SINGLE_POST
            w, h = (1080, 1920) if draft.format == ContentFormat.REELS else (1080, 1350)
            s1, ai1 = self._render_slide_1_hero(draft, product, theme, w, h, "REELS KAPAK" if draft.format == ContentFormat.REELS else "İNCELE →", use_ai_backdrop)
            ai_used_any = ai_used_any or ai1
            out = self.output_dir / f"{base_slug}_s1.png"
            s1.convert("RGB").save(out, format="PNG", optimize=True)
            saved.append(out)

        return saved, theme.key, ai_used_any

    def render_draft_cover(
        self,
        draft: ContentDraft,
        product: Product | None = None,
        filename: str | None = None,
    ) -> Path:
        """Geriye dönük uyumluluk: ilk kapak görselini döndürür."""
        paths, _, _ = self.render_draft_assets(draft, product=product, theme_name=draft.design_theme)
        if filename and paths:
            custom_out = self.output_dir / filename
            paths[0].replace(custom_out)
            return custom_out
        return paths[0]
