"""Tüm ajanları ve veri katmanlarını birleştiren orkestratör."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from niimbot_agent.agents.catalog_watcher import CatalogWatcherAgent
from niimbot_agent.agents.content_strategist import ContentStrategistAgent
from niimbot_agent.agents.dm_sales_agent import DMSalesAgent
from niimbot_agent.agents.visual_agent import VisualTemplateAgent
from niimbot_agent.config import Settings
from niimbot_agent.instagram.approval_queue import ApprovalQueue
from niimbot_agent.instagram.graph_client import InstagramGraphClient
from niimbot_agent.knowledge.catalog_store import CatalogStore
from niimbot_agent.knowledge.entegra_sync import build_seed_catalog, fetch_entegra_xml, parse_entegra_xml
from niimbot_agent.knowledge.site_sync import crawl_live_site
from niimbot_agent.llm.client import LLMClient
from niimbot_agent.models import ApprovalStatus, ContentDraft, DMIncomingMessage, DMResponse


class NiimbotOrchestrator:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings.load()
        self.store = CatalogStore(self.settings.db_path)
        self.llm = LLMClient(self.settings)
        self.watcher = CatalogWatcherAgent(self.store)
        self.dm_agent = DMSalesAgent(self.store, self.llm)
        self.strategist = ContentStrategistAgent(self.store, self.llm)
        self.visual_agent = VisualTemplateAgent(
            self.settings.output_dir,
            gemini_api_key=self.settings.gemini_api_key,
        )
        self.queue = ApprovalQueue(self.settings.db_path)
        self.ig_client = InstagramGraphClient(self.settings)

        # İlk açılışta katalog boşsa hızlı açılış için başlangıç kataloğunu yükle
        if self.store.count() == 0:
            self.sync_catalog(mode="seed", use_seed_fallback=True)

    def sync_catalog(
        self,
        xml_url: str | None = None,
        xml_file: Path | None = None,
        mode: str = "auto",
        use_seed_fallback: bool = True,
    ) -> dict[str, Any]:
        """Canlı niimbotturkiye.com web sitesinden, Entegra XML'den veya tohum veriden senkronize eder."""
        source = "seed"
        target_url = xml_url or self.settings.entegra_xml_url
        products = []
        extra_meta: dict[str, Any] = {}

        if mode == "seed":
            products = build_seed_catalog(self.settings.site_base_url)
            source = "seed"
        elif xml_file and xml_file.exists():
            products = parse_entegra_xml(xml_file.read_text(encoding="utf-8"), base_url=self.settings.site_base_url)
            source = f"xml_file:{xml_file.name}"
        elif (mode in ("auto", "xml")) and target_url:
            try:
                products = fetch_entegra_xml(target_url, base_url=self.settings.site_base_url)
                source = f"entegra_xml:{target_url}"
            except Exception as exc:
                if not use_seed_fallback:
                    raise
                source = f"seed_fallback (XML hatası: {exc})"
                products = build_seed_catalog(self.settings.site_base_url)
        elif mode in ("auto", "live_site"):
            try:
                crawl_res = crawl_live_site(base_url=self.settings.site_base_url)
                crawled_products = crawl_res["products"]
                extra_meta["pages_crawled"] = crawl_res["pages_crawled"]
                extra_meta["categories_checked"] = crawl_res["categories_checked"]
                if crawled_products:
                    products = crawled_products  # type: ignore[assignment]
                    source = f"live_site:{self.settings.site_base_url}"
                else:
                    raise RuntimeError("Canlı siteden ürün kartı ayrıştırılamadı")
            except Exception as exc:
                if not use_seed_fallback:
                    raise
                source = f"seed_fallback (Canlı site erişim hatası: {exc})"
                products = build_seed_catalog(self.settings.site_base_url)
        else:
            products = build_seed_catalog(self.settings.site_base_url)

        count = self.store.upsert_products(products)
        return {"source": source, "synced_count": count, "total_in_store": self.store.count(), **extra_meta}

    def handle_dm(self, msg: DMIncomingMessage, auto_send: bool = False) -> dict[str, Any]:
        response: DMResponse = self.dm_agent.handle_message(msg)
        delivery = None
        if auto_send and not response.needs_human_handoff:
            delivery = self.ig_client.send_dm_reply(msg.sender_id, response.reply_text)
        return {"response": response, "delivery": delivery}

    def generate_and_enqueue_weekly_plan(
        self,
        render_visuals: bool = True,
        theme: str = "auto",
        use_ai_backdrop: bool = False,
    ) -> list[ContentDraft]:
        opportunities = self.watcher.detect_opportunities(limit=3)
        drafts = self.strategist.generate_weekly_plan(opportunities)
        saved_drafts: list[ContentDraft] = []

        for draft in drafts:
            visual_paths: list[str] = []
            resolved_theme = theme
            ai_used = False
            if render_visuals:
                primary_product = self.store.get_by_sku(draft.featured_skus[0]) if draft.featured_skus else None
                asset_paths, resolved_theme, ai_used = self.visual_agent.render_draft_assets(
                    draft,
                    product=primary_product,
                    theme_name=theme,
                    use_ai_backdrop=use_ai_backdrop,
                )
                visual_paths = [str(p) for p in asset_paths]
            enriched = draft.model_copy(
                update={
                    "visual_asset_paths": visual_paths,
                    "design_theme": resolved_theme,
                    "ai_backdrop_used": ai_used,
                }
            )
            saved_drafts.append(self.queue.enqueue(enriched))

        return saved_drafts

    def redesign_draft(
        self,
        draft_id: str,
        theme: str = "auto",
        use_ai_backdrop: bool = False,
    ) -> ContentDraft:
        """Mevcut bir taslağın tüm slaytlarını yeni tema veya AI stüdyo arka planıyla yeniden tasarlar."""
        draft = self.queue.get(draft_id)
        if not draft:
            raise KeyError(f"Taslak bulunamadı: {draft_id}")
        primary_product = self.store.get_by_sku(draft.featured_skus[0]) if draft.featured_skus else None
        asset_paths, resolved_theme, ai_used = self.visual_agent.render_draft_assets(
            draft,
            product=primary_product,
            theme_name=theme,
            use_ai_backdrop=use_ai_backdrop,
        )
        updated = draft.model_copy(
            update={
                "visual_asset_paths": [str(p) for p in asset_paths],
                "design_theme": resolved_theme,
                "ai_backdrop_used": ai_used,
            }
        )
        return self.queue.update_draft(updated)

    def approve_and_publish(self, draft_id: str, public_image_url: str | None = None, reviewer_note: str | None = None) -> dict[str, Any]:
        approved = self.queue.update_status(draft_id, ApprovalStatus.APPROVED, reviewer_note=reviewer_note)
        if not approved:
            raise KeyError(f"Taslak bulunamadı: {draft_id}")

        img_url = public_image_url or (approved.visual_asset_paths[0] if approved.visual_asset_paths else "")
        pub_result = self.ig_client.publish_image_post(approved, public_image_url=img_url)
        published = self.queue.update_status(
            draft_id,
            ApprovalStatus.PUBLISHED,
            published_media_id=str(pub_result.get("media_id", "")),
        )
        return {"draft": published, "publish_result": pub_result}
