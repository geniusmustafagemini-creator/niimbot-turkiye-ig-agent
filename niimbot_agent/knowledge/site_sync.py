"""Canlı niimbotturkiye.com (Entegra E-Ticaret) HTML katalog tarayıcısı.

Entegra XML bağlantısı olmadan doğrudan https://www.niimbotturkiye.com/ anasayfa,
kategori sayfaları ve /sayfa/N sayfalamalarını tarayarak güncel ürün adı,
fiyat, indirim, stok durumu (Sepete Ekle / Stok Tükenmiş), görsel ve linkleri çeker.
"""

from __future__ import annotations

import hashlib
import html as html_lib
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Callable

from niimbot_agent.knowledge.entegra_sync import _infer_series_and_type
from niimbot_agent.models import Product, ProductType
from niimbot_agent.text_utils import turkish_lower

PRICE_RE = re.compile(r"(\d{1,3}(?:\.\d{3})*,\d{2})\s*TL", re.IGNORECASE)
DISCOUNT_RE = re.compile(r"%\s*(\d{1,2})\b")
PAGINATION_RE = re.compile(r"/sayfa/(\d+)", re.IGNORECASE)

# Menüde bulunabilecek bilgi/hesap sayfaları (kategori olarak taranmamalı)
NON_CATEGORY_SLUGS = {
    "",
    "/",
    "/anasayfa",
    "/giris-yap",
    "/kayit-ol",
    "/hesabim",
    "/sepet",
    "/favorilerim",
    "/iletisim",
    "/siparisler",
    "/kvkk-metni",
    "/gizlilik-sozlesmesi",
    "/mesafeli-satis-sozlesmesi",
    "/uyelik-sozlesmesi",
    "/iptal-ve-iade-kosullari",
    "/cerez-politikasi",
    "/arama",
}

DEFAULT_CATEGORY_PATHS = (
    "/",
    "/ofis-ticari",
    "/renkli-baski",
    "/kisisel-ev-kullanimi",
    "/hd-pro",
    "/hd-pro-serisi",
    "/b-serisi-icin",
    "/d-serisi-icin",
    "/etiket-rulolari-seritleri",
    "/yeni-gelenler",
)


def _parse_tr_price(raw: str) -> float:
    return float(raw.replace(".", "").replace(",", "."))


def _make_sku_from_url(url: str) -> str:
    slug = urllib.parse.urlparse(url).path.strip("/").split("/")[-1]
    clean = re.sub(r"[^A-Za-z0-9]+", "-", slug).strip("-").upper()
    if len(clean) > 28:
        digest = hashlib.md5(url.encode("utf-8")).hexdigest()[:6].upper()
        clean = f"{clean[:21]}-{digest}"
    return f"SITE-{clean}" if clean else f"SITE-{hashlib.md5(url.encode('utf-8')).hexdigest()[:10].upper()}"


class _LinkAndImageExtractor(HTMLParser):
    """Basit, bağımlılıksız HTML link ve görsel çıkarıcı."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self.images: list[tuple[str, str]] = []
        self._in_a = False
        self._a_href = ""
        self._a_text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "a" and attr_map.get("href"):
            self._in_a = True
            self._a_href = attr_map["href"].strip()
            self._a_text_parts = []
            if attr_map.get("title"):
                self._a_text_parts.append(attr_map["title"].strip())
        elif t == "img":
            src = attr_map.get("data-src") or attr_map.get("src") or ""
            alt = attr_map.get("alt") or ""
            if src:
                self.images.append((src.strip(), alt.strip()))

    def handle_data(self, data: str) -> None:
        if self._in_a:
            txt = data.strip()
            if txt:
                self._a_text_parts.append(txt)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._in_a:
            text = " ".join(dict.fromkeys(self._a_text_parts)).strip()
            self.links.append((self._a_href, text))
            self._in_a = False
            self._a_href = ""
            self._a_text_parts = []


def _strip_tags(fragment: str) -> str:
    no_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", no_script)
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def discover_category_urls(homepage_html: str, base_url: str) -> list[str]:
    """Anasayfa HTML menüsünden kategori URL'lerini otomatik keşfeder."""
    base = base_url.rstrip("/")
    base_host = urllib.parse.urlparse(base).netloc.lower()
    parser = _LinkAndImageExtractor()
    parser.feed(homepage_html)

    discovered: list[str] = [base + "/"]
    seen: set[str] = {base + "/"}

    for href, label in parser.links:
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        full = urllib.parse.urljoin(base + "/", href)
        parsed = urllib.parse.urlparse(full)
        if parsed.netloc.lower() != base_host:
            continue
        path = parsed.path.rstrip("/") or "/"
        low_path = path.lower()
        if low_path in NON_CATEGORY_SLUGS or "/uploads/" in low_path or "/sayfa/" in low_path:
            continue
        # Tek segmentli kategori linkleri (örn: /b-serisi-icin, /ofis-ticari)
        segments = [s for s in path.split("/") if s]
        if len(segments) == 1 and label and len(label) <= 45:
            if not any(tok in low_path for tok in ("niimbot-", "etiket-makinesi", "yazici", "sozlesme", "politika")):
                norm = f"{base}/{segments[0]}"
                if norm not in seen:
                    seen.add(norm)
                    discovered.append(norm)

    for fallback_path in DEFAULT_CATEGORY_PATHS:
        norm = f"{base}{fallback_path}" if fallback_path != "/" else f"{base}/"
        if norm not in seen:
            seen.add(norm)
            discovered.append(norm)

    return discovered


def discover_pagination_urls(page_html: str, current_url: str, max_pages: int = 5) -> list[str]:
    """Sayfa içindeki /sayfa/2, /sayfa/3 gibi sayfalama linklerini bulur."""
    base_clean = re.sub(r"/sayfa/\d+/?$", "", current_url.rstrip("/"))
    pages = sorted({int(m) for m in PAGINATION_RE.findall(page_html) if 2 <= int(m) <= max_pages})
    return [f"{base_clean}/sayfa/{num}" for num in pages]


def _extract_product_blocks(page_html: str) -> list[str]:
    """Entegra ürün kartı bloklarını ayrıştırır (farklı tema sınıf adlarına dayanıklı)."""
    # 1) Ortak Entegra ürün kartı kapsayıcılarına göre böl
    split_pattern = re.compile(
        r'(?=<div[^>]+class="[^"]*(?:product-item|product-card|product-box|urun-kart|prd-card|item-product)[^"]*")',
        re.IGNORECASE,
    )
    chunks = split_pattern.split(page_html)
    if len(chunks) > 2:
        return [c for c in chunks[1:] if "TL" in c]

    # 2) Fallback: 'Sepete Ekle' veya 'Stok Tükenmiş' aksiyonlarına göre geriye pencere al
    blocks: list[str] = []
    for match in re.finditer(r"(?:Sepete Ekle|Stok T[üu]kenmi[şs])", page_html, re.IGNORECASE):
        start = max(0, match.start() - 2600)
        end = min(len(page_html), match.end() + 120)
        blocks.append(page_html[start:end])
    return blocks


def parse_site_html(page_html: str, base_url: str = "https://www.niimbotturkiye.com", category_hint: str = "Genel") -> list[Product]:
    """Bir niimbotturkiye.com HTML sayfasından tüm ürünleri ayrıştırır."""
    base = base_url.rstrip("/")
    base_host = urllib.parse.urlparse(base).netloc.lower()
    products: list[Product] = []
    seen_urls: set[str] = set()

    for block in _extract_product_blocks(page_html):
        text = _strip_tags(block)
        prices = [_parse_tr_price(p) for p in PRICE_RE.findall(text)]
        if not prices:
            continue

        # İki fiyat varsa ilki üstü çizili piyasa fiyatı, sonuncusu güncel satış fiyatıdır
        if len(prices) >= 2 and prices[0] > prices[-1]:
            original_price: float | None = prices[0]
            sale_price = prices[-1]
        else:
            original_price = None
            sale_price = prices[-1]

        disc_match = DISCOUNT_RE.search(text)
        discount_pct = int(disc_match.group(1)) if disc_match else (
            round(((original_price - sale_price) / original_price) * 100)
            if original_price and original_price > sale_price > 0
            else 0
        )

        parser = _LinkAndImageExtractor()
        parser.feed(block)

        # Ürün başlığı ve linkini bul
        product_url = ""
        product_name = ""
        for href, label in parser.links:
            if not href or href.startswith(("#", "javascript:")):
                continue
            full = urllib.parse.urljoin(base + "/", href)
            parsed = urllib.parse.urlparse(full)
            if parsed.netloc.lower() != base_host:
                continue
            path = parsed.path.rstrip("/")
            if not path or path.lower() in NON_CATEGORY_SLUGS or "/sayfa/" in path.lower():
                continue
            cleaned_label = re.sub(r"\s+", " ", label).strip()
            if len(cleaned_label) > len(product_name) and turkish_lower(cleaned_label) not in ("sepete ekle", "incele", "niimbot"):
                product_name = cleaned_label
                product_url = full

        # Başlık link textinde kısaysa img alt metninden tamamla
        image_url = ""
        for src, alt in parser.images:
            full_img = urllib.parse.urljoin(base + "/", src)
            if "/uploads/urunler/" in full_img.lower() or not image_url:
                image_url = full_img
            if len(alt) > len(product_name) and "niimbot" in turkish_lower(alt):
                product_name = alt

        if not product_name or not product_url or product_url in seen_urls:
            continue
        if "niimbot" not in turkish_lower(product_name) and "etiket" not in turkish_lower(product_name):
            continue

        seen_urls.add(product_url)
        low_text = turkish_lower(text)
        in_stock = "stok tükenmiş" not in low_text and "stok tukenmis" not in low_text
        is_new = " yeni " in f" {low_text} "

        series, ptype, ptech = _infer_series_and_type(product_name, category_hint)
        compatible: list[str] = []
        if ptype in (ProductType.LABEL_ROLL, ProductType.RIBBON):
            if series == "B_SERIES_ROLL":
                compatible = ["B1", "B21S", "B21_PRO"]
            elif series == "D_SERIES_ROLL":
                compatible = ["D11"]
            elif series in ("M2_ROLL", "M2_RIBBON"):
                compatible = ["M2_H"]
            elif series in ("N1_ROLL", "N1_RIBBON"):
                compatible = ["N1"]

        highlights: list[str] = []
        if "ücretsiz kargo" in low_text:
            highlights.append("Ücretsiz Kargo")
        if discount_pct > 0:
            highlights.append(f"%{discount_pct} İndirim")
        if "300dpi" in low_text or "300 dpi" in low_text:
            highlights.append("300 DPI HD Baskı")
        if not in_stock:
            highlights.append("Stok Tükenmiş")

        products.append(
            Product(
                sku=_make_sku_from_url(product_url),
                name=product_name,
                series=series,
                product_type=ptype,
                category=category_hint,
                price_try=sale_price,
                original_price_try=original_price,
                discount_percent=discount_pct,
                in_stock=in_stock,
                stock_qty=10 if in_stock else 0,
                is_new=is_new,
                is_trending=discount_pct >= 18 and in_stock,
                print_tech=ptech,
                dpi=300 if ("300dpi" in low_text or "300 dpi" in low_text) else (203 if ptype == ProductType.PRINTER else None),
                compatible_series=compatible,
                highlights=highlights,
                url=product_url,
                image_url=image_url,
            )
        )

    return products


def _default_fetch_html(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; NiimbotTurkiye-AIAgent/0.2; +https://www.niimbotturkiye.com)",
            "Accept-Language": "tr-TR,tr;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def crawl_live_site(
    base_url: str = "https://www.niimbotturkiye.com",
    max_pages_per_category: int = 4,
    fetcher: Callable[[str], str] | None = None,
) -> dict[str, object]:
    """niimbotturkiye.com anasayfa + tüm kategorileri canlı tarar ve Product listesi döner."""
    fetch = fetcher or _default_fetch_html
    base = base_url.rstrip("/")

    homepage_html = fetch(base + "/")
    category_urls = discover_category_urls(homepage_html, base)

    by_url: dict[str, Product] = {}
    pages_crawled = 0

    # Önce anasayfayı ayrıştır
    pages_crawled += 1
    for p in parse_site_html(homepage_html, base_url=base, category_hint="Anasayfa"):
        by_url[p.url] = p

    visited: set[str] = {base + "/"}
    for cat_url in category_urls:
        if cat_url in visited:
            continue
        visited.add(cat_url)
        slug = urllib.parse.urlparse(cat_url).path.strip("/") or "Genel"
        cat_label = slug.replace("-", " ").title()
        try:
            html_doc = fetch(cat_url)
            pages_crawled += 1
        except (urllib.error.URLError, TimeoutError, OSError):
            continue

        for p in parse_site_html(html_doc, base_url=base, category_hint=cat_label):
            by_url[p.url] = p

        # Alt sayfaları (/sayfa/2, /sayfa/3 ...) tara
        for page_url in discover_pagination_urls(html_doc, cat_url, max_pages=max_pages_per_category):
            if page_url in visited:
                continue
            visited.add(page_url)
            try:
                sub_html = fetch(page_url)
                pages_crawled += 1
            except (urllib.error.URLError, TimeoutError, OSError):
                continue
            for p in parse_site_html(sub_html, base_url=base, category_hint=cat_label):
                by_url[p.url] = p

    return {
        "products": list(by_url.values()),
        "pages_crawled": pages_crawled,
        "categories_checked": len(category_urls),
    }
