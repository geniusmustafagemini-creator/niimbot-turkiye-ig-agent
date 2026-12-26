"""Uçtan uca birim ve entegrasyon testleri (harici test bağımlılığı olmadan)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fastapi import HTTPException
from PIL import Image

from niimbot_agent.api import create_app
from niimbot_agent.config import Settings
from niimbot_agent.knowledge.compatibility import check_roll_compatibility
from niimbot_agent.knowledge.entegra_sync import parse_entegra_xml
from niimbot_agent.knowledge.site_sync import crawl_live_site, parse_site_html
from niimbot_agent.models import ApprovalStatus, DMIncomingMessage, DMIntent
from niimbot_agent.orchestrator import NiimbotOrchestrator


def _make_test_settings(tmp_dir: Path) -> Settings:
    data_dir = tmp_dir / "data"
    out_dir = tmp_dir / "output"
    data_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    return Settings(
        project_root=tmp_dir,
        data_dir=data_dir,
        output_dir=out_dir,
        db_path=data_dir / "test.db",
        site_base_url="https://www.niimbotturkiye.com",
        entegra_xml_url="",
        llm_provider="mock",
        gemini_api_key="",
        gemini_model="gemini-2.5-flash",
        openai_api_key="",
        openai_model="gpt-4o-mini",
        ig_business_account_id="",
        ig_access_token="",
        ig_webhook_verify_token="test-token-123",
        ig_graph_api_version="v21.0",
        dry_run_publish=True,
    )


class TestNiimbotAgentPrototype(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.settings = _make_test_settings(self.tmp_path)
        self.orch = NiimbotOrchestrator(self.settings)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_seed_catalog_loaded_and_searchable(self) -> None:
        self.assertGreaterEqual(self.orch.store.count(), 10)
        results = self.orch.store.search("parfüm şeffaf")
        self.assertTrue(len(results) >= 1)

    def test_entegra_xml_sync(self) -> None:
        sample_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <Products>
            <Product>
                <Product_code>NIIM-TEST-B21PRO</Product_code>
                <Name>NiiMbot B21 Pro Test Etiket Makinesi 300dpi</Name>
                <Category>HD Pro Serisi</Category>
                <Price>3299.00</Price>
                <ListPrice>3899.00</ListPrice>
                <Stock>15</Stock>
                <Url>https://www.niimbotturkiye.com/test-b21-pro</Url>
            </Product>
        </Products>
        """
        products = parse_entegra_xml(sample_xml)
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0].series, "B21_PRO")
        self.assertEqual(products[0].discount_percent, 15)

        xml_file = self.tmp_path / "entegra.xml"
        xml_file.write_text(sample_xml, encoding="utf-8")
        sync_res = self.orch.sync_catalog(xml_file=xml_file)
        self.assertEqual(sync_res["synced_count"], 1)
        self.assertIsNotNone(self.orch.store.get_by_sku("NIIM-TEST-B21PRO"))

    def test_strict_compatibility_rules(self) -> None:
        ok, _ = check_roll_compatibility("B21_PRO", "B21_PRO_SPECIAL_ROLL")
        self.assertTrue(ok)
        ok_bad, reason = check_roll_compatibility("B1", "D_SERIES_ROLL")
        self.assertFalse(ok_bad)
        self.assertIn("çalışmaz", reason)

    def test_dm_shipping_label_recommends_only_b4(self) -> None:
        res = self.orch.handle_dm(
            DMIncomingMessage(
                sender_id="u1",
                text="B21S ile 100x150 Trendyol kargo etiketi basabilir miyim?",
                channel="dm",
            )
        )["response"]
        self.assertEqual(res.intent, DMIntent.SHIPPING_LABEL_QUESTION)
        self.assertIn("NIIM-B4-SPACEBLUE", res.recommended_skus)
        self.assertIn("B4", res.reply_text)
        self.assertFalse(res.needs_human_handoff)

    def test_dm_color_and_gold_recommends_m2h(self) -> None:
        res = self.orch.handle_dm(
            DMIncomingMessage(
                sender_id="u2",
                text="Parfüm şişesine şeffaf üzerine altın yaldız renkli baskı istiyorum",
                channel="dm",
            )
        )["response"]
        self.assertEqual(res.intent, DMIntent.COLOR_PRINT_QUESTION)
        self.assertIn("NIIM-M2H-SPACEBLUE", res.recommended_skus)
        self.assertTrue(any("utm_source=instagram" in link for link in res.recommended_links))

    def test_dm_support_and_kvkk_triggers_human_handoff(self) -> None:
        res = self.orch.handle_dm(
            DMIncomingMessage(
                sender_id="u3",
                text="Siparişim arızalı geldi iade istiyorum tel: 0532 555 44 33",
                channel="dm",
            )
        )["response"]
        self.assertEqual(res.intent, DMIntent.ESCALATION_SUPPORT)
        self.assertTrue(res.needs_human_handoff)
        self.assertTrue(res.kvkk_warning_triggered)

    def test_comment_link_trigger(self) -> None:
        res = self.orch.handle_dm(
            DMIncomingMessage(
                sender_id="u4",
                sender_username="alici_test",
                text="LİNK alabilir miyim",
                channel="comment",
                post_product_sku="NIIM-B1-SPACEBLUE",
            )
        )["response"]
        self.assertEqual(res.intent, DMIntent.COMMENT_LINK_TRIGGER)
        self.assertIn("NIIM-B1-SPACEBLUE", res.recommended_skus)
        self.assertIn("utm_campaign=ig_comment_to_dm", res.reply_text)

    def test_weekly_plan_visual_rendering_and_approval_lifecycle(self) -> None:
        drafts = self.orch.generate_and_enqueue_weekly_plan(render_visuals=True)
        self.assertEqual(len(drafts), 3)

        expected_counts = {"carousel": 3, "story": 2, "reels": 1}
        for d in drafts:
            self.assertEqual(d.status, ApprovalStatus.PENDING)
            self.assertEqual(len(d.visual_asset_paths), expected_counts[d.format.value])
            for raw_path in d.visual_asset_paths:
                img_path = Path(raw_path)
                self.assertTrue(img_path.exists())
                with Image.open(img_path) as im:
                    expected_h = 1920 if d.format.value in ("story", "reels") else 1350
                    self.assertEqual(im.size, (1080, expected_h))

        # İlk taslağı @niimbot Butik & Mermer sahnesiyle yeniden tasarla
        first_id = drafts[0].id
        assert first_id is not None
        redesigned = self.orch.redesign_draft(first_id, theme="boutique_marble")
        self.assertEqual(redesigned.design_theme, "boutique_marble")
        self.assertTrue(all("boutique_marble" in p for p in redesigned.visual_asset_paths))

        # Kendi fotoğrafından @niimbot post üretimi
        sample_buf = Path(redesigned.visual_asset_paths[0]).read_bytes()
        custom_out = self.orch.visual_agent.render_custom_photo_post(
            photo_bytes=sample_buf,
            headline="Mutfakta Düzen",
            subtitle="Niimbot B21S",
        )
        self.assertTrue(custom_out.exists())
        with Image.open(custom_out) as cim:
            self.assertEqual(cim.size, (1080, 1350))

        # Onayla ve dry-run yayınla
        pub = self.orch.approve_and_publish(first_id, reviewer_note="Uygun")
        self.assertEqual(pub["draft"].status, ApprovalStatus.PUBLISHED)
        self.assertEqual(pub["publish_result"]["mode"], "dry_run")

        # İkinci taslağı reddet
        second_id = drafts[1].id
        assert second_id is not None
        rej = self.orch.queue.update_status(second_id, ApprovalStatus.REJECTED, reviewer_note="Görsel değişecek")
        self.assertIsNotNone(rej)
        self.assertEqual(rej.status, ApprovalStatus.REJECTED)

    def test_fastapi_routes_and_webhook(self) -> None:
        app = create_app(self.settings)
        route_map = {(tuple(r.methods)[0], r.path): r.endpoint for r in app.routes if hasattr(r, "methods")}

        health = route_map[("GET", "/health")]()
        self.assertEqual(health["status"], "ok")
        self.assertEqual(health["instagram_mode"], "dry_run")

        dashboard_resp = route_map[("GET", "/")]()
        self.assertIn("Niimbot Türkiye", dashboard_resp.body.decode("utf-8"))

        drafts = route_map[("POST", "/agents/content/generate-weekly")](render_visuals=True)
        self.assertEqual(len(drafts), 3)
        asset_name = Path(drafts[0]["visual_asset_paths"][0]).name
        asset_resp = route_map[("GET", "/assets/{filename}")](filename=asset_name)
        self.assertEqual(asset_resp.media_type, "image/png")
        with self.assertRaises(HTTPException):
            route_map[("GET", "/assets/{filename}")](filename="../nonexistent.png")

        verify_fn = route_map[("GET", "/webhooks/instagram")]
        ok_resp = verify_fn(hub_mode="subscribe", hub_verify_token="test-token-123", hub_challenge="CHALLENGE_OK")
        self.assertEqual(ok_resp.body.decode("utf-8"), "CHALLENGE_OK")

        with self.assertRaises(HTTPException):
            verify_fn(hub_mode="subscribe", hub_verify_token="wrong-token", hub_challenge="X")

        webhook_post = route_map[("POST", "/webhooks/instagram")]
        event_res = webhook_post(
            {
                "entry": [
                    {
                        "messaging": [{"sender": {"id": "ig_99"}, "message": {"text": "Kurdele baskı yapan model var mı?"}}],
                        "changes": [
                            {
                                "field": "comments",
                                "value": {"text": "FİYAT", "from": {"id": "ig_77", "username": "yorumcu"}},
                            }
                        ],
                    }
                ]
            }
        )
        self.assertEqual(event_res["processed_events"], 2)
        self.assertEqual(event_res["events"][0]["intent"], "color_print_question")
        self.assertEqual(event_res["events"][1]["intent"], "comment_link_trigger")

    def test_live_site_html_parser_and_crawler(self) -> None:
        homepage_html = """
        <html><body>
          <nav>
            <a href="/b-serisi-icin">B Serisi İçin</a>
            <a href="/iletisim">İletişim</a>
          </nav>
          <div class="product-item">
            <a href="/niimbot-b1-uzay-mavisi">
              <img src="/uploads/urunler/b1.webp" alt="NiiMbot B1 Etiket Makinesi Uzay Mavisi" />
              NiiMbot B1 Etiket Makinesi Uzay Mavisi, Bluetooth
            </a>
            <span>Yeni</span><span>Ücretsiz Kargo</span>
            <span>%21</span><span>1.776,67 TL</span><span>1.399,00 TL</span>
            <button>Sepete Ekle</button>
          </div>
        </body></html>
        """
        cat_page_1 = """
        <html><body>
          <div class="product-item">
            <a href="/40x30mm-seffaf-etiket">
              <img src="/uploads/urunler/40x30.webp" alt="NiiMbot 40x30mm Şeffaf Etiket" />
              NiiMbot 40x30mm Şeffaf Etiket B21/B1/B3S İçin 230 Adet
            </a>
            <span>%10</span><span>666,56 TL</span><span>599,90 TL</span>
            <button>Sepete Ekle</button>
          </div>
          <div class="product-item">
            <a href="/40x20mm-beyaz-etiket">
              <img src="/uploads/urunler/40x20.webp" alt="NiiMbot 40x20mm Beyaz Etiket" />
              NiiMbot 40x20mm Beyaz Etiket B21/B1/B3S İçin 320 Adet
            </a>
            <span>%19</span><span>555,44 TL</span><span>449,00 TL</span>
            <span>Stok Tükenmiş</span>
          </div>
          <a href="/b-serisi-icin/sayfa/2">2</a>
        </body></html>
        """
        cat_page_2 = """
        <html><body>
          <div class="product-item">
            <a href="/niimbot-m2-h-uzay-mavisi">
              <img src="/uploads/urunler/m2h.webp" alt="NiiMbot M2_H Etiket Yazıcı 300dpi" />
              NiiMbot M2_H Etiket Yazıcı, Uzay Mavisi, 300dpi Termal Transfer
            </a>
            <span>%10</span><span>6.665,56 TL</span><span>5.999,00 TL</span>
            <button>Sepete Ekle</button>
          </div>
        </body></html>
        """

        pages = {
            "https://www.niimbotturkiye.com/": homepage_html,
            "https://www.niimbotturkiye.com/b-serisi-icin": cat_page_1,
            "https://www.niimbotturkiye.com/b-serisi-icin/sayfa/2": cat_page_2,
        }

        def fake_fetch(url: str) -> str:
            if url in pages:
                return pages[url]
            raise OSError(f"404: {url}")

        parsed_home = parse_site_html(homepage_html, base_url="https://www.niimbotturkiye.com")
        self.assertEqual(len(parsed_home), 1)
        self.assertEqual(parsed_home[0].price_try, 1399.00)
        self.assertEqual(parsed_home[0].original_price_try, 1776.67)
        self.assertEqual(parsed_home[0].discount_percent, 21)
        self.assertTrue(parsed_home[0].in_stock)

        crawled = crawl_live_site(base_url="https://www.niimbotturkiye.com", fetcher=fake_fetch)
        items = {p.url: p for p in crawled["products"]}  # type: ignore[union-attr]
        self.assertEqual(len(items), 4)
        self.assertEqual(crawled["pages_crawled"], 3)
        self.assertTrue(items["https://www.niimbotturkiye.com/40x30mm-seffaf-etiket"].in_stock)
        self.assertFalse(items["https://www.niimbotturkiye.com/40x20mm-beyaz-etiket"].in_stock)
        self.assertEqual(items["https://www.niimbotturkiye.com/niimbot-m2-h-uzay-mavisi"].series, "M2_H")


if __name__ == "__main__":
    unittest.main()
