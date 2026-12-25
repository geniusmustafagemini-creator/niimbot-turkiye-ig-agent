"""Entegra E-Ticaret XML akışı ayrıştırıcısı ve niimbotturkiye.com katalog tohum verisi."""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
from typing import Iterable

from niimbot_agent.models import PrintTechnology, Product, ProductType


def build_seed_catalog(base_url: str = "https://www.niimbotturkiye.com") -> list[Product]:
    """niimbotturkiye.com üzerindeki gerçek ürün yapısına dayalı başlangıç kataloğu."""
    base = base_url.rstrip("/")
    return [
        Product(
            sku="NIIM-B1-SPACEBLUE",
            name="NiiMbot B1 Etiket Makinesi Uzay Mavisi, Bluetooth Kablosuz Taşınabilir - USB Şarjlı",
            series="B1",
            product_type=ProductType.PRINTER,
            category="Ofis & Ticari",
            price_try=1399.00,
            original_price_try=1776.67,
            discount_percent=21,
            in_stock=True,
            stock_qty=42,
            is_new=True,
            is_trending=True,
            print_tech=PrintTechnology.DIRECT_THERMAL,
            dpi=203,
            width_mm_range="20-50 mm",
            compatible_series=["B_SERIES_ROLL"],
            use_cases=["ofis", "butik", "fiyat etiketi", "barkod", "ev düzeni"],
            highlights=[
                "Ücretsiz Kargo",
                "Mürekkepsiz direkt termal baskı",
                "iOS & Android Bluetooth bağlantı",
                "%100 Orijinal Türkiye Distribütör Garantisi",
            ],
            url=f"{base}/niimbot-b1-etiket-makinesi-uzay-mavisi",
        ),
        Product(
            sku="NIIM-B21S-MINT",
            name="NiiMbot B21S Etiket Makinesi Nane Yeşili, Kablosuz Taşınabilir Bluetooth - USB Şarjlı",
            series="B21S",
            product_type=ProductType.PRINTER,
            category="Ofis & Ticari",
            price_try=2499.00,
            original_price_try=3332.22,
            discount_percent=25,
            in_stock=True,
            stock_qty=28,
            is_new=False,
            is_trending=True,
            print_tech=PrintTechnology.DIRECT_THERMAL,
            dpi=203,
            width_mm_range="20-50 mm",
            compatible_series=["B_SERIES_ROLL"],
            use_cases=["küçük işletme", "butik", "kuyumcu", "fiyat etiketi", "kavanoz"],
            highlights=[
                "%25 Kampanya İndirimi",
                "Retro tasarım + 20-50 mm etiket genişliği",
                "1 rulo başlangıç etiketi kutu içi dahil",
            ],
            url=f"{base}/niimbot-b21s-etiket-makinesi-nane-yesili",
        ),
        Product(
            sku="NIIM-B21PRO-WHT",
            name="NiiMbot B21 Pro Etiket Makinesi Beyaz, 300dpi, Kablosuz Taşınabilir Bluetooth - USB Şarjlı",
            series="B21_PRO",
            product_type=ProductType.PRINTER,
            category="HD Pro Serisi",
            price_try=3499.00,
            original_price_try=3887.78,
            discount_percent=10,
            in_stock=True,
            stock_qty=35,
            is_new=False,
            is_trending=True,
            print_tech=PrintTechnology.DIRECT_THERMAL,
            dpi=300,
            width_mm_range="20-50 mm",
            compatible_series=["B_SERIES_ROLL", "B21_PRO_SPECIAL_ROLL"],
            use_cases=["logo baskı", "fotoğraf etiketi", "parfüm şişesi", "kozmetik", "küçük işletme", "not"],
            highlights=[
                "300 DPI HD baskı netliği",
                "Özel rulolarla kırmızı+siyah çift renk baskı",
                "Fotoğraf ve ince logo detayları için ideal",
            ],
            url=f"{base}/niimbot-b21-pro-etiket-makinesi-beyaz",
        ),
        Product(
            sku="NIIM-M2H-SPACEBLUE",
            name="NiiMbot M2_H Etiket Yazıcı, Uzay Mavisi, 300dpi, 20-50mm Termal Transfer Renkli Şerit Baskı",
            series="M2_H",
            product_type=ProductType.PRINTER,
            category="Renkli Baskı",
            price_try=5999.00,
            original_price_try=6665.56,
            discount_percent=10,
            in_stock=True,
            stock_qty=14,
            is_new=True,
            is_trending=True,
            print_tech=PrintTechnology.THERMAL_TRANSFER,
            dpi=300,
            width_mm_range="20-50 mm",
            compatible_series=["M2_ROLL", "M2_RIBBON"],
            use_cases=["renkli baskı", "altın yaldız", "laboratuvar", "kuyumcu", "dış mekan", "parfüm"],
            highlights=[
                "300 DPI + Termal Transfer teknolojisi",
                "8-10 yıl solmayan kalıcı baskı",
                "Renkli ribon şerit desteği (siyah, beyaz, kırmızı, mavi, altın)",
            ],
            url=f"{base}/niimbot-m2-h-etiket-yazici-uzay-mavisi",
        ),
        Product(
            sku="NIIM-N1-WHT",
            name="NiiMbot N1 Etiket Makinesi, Beyaz, Renkli Ribon & Kurdele Baskı Destekli, Bluetooth",
            series="N1",
            product_type=ProductType.PRINTER,
            category="Renkli Baskı",
            price_try=1799.00,
            original_price_try=2221.11,
            discount_percent=19,
            in_stock=True,
            stock_qty=19,
            is_new=True,
            is_trending=False,
            print_tech=PrintTechnology.THERMAL_TRANSFER,
            dpi=203,
            width_mm_range="12-15 mm",
            compatible_series=["N1_ROLL", "N1_RIBBON"],
            use_cases=["kurdele baskı", "hediye paketleme", "çiçekçi", "ev düzeni", "renkli etiket"],
            highlights=[
                "Yeni Ürün - %19 İndirim",
                "Hem etiket hem saten kurdele üzerine renkli ribon baskı",
                "Özel günler ve butik paketleme için ideal",
            ],
            url=f"{base}/niimbot-n1-etiket-makinesi-beyaz",
        ),
        Product(
            sku="NIIM-D11H-WHT",
            name="NiiMbot D11-H Taşınabilir Mini Kablosuz Etiket Yazıcı, Beyaz (300 DPI)",
            series="D11",
            product_type=ProductType.PRINTER,
            category="Kişisel & Ev Kullanımı",
            price_try=1199.00,
            original_price_try=1399.00,
            discount_percent=14,
            in_stock=True,
            stock_qty=30,
            is_new=False,
            is_trending=False,
            print_tech=PrintTechnology.DIRECT_THERMAL,
            dpi=300,
            width_mm_range="12-15 mm",
            compatible_series=["D_SERIES_ROLL"],
            use_cases=["ev", "mutfak", "baharatlık", "kablo etiketleme", "okul eşyası"],
            highlights=[
                "Avuç içine sığan ultra kompakt gövde",
                "Kablo, baharatlık ve kişisel düzen için ideal",
            ],
            url=f"{base}/niimbot-d11-h-etiket-yazici-beyaz",
        ),
        Product(
            sku="NIIM-B4-SPACEBLUE",
            name="NiiMbot B4 Kargo Etiket Yazıcı, Uzay Mavisi, 20-110mm Genişlik Bluetooth",
            series="B4",
            product_type=ProductType.PRINTER,
            category="Ofis & Ticari",
            price_try=4299.00,
            original_price_try=4799.00,
            discount_percent=10,
            in_stock=True,
            stock_qty=12,
            is_new=False,
            is_trending=False,
            print_tech=PrintTechnology.DIRECT_THERMAL,
            dpi=203,
            width_mm_range="20-110 mm",
            compatible_series=["B4_ROLL"],
            use_cases=["kargo etiketi", "e-ticaret", "pazaryeri barkod", "depo"],
            highlights=[
                "100x150 mm (4x6 inç) kargo etiketi desteği",
                "E-ticaret ve depo operasyonları için hızlı baskı",
            ],
            url=f"{base}/niimbot-b4-kargo-etiket-yazici",
        ),
        # Etiket Ruloları & Şeritleri
        Product(
            sku="NIIM-ROLL-B-50X30-WHT",
            name="NiiMbot 50x30mm Beyaz Etiket B21/B1/B3S İçin 230 Adet Yırtılmaz, Sudan ve Yağdan Etkilenmez",
            series="B_SERIES_ROLL",
            product_type=ProductType.LABEL_ROLL,
            category="B Serisi İçin",
            price_try=399.90,
            original_price_try=487.78,
            discount_percent=18,
            in_stock=True,
            stock_qty=120,
            is_new=False,
            is_trending=True,
            width_mm_range="50x30 mm",
            compatible_series=["B1", "B21S", "B21_PRO"],
            use_cases=["barkod", "fiyat", "kavanoz", "ofis"],
            highlights=["230 Adet", "Su ve yağ dayanıklı", "Orijinal NFC çipli rulo"],
            url=f"{base}/b-serisi-icin/50x30mm-beyaz-etiket-230-adet",
        ),
        Product(
            sku="NIIM-ROLL-B-40X30-CLR",
            name="NiiMbot 40x30mm Şeffaf Etiket B21/B1/B3S İçin 230 Adet Yırtılmaz, Sudan ve Yağdan Etkilenmez",
            series="B_SERIES_ROLL",
            product_type=ProductType.LABEL_ROLL,
            category="B Serisi İçin",
            price_try=599.90,
            original_price_try=666.56,
            discount_percent=10,
            in_stock=True,
            stock_qty=85,
            is_new=False,
            is_trending=True,
            width_mm_range="40x30 mm",
            compatible_series=["B1", "B21S", "B21_PRO"],
            use_cases=["şeffaf etiket", "parfüm şişesi", "cam kavanoz", "kozmetik"],
            highlights=["Şeffaf zemin", "230 Adet", "Cam ve kozmetik ambalajında pürüzsüz görünüm"],
            url=f"{base}/b-serisi-icin/40x30mm-seffaf-etiket-230-adet",
        ),
        Product(
            sku="NIIM-ROLL-B-50X50-RND-CLR",
            name="NiiMbot 50x50mm Yuvarlak Şeffaf Etiket B21/B1/B3S İçin 150 Adet Yırtılmaz, Sudan ve Yağdan Etkilenmez",
            series="B_SERIES_ROLL",
            product_type=ProductType.LABEL_ROLL,
            category="B Serisi İçin",
            price_try=599.90,
            original_price_try=666.56,
            discount_percent=10,
            in_stock=True,
            stock_qty=64,
            is_new=False,
            is_trending=True,
            width_mm_range="50x50 mm (Yuvarlak)",
            compatible_series=["B1", "B21S", "B21_PRO"],
            use_cases=["kavanoz kapağı", "butik paket mühür", "kozmetik", "hediye"],
            highlights=["Yuvarlak şeffaf tasarım", "150 Adet", "Paket mühürleme ve kavanoz kapağı için favori"],
            url=f"{base}/b-serisi-icin/50x50mm-yuvarlak-seffaf-etiket-150-adet",
        ),
        Product(
            sku="NIIM-ROLL-D-CABLE-WHT",
            name="NiiMbot D11 Kablo Etiketi 12,5x109mm Beyaz (60 Adet) Yırtılmaz, Sudan ve Yağdan Etkilenmez",
            series="D_SERIES_ROLL",
            product_type=ProductType.LABEL_ROLL,
            category="D Serisi İçin",
            price_try=499.00,
            original_price_try=554.44,
            discount_percent=10,
            in_stock=True,
            stock_qty=70,
            is_new=False,
            is_trending=True,
            width_mm_range="12,5x109 mm",
            compatible_series=["D11"],
            use_cases=["kablo düzeni", "modem", "şarj kablosu", "ofis IT"],
            highlights=["60 Adet", "Kabloya sarılarak sabitlenen özel kesim"],
            url=f"{base}/d-serisi-icin/d11-kablo-etiketi-12-5x109mm-beyaz",
        ),
        Product(
            sku="NIIM-ROLL-B21PRO-REDBLK",
            name="NiiMbot T50x30mm 230 Adet Kırmızı & Siyah Çift Renk Etiket (Sadece B21 Pro)",
            series="B21_PRO_SPECIAL_ROLL",
            product_type=ProductType.LABEL_ROLL,
            category="B Serisi İçin",
            price_try=649.00,
            original_price_try=720.00,
            discount_percent=10,
            in_stock=True,
            stock_qty=40,
            is_new=True,
            is_trending=False,
            width_mm_range="50x30 mm",
            compatible_series=["B21_PRO"],
            use_cases=["indirim etiketi", "uyarı etiketi", "çift renk", "butik"],
            highlights=["Aynı etikette kırmızı+siyah baskı", "Yalnızca B21 Pro ile uyumlu"],
            url=f"{base}/b-serisi-icin/b21pro-kirmizi-siyah-cift-renk-etiket",
        ),
        Product(
            sku="NIIM-RIBBON-M2-GOLD",
            name="NiiMbot M2_H Altın Renkli Termal Transfer Ribon Şerit (3 Rulo Etiket Kapasiteli)",
            series="M2_RIBBON",
            product_type=ProductType.RIBBON,
            category="Renkli Baskı",
            price_try=549.00,
            original_price_try=610.00,
            discount_percent=10,
            in_stock=True,
            stock_qty=22,
            is_new=True,
            is_trending=False,
            width_mm_range="M2_H Uyumlu",
            compatible_series=["M2_H"],
            use_cases=["altın yaldız görünüm", "parfüm", "lüks ambalaj", "şeffaf etiket üstü baskı"],
            highlights=["1 ribon ile 3 rulo etiket baskısı", "8-10 yıl solmama garantisi"],
            url=f"{base}/renkli-baski/m2-h-altin-ribon-serit",
        ),
    ]


def _find_text(elem: ET.Element, candidate_tags: Iterable[str], default: str = "") -> str:
    for tag in candidate_tags:
        node = elem.find(tag)
        if node is not None and node.text and node.text.strip():
            return node.text.strip()
    return default


def _infer_series_and_type(name: str, category: str) -> tuple[str, ProductType, PrintTechnology]:
    upper = f"{name} {category}".upper()
    if "RİBON" in upper or "RIBON" in upper or "ŞERİT" in upper or "SERIT" in upper:
        if "M2" in upper:
            return "M2_RIBBON", ProductType.RIBBON, PrintTechnology.NOT_APPLICABLE
        if "N1" in upper:
            return "N1_RIBBON", ProductType.RIBBON, PrintTechnology.NOT_APPLICABLE
    if "ETİKET" in upper and not any(k in upper for k in ("MAKİNESİ", "MAKINESI", "YAZICI", "PRINTER")):
        if "D11" in upper or "D110" in upper or "D SERİSİ" in upper:
            return "D_SERIES_ROLL", ProductType.LABEL_ROLL, PrintTechnology.NOT_APPLICABLE
        if "M2" in upper:
            return "M2_ROLL", ProductType.LABEL_ROLL, PrintTechnology.NOT_APPLICABLE
        return "B_SERIES_ROLL", ProductType.LABEL_ROLL, PrintTechnology.NOT_APPLICABLE

    if "M2_H" in upper or "M2H" in upper or " M2 " in upper:
        return "M2_H", ProductType.PRINTER, PrintTechnology.THERMAL_TRANSFER
    if "N1" in upper:
        return "N1", ProductType.PRINTER, PrintTechnology.THERMAL_TRANSFER
    if "B21 PRO" in upper or "B21PRO" in upper:
        return "B21_PRO", ProductType.PRINTER, PrintTechnology.DIRECT_THERMAL
    if "B21S" in upper or "B21" in upper:
        return "B21S", ProductType.PRINTER, PrintTechnology.DIRECT_THERMAL
    if "B4" in upper:
        return "B4", ProductType.PRINTER, PrintTechnology.DIRECT_THERMAL
    if "D11" in upper or "D110" in upper:
        return "D11", ProductType.PRINTER, PrintTechnology.DIRECT_THERMAL
    if "B1" in upper:
        return "B1", ProductType.PRINTER, PrintTechnology.DIRECT_THERMAL

    return "GENERAL", ProductType.ACCESSORY, PrintTechnology.NOT_APPLICABLE


def parse_entegra_xml(xml_text: str, base_url: str = "https://www.niimbotturkiye.com") -> list[Product]:
    """Standart Entegra / e-ticaret XML ürün çıktısını Product listesine dönüştürür."""
    root = ET.fromstring(xml_text)
    product_nodes = (
        root.findall(".//Product")
        or root.findall(".//product")
        or root.findall(".//Urun")
        or root.findall(".//urun")
    )
    products: list[Product] = []

    for node in product_nodes:
        sku = _find_text(node, ("Product_code", "StockCode", "sku", "StokKodu", "id"))
        name = _find_text(node, ("Name", "name", "UrunAdi", "Title"))
        if not sku or not name:
            continue

        category = _find_text(node, ("Category", "category", "Kategori", "mainCategory"), "Genel")
        raw_price = _find_text(node, ("Price", "price", "SatisFiyati", "SalePrice"), "0")
        raw_orig = _find_text(node, ("ListPrice", "OriginalPrice", "PiyasaFiyati"), "")
        raw_stock = _find_text(node, ("Stock", "stock", "Stok", "Quantity"), "10")
        url = _find_text(node, ("Url", "url", "Link", "ProductUrl"), f"{base_url.rstrip('/')}/arama?q={sku}")
        image_url = _find_text(node, ("Image1", "Image", "image_url", "Resim1"), "")

        try:
            price = float(raw_price.replace(",", "."))
        except ValueError:
            price = 0.0

        original_price: float | None = None
        discount = 0
        if raw_orig:
            try:
                original_price = float(raw_orig.replace(",", "."))
                if original_price > price > 0:
                    discount = round(((original_price - price) / original_price) * 100)
            except ValueError:
                original_price = None

        try:
            stock_qty = int(float(raw_stock))
        except ValueError:
            stock_qty = 0

        series, ptype, ptech = _infer_series_and_type(name, category)
        products.append(
            Product(
                sku=sku,
                name=name,
                series=series,
                product_type=ptype,
                category=category,
                price_try=price,
                original_price_try=original_price,
                discount_percent=discount,
                in_stock=stock_qty > 0,
                stock_qty=stock_qty,
                print_tech=ptech,
                url=url,
                image_url=image_url,
            )
        )

    return products


def fetch_entegra_xml(xml_url: str, base_url: str = "https://www.niimbotturkiye.com", timeout: int = 15) -> list[Product]:
    """Canlı Entegra XML URL'inden ürünleri indirir ve parse eder."""
    req = urllib.request.Request(xml_url, headers={"User-Agent": "NiimbotTurkiye-AIAgent/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        xml_bytes = resp.read()
    return parse_entegra_xml(xml_bytes.decode("utf-8", errors="replace"), base_url=base_url)
