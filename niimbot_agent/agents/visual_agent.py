"""Ajan 4: @niimbot Global Estetiğinde Stüdyo & Yaşam Tarzı Tasarım Ajanı.

Resmi @niimbot global Instagram & niimbot.com görsel dilini birebir uygular:
- Tek çekim, bütünleşik fotogerçekçi yaşam tarzı sahneleri (gün ışıklı mutfak,
  krem mermer butik, sıcak ahşap ajanda, minimalist alüminyum pro stüdyo) —
  sıfır kesim/yapıştırma izi!
- Beyaz basamaklı stüdyo podyumu ve Slayt 2 teknik özet sayfasında gerçek
  niimbotturkiye.com ürün fotoğraflarını `ImageChops.multiply` ile sıfır
  kenar izi ve doğal stüdyo gölgesiyle harmanlar.
- Resmi NIIMBOT mercan kırmızısı (#FF4D41) wordmark + ferah üst negatif alanda
  minimalist koyu antrasit (#1D1D1F) tipografi ve tek hap buton.
- Telefon galerisinden kendi fotoğrafınızı yükleyip anında @niimbot tarzı
  post üretme desteği (`render_custom_photo_post`).
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFont

from niimbot_agent.knowledge.compatibility import PRINTER_SPECS
from niimbot_agent.models import ContentDraft, ContentFormat, Product
from niimbot_agent.text_utils import turkish_lower

BUNDLED_FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"
BACKDROPS_DIR = Path(__file__).resolve().parent.parent / "backdrops"

# Resmi NIIMBOT Marka Renkleri
NIIMBOT_CORAL = (255, 77, 65)      # #FF4D41 resmi wordmark & vurgu
NIIMBOT_CHARCOAL = (29, 29, 31)    # #1D1D1F ana başlık & hap buton
NIIMBOT_MUTED = (96, 98, 108)      # #60626C alt başlık
NIIMBOT_HAIRLINE = (228, 232, 238) # #E4E8EE ince ayırıcı


@dataclass(frozen=True)
class DesignTheme:
    key: str
    label: str
    backdrop_file: str
    is_integrated_hero: bool  # True = tek çekim bütünleşik fotoğraf (üzerine yapıştırma yok!)
    headline_prefix: str
    subtitle_default: str
    accent: tuple[int, int, int]
    ai_backdrop_prompt: str


DESIGN_THEMES: dict[str, DesignTheme] = {
    "kitchen_sunlit": DesignTheme(
        key="kitchen_sunlit",
        label="☀️ Gün Işıklı Mutfak & Kavanoz",
        backdrop_file="hero_kitchen_sunlit.jpg",
        is_integrated_hero=True,
        headline_prefix="Mutfakta Kusursuz Düzen",
        subtitle_default="Su ve yağa dayanıklı termal kavanoz etiketleri",
        accent=NIIMBOT_CORAL,
        ai_backdrop_prompt=(
            "Official NIIMBOT global lifestyle photo: compact sage-mint retro thermal label printer on sunlit oak "
            "kitchen countertop printing a crisp white barcode label, softly blurred glass spice jars on edges, "
            "clean off-white plaster wall in upper 38% for typography, 50mm DSLR daylight, NO text, NO logos."
        ),
    ),
    "boutique_marble": DesignTheme(
        key="boutique_marble",
        label="🧴 Butik, Parfüm & Hediye (Krem Mermer)",
        backdrop_file="hero_boutique_marble.jpg",
        is_integrated_hero=True,
        headline_prefix="Paketlemeye Şık İmza",
        subtitle_default="Şeffaf etiket, renkli ribon ve kurdele baskı",
        accent=NIIMBOT_CORAL,
        ai_backdrop_prompt=(
            "Official NIIMBOT luxury boutique photo: pearl-white gold-lever label printer on warm cream travertine "
            "marble table printing a minimal gold heart label, blurred perfume bottle & silk ribbon at edges, "
            "airy warm cream wall in upper 38%, 50mm editorial daylight, NO text, NO logos."
        ),
    ),
    "plinth_studio": DesignTheme(
        key="plinth_studio",
        label="🏛️ Global Stüdyo (Beyaz Podyum)",
        backdrop_file="plinth_studio.jpg",
        is_integrated_hero=False,
        headline_prefix="Düzeni Kolaylaştırır",
        subtitle_default="Mürekkepsiz Bluetooth Akıllı Etiket Yazıcı",
        accent=NIIMBOT_CORAL,
        ai_backdrop_prompt=(
            "Official NIIMBOT Apple-style studio photo: sleek space-blue portable Bluetooth thermal label printer "
            "on a matte white stepped cylindrical pedestal plinth, seamless light silver-grey cyclorama, "
            "clean upper 40% space, softbox studio light, NO text, NO logos."
        ),
    ),
    "journal_cozy": DesignTheme(
        key="journal_cozy",
        label="📓 Ajanda, Hobi & Fotoğraf (Sıcak Ahşap)",
        backdrop_file="hero_journal_cozy.jpg",
        is_integrated_hero=True,
        headline_prefix="Her Anı Etiketle",
        subtitle_default="300 DPI netliğinde not, fotoğraf ve sticker baskı",
        accent=NIIMBOT_CORAL,
        ai_backdrop_prompt=(
            "Official NIIMBOT cozy stationery photo: cream-white 300 DPI retro label printer on sunlit birch desk "
            "printing a botanical sticker label, open cream bullet journal & ceramic cup at edges, "
            "clean bright upper 38% wall, Japanese aesthetic DSLR photo, NO text, NO logos."
        ),
    ),
    "pro_studio": DesignTheme(
        key="pro_studio",
        label="🔬 Ofis, Kablo & Laboratuvar (Pro)",
        backdrop_file="hero_pro_studio.jpg",
        is_integrated_hero=True,
        headline_prefix="Kalıcı Profesyonel Baskı",
        subtitle_default="8-10 yıl solmayan endüstriyel & ofis etiketleme",
        accent=NIIMBOT_CORAL,
        ai_backdrop_prompt=(
            "Official NIIMBOT industrial pro studio photo: slate-blue 300 DPI thermal transfer label printer on "
            "brushed aluminum desk printing a crisp waterproof label, clear glass vial & coiled white cable at edges, "
            "clean cool light grey upper 40% space, NO text, NO logos."
        ),
    ),
}

LEGACY_THEME_ALIASES: dict[str, str] = {
    "editorial_cream": "boutique_marble",
    "midnight_pro": "pro_studio",
    "nordic_mint": "kitchen_sunlit",
    "space_blue": "plinth_studio",
    "campaign_coral": "boutique_marble",
}


def pick_theme_for_product(product: Product | None, fmt: ContentFormat, requested: str = "auto") -> DesignTheme:
    normalized = LEGACY_THEME_ALIASES.get(requested, requested)
    if normalized in DESIGN_THEMES:
        return DESIGN_THEMES[normalized]
    if product:
        s = product.series.upper()
        name_low = turkish_lower(product.name)
        if s == "N1" or "kurdele" in name_low or "altın" in name_low or "şeffaf" in name_low:
            return DESIGN_THEMES["boutique_marble"]
        if s == "B21_PRO":
            return DESIGN_THEMES["journal_cozy"]
        if s in ("M2_H", "B4"):
            return DESIGN_THEMES["pro_studio"]
        if s in ("B21S", "D11") or "nane" in name_low or "yeşil" in name_low:
            return DESIGN_THEMES["kitchen_sunlit"]
        if s == "B1":
            return DESIGN_THEMES["plinth_studio"]
    return DESIGN_THEMES["kitchen_sunlit"]


def _load_font(size: int, style: str = "regular") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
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


def _crop_fill(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_ratio = img.width / max(img.height, 1)
    tgt_ratio = target_w / max(target_h, 1)
    if src_ratio > tgt_ratio:
        new_h = target_h
        new_w = int(target_h * src_ratio)
    else:
        new_w = target_w
        new_h = int(target_w / src_ratio)
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h)).convert("RGBA")


def _blend_white_bg_product_multiply(
    canvas: Image.Image,
    product_rgb: Image.Image,
    center_x: int,
    center_y: int,
    max_w: int,
    max_h: int,
) -> None:
    """Beyaz zeminli stüdyo ürün fotoğrafını `multiply` ile SIFIR kesim izi bırakarak harmanlar.

    Saf beyaz (#FFFFFF) tamamen görünmez olurken, ürünün kendi gerçek zemin gölgesi
    doğal olarak alttaki beyaz podyum veya beyaz stüdyo yüzeyine işler.
    """
    prod = product_rgb.convert("RGB")
    # Dış saf beyaz boşluğu kırp
    inverted = ImageChops.invert(prod)
    bbox = inverted.point(lambda v: 255 if v > 8 else 0).getbbox()
    if bbox:
        pad = 24
        prod = prod.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(prod.width, bbox[2] + pad),
            min(prod.height, bbox[3] + pad),
        ))

    prod.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    pw, ph = prod.size
    x0 = max(0, min(canvas.width - pw, center_x - pw // 2))
    y0 = max(0, min(canvas.height - ph, center_y - ph // 2))

    # Hafif beyaz kenar sönümleme maskesi (dikdörtgen sınır çizgisi asla görünmesin)
    edge_mask = Image.new("L", (pw, ph), 255)
    mdraw = ImageDraw.Draw(edge_mask)
    fade = 18
    for i in range(fade):
        val = int(255 * (i / fade))
        mdraw.rectangle([i, i, pw - 1 - i, ph - 1 - i], outline=val)

    bg_patch = canvas.crop((x0, y0, x0 + pw, y0 + ph)).convert("RGB")
    multiplied = ImageChops.multiply(bg_patch, prod)
    blended = Image.composite(multiplied, bg_patch, edge_mask).convert("RGBA")
    canvas.paste(blended, (x0, y0))


def _add_soft_top_scrim(canvas: Image.Image, height_ratio: float = 0.36, light: bool = True, strength: int = 125) -> None:
    w, h = canvas.size
    scrim_h = int(h * height_ratio)
    strip = Image.new("RGBA", (1, scrim_h))
    px = strip.load()
    col = (255, 255, 255) if light else (15, 18, 24)
    for y in range(scrim_h):
        t = 1.0 - (y / max(scrim_h - 1, 1))
        px[0, y] = (*col, int(strength * (t ** 1.55)))
    canvas.alpha_composite(strip.resize((w, scrim_h), Image.Resampling.NEAREST), dest=(0, 0))


def _add_soft_bottom_scrim(canvas: Image.Image, height_ratio: float = 0.20, light: bool = False, strength: int = 100) -> None:
    w, h = canvas.size
    scrim_h = int(h * height_ratio)
    strip = Image.new("RGBA", (1, scrim_h))
    px = strip.load()
    col = (255, 255, 255) if light else (15, 18, 24)
    for y in range(scrim_h):
        t = y / max(scrim_h - 1, 1)
        px[0, y] = (*col, int(strength * (t ** 1.7)))
    canvas.alpha_composite(strip.resize((w, scrim_h), Image.Resampling.NEAREST), dest=(0, h - scrim_h))


def _draw_pill(
    canvas: Image.Image,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    fg: tuple[int, int, int],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    pad_x: int = 28,
    pad_y: int = 14,
    alpha: int = 248,
) -> tuple[int, int]:
    draw = ImageDraw.Draw(canvas)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=(*bg, alpha))
    canvas.alpha_composite(layer)
    draw = ImageDraw.Draw(canvas)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, fill=fg, font=font)
    return w, h


def _draw_niimbot_wordmark(canvas: Image.Image, x: int, y: int, sub_label: str = "TÜRKİYE", light_text: bool = False) -> None:
    draw = ImageDraw.Draw(canvas)
    f_logo = _load_font(28, "display_black")
    f_sub = _load_font(20, "semibold")
    draw.text((x, y), "NIIMBOT", fill=NIIMBOT_CORAL, font=f_logo)
    lw = draw.textbbox((0, 0), "NIIMBOT", font=f_logo)[2]
    sub_col = (242, 244, 248) if light_text else NIIMBOT_MUTED
    draw.text((x + lw + 12, y + 6), sub_label, fill=sub_col, font=f_sub)


def _draw_carousel_dots(canvas: Image.Image, right_x: int, cy: int, total: int, active_idx: int, light: bool = False) -> None:
    draw = ImageDraw.Draw(canvas)
    dot_gap = 18
    start_x = right_x - (total - 1) * dot_gap - 24
    for i in range(total):
        cx = start_x + i * dot_gap
        if i == active_idx:
            draw.rounded_rectangle([cx - 10, cy - 5, cx + 10, cy + 5], radius=5, fill=NIIMBOT_CORAL)
        else:
            col = (255, 255, 255, 170) if light else (29, 29, 31, 85)
            layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ImageDraw.Draw(layer).ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=col)
            canvas.alpha_composite(layer)


def _build_editorial_copy(draft: ContentDraft, product: Product | None, theme: DesignTheme) -> tuple[str, str]:
    if product:
        spec = PRINTER_SPECS.get(product.series)
        model_short = spec.display_name.split("(")[0].strip() if spec else product.series.replace("_", " ")
        headline = f"{model_short}\n{theme.headline_prefix}"
        if spec:
            subtitle = f"{spec.print_tech.split('(')[0].strip()}  •  {spec.dpi} DPI  •  {spec.width_range_mm}"
        else:
            subtitle = theme.subtitle_default
        return headline, subtitle
    clean_title = re.sub(r"\s*\([^)]*\)", "", draft.title).strip()[:36]
    return clean_title, theme.subtitle_default


class VisualTemplateAgent:
    """@niimbot global fotoğraf & minimalist editorial tasarım ajanı."""

    def __init__(self, output_dir: Path, gemini_api_key: str = "") -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir = self.output_dir / "_img_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.gemini_api_key = gemini_api_key

    def _load_backdrop_photo(self, theme: DesignTheme, width: int, height: int, use_ai_backdrop: bool = False) -> tuple[Image.Image, bool]:
        if use_ai_backdrop and self.gemini_api_key:
            ai_bg = self._try_gemini_image_backdrop(theme, width, height)
            if ai_bg is not None:
                return ai_bg, True

        local_path = BACKDROPS_DIR / theme.backdrop_file
        if local_path.exists():
            with Image.open(local_path) as im:
                return _crop_fill(im, width, height), False
        return Image.new("RGBA", (width, height), (245, 247, 250, 255)), False

    def _try_gemini_image_backdrop(self, theme: DesignTheme, width: int, height: int) -> Image.Image | None:
        for model in ("gemini-3.1-flash-lite-image", "gemini-3.1-flash-image", "gemini-2.5-flash-image"):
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
                        im = Image.open(io.BytesIO(base64.b64decode(inline["data"])))
                        return _crop_fill(im, width, height)
            except (urllib.error.URLError, KeyError, IndexError, ValueError, OSError):
                continue
        return None

    def _load_white_bg_product_photo(self, product: Product | None) -> Image.Image | None:
        """Beyaz zeminli resmi niimbotturkiye.com ürün fotoğrafını (veya fotogerçekçi stüdyo yedeğini) döndürür."""
        if product and product.image_url and product.image_url.startswith(("http://", "https://")):
            key = hashlib.md5(product.image_url.encode("utf-8")).hexdigest()[:12]
            cached = self.cache_dir / f"raw_{key}.jpg"
            if cached.exists():
                try:
                    return Image.open(cached).convert("RGB")
                except OSError:
                    pass
            try:
                req = urllib.request.Request(
                    product.image_url,
                    headers={"User-Agent": "Mozilla/5.0 (compatible; NiimbotTurkiye-AIAgent/0.5)"},
                )
                with urllib.request.urlopen(req, timeout=8) as resp:
                    raw = resp.read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                im.save(cached, format="JPEG", quality=92)
                return im
            except (urllib.error.URLError, OSError, ValueError):
                pass

        name_low = turkish_lower(product.name) if product else ""
        series = product.series.upper() if product else "B21S"
        if "nane" in name_low or "yeşil" in name_low or series == "B21S":
            fallback_file = BACKDROPS_DIR / "printer_mint.jpg"
        elif "mavi" in name_low or series in ("B1", "M2_H", "B4"):
            fallback_file = BACKDROPS_DIR / "printer_blue.jpg"
        else:
            fallback_file = BACKDROPS_DIR / "printer_white.jpg"

        if fallback_file.exists():
            with Image.open(fallback_file) as im:
                return im.convert("RGB")
        return None

    def _render_slide_1_editorial_hero(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
        total_slides: int,
        use_ai_backdrop: bool,
    ) -> tuple[Image.Image, bool]:
        canvas, ai_used = self._load_backdrop_photo(theme, width, height, use_ai_backdrop=use_ai_backdrop)
        is_tall = height > 1500
        _add_soft_top_scrim(canvas, height_ratio=0.38, light=True, strength=135)
        _add_soft_bottom_scrim(canvas, height_ratio=0.16, light=False, strength=95)

        # Beyaz basamaklı stüdyo podyumu (entegre değilse) -> ürünü sıfır iz bırakan multiply ile yerleştir!
        if not theme.is_integrated_hero and not ai_used:
            prod_photo = self._load_white_bg_product_photo(product)
            if prod_photo is not None:
                center_y = int(height * (0.50 if is_tall else 0.56))
                _blend_white_bg_product_multiply(
                    canvas,
                    prod_photo,
                    center_x=width // 2,
                    center_y=center_y,
                    max_w=int(width * 0.50),
                    max_h=int(height * (0.32 if is_tall else 0.40)),
                )

        top_y = 148 if is_tall else 62
        _draw_niimbot_wordmark(canvas, 72, top_y, "TÜRKİYE", light_text=False)

        if product and product.discount_percent > 0:
            f_disc = _load_font(20, "bold")
            disc_txt = f"%{product.discount_percent} İNDİRİM"
            dw = ImageDraw.Draw(canvas).textbbox((0, 0), disc_txt, font=f_disc)[2]
            _draw_pill(canvas, width - 72 - dw - 44, top_y - 4, disc_txt, NIIMBOT_CORAL, (255, 255, 255), f_disc, pad_x=22, pad_y=10)

        headline, subtitle = _build_editorial_copy(draft, product, theme)
        draw = ImageDraw.Draw(canvas)
        f_head = _load_font(62 if is_tall else 56, "display_black")
        f_sub = _load_font(26, "regular")
        hy = top_y + 72
        for line in headline.splitlines()[:2]:
            draw.text((72, hy), line, fill=NIIMBOT_CHARCOAL, font=f_head)
            hy += 74 if is_tall else 66
        draw.text((72, hy + 10), subtitle, fill=NIIMBOT_MUTED, font=f_sub)

        bot_y = height - (175 if is_tall else 118)
        cta_txt = f"{_format_tr_price(product.price_try)}  •  niimbotturkiye.com" if product else "niimbotturkiye.com"
        _draw_pill(
            canvas,
            72,
            bot_y,
            cta_txt,
            bg=NIIMBOT_CHARCOAL,
            fg=(255, 255, 255),
            font=_load_font(23, "semibold"),
            pad_x=28,
            pad_y=15,
            alpha=235,
        )
        if total_slides > 1:
            _draw_carousel_dots(canvas, width - 72, bot_y + 28, total=total_slides, active_idx=0, light=True)

        return canvas, ai_used

    def _render_slide_2_minimal_specs(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
    ) -> Image.Image:
        """Slayt 2: Saf beyaz Apple / NIIMBOT teknik özet sayfası + multiply sıfır-iz ürün fotoğrafı."""
        canvas = Image.new("RGBA", (width, height), (255, 255, 255, 255))
        _draw_niimbot_wordmark(canvas, 72, 62, "TÜRKİYE", light_text=False)

        spec = PRINTER_SPECS.get(product.series) if product else None
        draw = ImageDraw.Draw(canvas)
        draw.text((72, 138), "TEKNİK DETAYLAR", fill=NIIMBOT_CORAL, font=_load_font(22, "bold"))
        model_name = spec.display_name.split("(")[0].strip() if spec else (product.series if product else "NIIMBOT")
        draw.text((72, 174), model_name, fill=NIIMBOT_CHARCOAL, font=_load_font(58, "display_black"))

        # Üst-sağda gerçek niimbotturkiye.com ürün fotoğrafı (saf beyaz üzerinde multiply = %100 kusursuz!)
        prod_photo = self._load_white_bg_product_photo(product)
        if prod_photo is not None:
            _blend_white_bg_product_multiply(canvas, prod_photo, width - 255, 285, 360, 340)

        compat_line = (
            "Renkli ribon desteği • 8-10 yıl solmayan baskı"
            if (spec and spec.supports_color_print and "Transfer" in spec.print_tech)
            else (
                "Özel ruloyla kırmızı+siyah çift renk baskı"
                if (spec and spec.supports_color_print)
                else "Orijinal NFC çipli Niimbot rulolarla net siyah baskı"
            )
        )
        rows = [
            ("Baskı Teknolojisi", spec.print_tech if spec else "Mürekkepsiz Direkt Termal"),
            ("Çözünürlük & Ölçü", f"{spec.dpi if spec else 300} DPI  •  {spec.width_range_mm if spec else '20-50 mm'}"),
            ("Etiket Dayanıklılığı", "Yırtılmaz, suya ve yağa dayanıklı, BPA içermez"),
            ("Renk & Uyumluluk", compat_line),
        ]

        y = 510
        f_k = _load_font(22, "semibold")
        f_v = _load_font(30, "bold")
        for label, value in rows:
            draw.line([(72, y), (width - 72, y)], fill=NIIMBOT_HAIRLINE, width=2)
            draw.text((72, y + 26), label.upper(), fill=NIIMBOT_MUTED, font=f_k)
            vy = y + 60
            for vline in textwrap.wrap(value, width=42)[:2]:
                draw.text((72, vy), vline, fill=NIIMBOT_CHARCOAL, font=f_v)
                vy += 38
            y += 162

        draw.line([(72, y), (width - 72, y)], fill=NIIMBOT_HAIRLINE, width=2)
        bot_y = height - 114
        draw.text((72, bot_y + 12), "niimbotturkiye.com  •  Yetkili Türkiye Distribütörü", fill=NIIMBOT_MUTED, font=_load_font(22, "regular"))
        _draw_carousel_dots(canvas, width - 72, bot_y + 26, total=3, active_idx=1, light=False)
        return canvas

    def _render_slide_3_editorial_cta(
        self,
        draft: ContentDraft,
        product: Product | None,
        theme: DesignTheme,
        width: int,
        height: int,
        total_slides: int,
        active_idx: int,
    ) -> Image.Image:
        """Slayt 3 / Story 2: Saf beyaz-stüdyo NIIMBOT teklif, güvence ve mercan CTA ekranı."""
        canvas = Image.new("RGBA", (width, height), (255, 255, 255, 255))
        is_tall = height > 1500
        top_y = 148 if is_tall else 62
        _draw_niimbot_wordmark(canvas, 72, top_y, "TÜRKİYE", light_text=False)

        draw = ImageDraw.Draw(canvas)
        cy = top_y + (130 if is_tall else 108)
        draw.text((72, cy), "RESMİ TÜRKİYE DİSTRİBÜTÖRÜ", fill=NIIMBOT_CORAL, font=_load_font(23, "bold"))
        cy += 48

        if product:
            spec = PRINTER_SPECS.get(product.series)
            model_name = spec.display_name.split("(")[0].strip() if spec else product.series
            draw.text((72, cy), model_name, fill=NIIMBOT_CHARCOAL, font=_load_font(54, "display_black"))
            cy += 84

            price_str = _format_tr_price(product.price_try)
            draw.text((72, cy), price_str, fill=NIIMBOT_CHARCOAL, font=_load_font(96, "display_black"))
            cy += 116

            if product.original_price_try and product.original_price_try > product.price_try:
                old_str = _format_tr_price(product.original_price_try)
                f_old = _load_font(32, "regular")
                draw.text((72, cy), old_str, fill=NIIMBOT_MUTED, font=f_old)
                ow = draw.textbbox((0, 0), old_str, font=f_old)[2]
                draw.line([(70, cy + 19), (74 + ow, cy + 19)], fill=NIIMBOT_CORAL, width=3)

                savings = product.original_price_try - product.price_try
                _draw_pill(
                    canvas,
                    72 + ow + 24,
                    cy - 6,
                    f"%{product.discount_percent} İNDİRİM  •  {_format_tr_price(savings)} TASARRUF",
                    NIIMBOT_CHARCOAL,
                    (255, 255, 255),
                    _load_font(20, "bold"),
                    pad_x=20,
                    pad_y=10,
                )
                cy += 68

        prod_photo = self._load_white_bg_product_photo(product)
        if prod_photo is not None:
            if is_tall:
                _blend_white_bg_product_multiply(canvas, prod_photo, width // 2, cy + 250, 520, 440)
                cy += 500
            else:
                _blend_white_bg_product_multiply(canvas, prod_photo, width - 260, height - 380, 380, 360)

        trust_y = cy + 26
        f_tr = _load_font(27, "semibold")
        for line in (
            "1 İş Gününde Hızlı Kargo",
            "%100 Orijinal Türkiye Garantisi",
            "Ücretsiz iOS & Android Uygulama",
        ):
            draw = ImageDraw.Draw(canvas)
            draw.ellipse([74, trust_y + 10, 88, trust_y + 24], fill=NIIMBOT_CORAL)
            draw.text((106, trust_y), line, fill=NIIMBOT_CHARCOAL, font=f_tr)
            trust_y += 56

        bot_y = height - (185 if is_tall else 140)
        cta_label = "Yoruma 'LİNK' yaz  →  DM'den gelsin" if not is_tall else "niimbotturkiye.com  →  Hemen İncele"
        _draw_pill(
            canvas,
            72,
            bot_y,
            cta_label,
            bg=NIIMBOT_CORAL,
            fg=(255, 255, 255),
            font=_load_font(27, "display_bold"),
            pad_x=34,
            pad_y=18,
        )
        if total_slides > 1:
            _draw_carousel_dots(canvas, width - 72, bot_y + 32, total=total_slides, active_idx=active_idx, light=False)

        return canvas

    def render_custom_photo_post(
        self,
        photo_bytes: bytes,
        headline: str = "Düzeni Kolaylaştırır",
        subtitle: str = "Mürekkepsiz Bluetooth Etiket Yazıcı",
        cta_text: str = "niimbotturkiye.com",
        aspect: str = "4:5",
    ) -> Path:
        """Telefon galerisinden yüklenen fotoğrafı anında @niimbot tarzı posta çevirir."""
        w, h = (1080, 1920) if aspect == "9:16" else (1080, 1350)
        src_im = Image.open(io.BytesIO(photo_bytes))
        canvas = _crop_fill(src_im, w, h)

        _add_soft_top_scrim(canvas, height_ratio=0.32, light=False, strength=160)
        _add_soft_bottom_scrim(canvas, height_ratio=0.28, light=False, strength=175)

        top_y = 148 if h > 1500 else 64
        _draw_niimbot_wordmark(canvas, 72, top_y, "TÜRKİYE", light_text=True)

        draw = ImageDraw.Draw(canvas)
        f_head = _load_font(56, "display_black")
        f_sub = _load_font(26, "regular")
        hy = h - (330 if h > 1500 else 285)
        for line in textwrap.wrap(headline.strip() or "Düzeni Kolaylaştırır", width=22)[:2]:
            draw.text((72, hy), line, fill=(255, 255, 255), font=f_head)
            hy += 66
        if subtitle.strip():
            draw.text((72, hy + 8), subtitle.strip()[:60], fill=(226, 232, 240), font=f_sub)

        _draw_pill(
            canvas,
            72,
            h - (150 if h > 1500 else 112),
            cta_text.strip() or "niimbotturkiye.com",
            bg=NIIMBOT_CORAL,
            fg=(255, 255, 255),
            font=_load_font(24, "display_bold"),
            pad_x=28,
            pad_y=14,
        )

        digest = hashlib.md5(photo_bytes[:4096] + headline.encode("utf-8")).hexdigest()[:8]
        out_path = self.output_dir / f"custom_niimbot_{digest}.png"
        canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
        return out_path

    def render_draft_assets(
        self,
        draft: ContentDraft,
        product: Product | None = None,
        theme_name: str = "auto",
        use_ai_backdrop: bool = False,
    ) -> tuple[list[Path], str, bool]:
        theme = pick_theme_for_product(product, draft.format, requested=theme_name)
        base_slug = f"{draft.format.value}_{(draft.featured_skus[0] if draft.featured_skus else 'post').lower()}_{theme.key}"
        saved: list[Path] = []
        ai_used_any = False

        if draft.format == ContentFormat.CAROUSEL:
            w, h = 1080, 1350
            s1, ai1 = self._render_slide_1_editorial_hero(draft, product, theme, w, h, 3, use_ai_backdrop)
            ai_used_any = ai_used_any or ai1
            s2 = self._render_slide_2_minimal_specs(draft, product, theme, w, h)
            s3 = self._render_slide_3_editorial_cta(draft, product, theme, w, h, 3, 2)
            for idx, im in enumerate((s1, s2, s3), start=1):
                out = self.output_dir / f"{base_slug}_s{idx}.png"
                im.convert("RGB").save(out, format="PNG", optimize=True)
                saved.append(out)
        elif draft.format == ContentFormat.STORY:
            w, h = 1080, 1920
            s1, ai1 = self._render_slide_1_editorial_hero(draft, product, theme, w, h, 2, use_ai_backdrop)
            ai_used_any = ai_used_any or ai1
            s2 = self._render_slide_3_editorial_cta(draft, product, theme, w, h, 2, 1)
            for idx, im in enumerate((s1, s2), start=1):
                out = self.output_dir / f"{base_slug}_s{idx}.png"
                im.convert("RGB").save(out, format="PNG", optimize=True)
                saved.append(out)
        else:
            w, h = (1080, 1920) if draft.format == ContentFormat.REELS else (1080, 1350)
            s1, ai1 = self._render_slide_1_editorial_hero(draft, product, theme, w, h, 1, use_ai_backdrop)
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
        paths, _, _ = self.render_draft_assets(draft, product=product, theme_name=draft.design_theme)
        if filename and paths:
            custom_out = self.output_dir / filename
            paths[0].replace(custom_out)
            return custom_out
        return paths[0]
