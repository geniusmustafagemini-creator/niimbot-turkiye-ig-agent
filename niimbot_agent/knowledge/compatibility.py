"""Niimbot Türkiye katı uyumluluk ve teknik doğruluk motoru.

Bu modül, yapay zeka ajanının halüsinasyonla yanlış teknik bilgi vermesini
(ör. 'B21S kargo etiketi basar' veya 'B1 renkli basar' gibi) önlemek için
deterministik kural tabanı olarak çalışır.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PrinterSpec:
    series: str
    display_name: str
    print_tech: str
    supports_color_print: bool
    color_note: str
    supports_shipping_labels: bool
    supports_ribbon_tape: bool
    dpi: int
    width_range_mm: str
    compatible_roll_groups: tuple[str, ...]
    ideal_for: tuple[str, ...]
    requires_original_nfc_roll: bool = True


PRINTER_SPECS: dict[str, PrinterSpec] = {
    "D11": PrinterSpec(
        series="D11",
        display_name="Niimbot D11 / D110 / D11-H Serisi",
        print_tech="Direkt Termal (Mürekkepsiz)",
        supports_color_print=False,
        color_note="Siyah baskı yapar; renkli görünüm için renkli/desenli D serisi etiket ruloları kullanılabilir.",
        supports_shipping_labels=False,
        supports_ribbon_tape=False,
        dpi=203,
        width_range_mm="12-15 mm",
        compatible_roll_groups=("D_SERIES_ROLL",),
        ideal_for=("ev", "mutfak", "kavanoz", "kablo", "okul", "kisisel"),
    ),
    "B1": PrinterSpec(
        series="B1",
        display_name="Niimbot B1",
        print_tech="Direkt Termal (Mürekkepsiz)",
        supports_color_print=False,
        color_note="Direkt termal olduğu için siyah baskı yapar (renkli zeminli B serisi etiketlerle kullanılabilir).",
        supports_shipping_labels=False,
        supports_ribbon_tape=False,
        dpi=203,
        width_range_mm="20-50 mm",
        compatible_roll_groups=("B_SERIES_ROLL",),
        ideal_for=("isletme", "fiyat", "barkod", "ofis", "mutfak", "butik"),
    ),
    "B21S": PrinterSpec(
        series="B21S",
        display_name="Niimbot B21S",
        print_tech="Direkt Termal (Mürekkepsiz)",
        supports_color_print=False,
        color_note="Direkt termal siyah baskı yapar. Kargo etiketi için uygun değildir (en fazla 50 mm genişlik).",
        supports_shipping_labels=False,
        supports_ribbon_tape=False,
        dpi=203,
        width_range_mm="20-50 mm",
        compatible_roll_groups=("B_SERIES_ROLL",),
        ideal_for=("butik", "fiyat", "barkod", "kuyumcu", "hediye", "mutfak"),
    ),
    "B21_PRO": PrinterSpec(
        series="B21_PRO",
        display_name="Niimbot B21 Pro (300 DPI HD)",
        print_tech="Direkt Termal HD (300 DPI)",
        supports_color_print=True,
        color_note="Standart rulolarda siyah; özel B21 Pro çift renkli etiketlerle aynı anda kırmızı+siyah baskı yapar. Tam renkli/altın yaldız için M2_H veya N1 gerekir.",
        supports_shipping_labels=False,
        supports_ribbon_tape=False,
        dpi=300,
        width_range_mm="20-50 mm",
        compatible_roll_groups=("B_SERIES_ROLL", "B21_PRO_SPECIAL_ROLL"),
        ideal_for=("fotograf", "logo", "parfum", "kozmetik", "butik", "not", "hediye"),
    ),
    "M2_H": PrinterSpec(
        series="M2_H",
        display_name="Niimbot M2_H (300 DPI Termal Transfer)",
        print_tech="Termal Transfer (Renkli Şerit / Ribon Destekli)",
        supports_color_print=True,
        color_note="Renkli ribon (siyah, kırmızı, mavi, beyaz, altın vb.) ile renkli baskı yapar ve 8-10 yıl solmama/dış mekan kalıcılığı sunar.",
        supports_shipping_labels=False,
        supports_ribbon_tape=False,
        dpi=300,
        width_range_mm="20-50 mm",
        compatible_roll_groups=("M2_ROLL", "M2_RIBBON"),
        ideal_for=("renkli", "altin", "parfum", "kozmetik", "laboratuvar", "kuyumcu", "dis_mekan", "kalici"),
    ),
    "N1": PrinterSpec(
        series="N1",
        display_name="Niimbot N1 (Etiket & Kurdele Yazıcı)",
        print_tech="Termal Transfer (Renkli Ribon + Kurdele Destekli)",
        supports_color_print=True,
        color_note="Renkli ribon şeritleri ile hem etiket hem hediye kurdelesi üzerine renkli/altın baskı yapar.",
        supports_shipping_labels=False,
        supports_ribbon_tape=True,
        dpi=203,
        width_range_mm="12-15 mm",
        compatible_roll_groups=("N1_ROLL", "N1_RIBBON"),
        ideal_for=("kurdele", "hediye", "renkli", "cicekci", "butik", "ev"),
    ),
    "B4": PrinterSpec(
        series="B4",
        display_name="Niimbot B4 (Kargo & Geniş Etiket Yazıcı)",
        print_tech="Direkt Termal (Mürekkepsiz)",
        supports_color_print=False,
        color_note="Siyah baskı yapar; 20-110 mm genişliği ile pazaryeri ve kargo etiketleri (100x150 mm / 4x6 inç) için uygundur.",
        supports_shipping_labels=True,
        supports_ribbon_tape=False,
        dpi=203,
        width_range_mm="20-110 mm",
        compatible_roll_groups=("B4_ROLL",),
        ideal_for=("kargo", "eticaret", "depo", "barkod", "trendyol", "hepsiburada"),
    ),
}

GLOBAL_POLICY_FACTS: dict[str, str] = {
    "distributor": "niimbotturkiye.com (Assist Ofis Malzemeleri), Niimbot'un Türkiye yetkili distribütörüdür; tüm ürünler %100 orijinal ve resmi Türkiye garantilidir.",
    "shipping": "Türkiye'den gönderim, 1 iş gününde kargoya teslim (seçili ürünlerde ücretsiz kargo).",
    "nfc_rule": "Niimbot yazıcılar akıllı RFID/NFC çipli orijinal Niimbot etiket rulolarını otomatik tanır. Farklı marka muadil rulolarla sağlıklı baskı alınmaz.",
    "app_rule": "NIIMBOT mobil uygulaması iOS ve Android'de ücretsiz indirilebilir; temel etiket tasarımı, barkod, QR ve şablonlar ücretsizdir. Ekstra özel font/ikon paketleri için isteğe bağlı VIP üyelik bulunur.",
    "durability": "Orijinal Niimbot termal etiketler yırtılmaz, suya ve yağa dayanıklıdır, BPA içermez. 8-10 yıl solmayan dış mekan/yüksek dayanım için M2_H termal transfer serisi önerilir.",
}


def check_roll_compatibility(printer_series: str, roll_group: str) -> tuple[bool, str]:
    """Bir yazıcı serisi ile etiket/ribon grubu arasındaki uyumluluğu kesin kontrol eder."""
    spec = PRINTER_SPECS.get(printer_series.upper())
    if not spec:
        return False, f"'{printer_series}' modeli teknik veritabanında bulunamadı."

    normalized_roll = roll_group.upper()
    if normalized_roll in spec.compatible_roll_groups:
        return True, (
            f"{spec.display_name}, {normalized_roll} sarf malzemesi ile tam uyumludur "
            f"(desteklenen genişlik: {spec.width_range_mm})."
        )

    return False, (
        f"{spec.display_name} yalnızca {', '.join(spec.compatible_roll_groups)} grubu ile uyumludur "
        f"({spec.width_range_mm}). {normalized_roll} bu cihazla çalışmaz."
    )


def recommend_printer_series_for_need(user_text: str) -> list[str]:
    """Müşteri ihtiyacına göre katı kurallarla uygun yazıcı serilerini döndürür."""
    from niimbot_agent.text_utils import turkish_lower

    text = turkish_lower(user_text)
    picks: list[str] = []

    if any(k in text for k in ("kargo", "100x150", "4x6", "pazaryeri", "trendyol kargo", "barkod kargo")):
        picks.append("B4")

    if any(k in text for k in ("kurdele", "çelenk", "celenk", "hediye paketi", "çiçek", "cicek")):
        picks.append("N1")

    if any(
        k in text
        for k in (
            "renkli",
            "altın",
            "altin",
            "yaldız",
            "yaldiz",
            "ribon",
            "şerit",
            "serit",
            "laboratuvar",
            "kalıcı",
            "kalici",
            "solmaz",
            "dış mekan",
            "dis mekan",
        )
    ):
        if "M2_H" not in picks:
            picks.append("M2_H")
        if "kurdele" not in text and "N1" not in picks:
            picks.append("N1")

    if any(k in text for k in ("fotoğraf", "fotograf", "resim", "300 dpi", "300dpi", "hd", "parfüm", "parfum", "kozmetik", "logo")):
        if "B21_PRO" not in picks:
            picks.append("B21_PRO")
        if "M2_H" not in picks and any(k in text for k in ("parfüm", "parfum", "kozmetik", "şeffaf", "seffaf")):
            picks.append("M2_H")

    if any(k in text for k in ("kablo", "baharat", "kavanoz", "ev", "mutfak", "okul", "defter", "küçük", "kucuk", "mini")):
        if "D11" not in picks:
            picks.append("D11")
        if "B1" not in picks:
            picks.append("B1")

    if any(k in text for k in ("butik", "mağaza", "magaza", "fiyat", "barkod", "işletme", "isletme", "stok", "ofis", "kuyumcu")):
        if "B1" not in picks:
            picks.append("B1")
        if "B21S" not in picks:
            picks.append("B21S")

    if not picks:
        picks = ["B1", "B21_PRO"]

    return picks[:3]
