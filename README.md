---
title: Niimbot Turkiye IG Agent
emoji: 🏷️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Niimbot Türkiye (`@niimbot.turkiye`) — Yapay Zeka Ajan Prototipi

`niimbotturkiye.com` (Entegra E-Ticaret) ürün kataloğu ve katı Niimbot teknik uyumluluk kurallarına dayalı, **telefon tarayıcısından yönetilebilen** çoklu yapay zeka ajan prototipi.

## Telefonunuzdan 2 Dakikada Canlıya Alma (Hugging Face Spaces — Kredi Kartı Gerekmez)

1. Telefon tarayıcınızdan **https://huggingface.co/new-space** adresine girin (ücretsiz hesap açın).
2. **Space name:** `niimbot-ig-agent` yazın, **SDK:** `Docker` (Blank), **Hardware:** `CPU basic (Free)` seçin ve **Create Space** deyin.
3. Açılan sayfada **Files → Add file → Upload files** bölümünden bu klasördeki dosyaları (`Dockerfile`, `requirements.txt`, `README.md` ve `niimbot_agent/` klasörünü) yükleyip **Commit** deyin.
4. ~1-2 dakika içinde uygulama derlenir ve telefonunuzdan açabileceğiniz mobil **Onay & Yönetim Paneli** canlıya çıkar.
5. Canlı API anahtarlarını (**Settings → Variables and secrets**) bölümüne ekleyin:
   - *(Opsiyonel)* `ENTEGRA_XML_URL`: Girmezseniz ajan doğrudan **`https://www.niimbotturkiye.com/`** canlı web sitesini otomatik tarar!
   - `GEMINI_API_KEY` (veya `OPENAI_API_KEY`)
   - `IG_BUSINESS_ACCOUNT_ID`, `IG_ACCESS_TOKEN`, `IG_WEBHOOK_VERIFY_TOKEN`
   - Canlı paylaşıma hazır olduğunuzda `DRY_RUN_PUBLISH=false`

## Alternatif: Render.com (GitHub Üzerinden)
Aynı klasörü bir GitHub reposuna yükleyip **render.com → New → Blueprint** seçtiğinizde `render.yaml` ile otomatik olarak ücretsiz katmanda deploy olur.

## Özellikler
- **Mobil Yönetim Paneli (`/`):** Haftalık plan & 1080x1350/1080x1920 PNG görsel üretme, tek tıkla Onayla/Reddet, DM/yorum canlı simülasyonu, katalog arama ve Meta Webhook adresi kopyalama.
- **Katı Niimbot Uyumluluk Motoru:** Direkt termal (siyah) vs. B21 Pro (kırmızı+siyah) vs. M2_H/N1 (renkli ribon/kurdele) ve kargo etiketi (`B4`) + NFC çipli orijinal rulo kuralları.
- **Resmi Meta Graph API & KVKK Koruması:** Sipariş/iade/arıza/B2B taleplerinde otomatik insan devri, telefon/TCKN paylaşımında KVKK uyarısı.
