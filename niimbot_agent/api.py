"""FastAPI servisi: Meta Instagram Webhook, DM simülasyonu, içerik planlama ve onay API'si."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from niimbot_agent.agents.visual_agent import DESIGN_THEMES
from niimbot_agent.config import Settings
from niimbot_agent.models import ApprovalStatus, DMIncomingMessage
from niimbot_agent.orchestrator import NiimbotOrchestrator
from niimbot_agent.web_ui import MOBILE_DASHBOARD_HTML


class ApprovalActionRequest(BaseModel):
    reviewer_note: str | None = None
    public_image_url: str | None = None


class SyncRequest(BaseModel):
    xml_url: str | None = None
    mode: str = "auto"  # "auto" | "live_site" | "xml" | "seed"


class RedesignRequest(BaseModel):
    theme: str = "auto"
    use_ai_backdrop: bool = False


def create_app(settings: Settings | None = None) -> FastAPI:
    orch = NiimbotOrchestrator(settings=settings)
    app = FastAPI(
        title="Niimbot Türkiye Instagram AI Agent API",
        version="0.3.0",
        description="niimbotturkiye.com içeriğine dayalı @niimbot global estetiğinde çoklu ajan sistemi",
    )
    app.state.orchestrator = orch

    @app.get("/", response_class=HTMLResponse)
    def mobile_dashboard() -> HTMLResponse:
        return HTMLResponse(content=MOBILE_DASHBOARD_HTML)

    @app.get("/assets/{filename}")
    def get_generated_asset(filename: str) -> FileResponse:
        safe_name = Path(filename).name
        file_path = (orch.settings.output_dir / safe_name).resolve()
        if not str(file_path).startswith(str(orch.settings.output_dir.resolve())) or not file_path.is_file():
            raise HTTPException(status_code=404, detail="Görsel bulunamadı.")
        return FileResponse(file_path, media_type="image/png")

    @app.get("/design/themes")
    def list_design_themes() -> list[dict[str, str]]:
        return [{"key": "auto", "label": "Otomatik (@niimbot Tarzı)"}] + [
            {"key": k, "label": t.label} for k, t in DESIGN_THEMES.items()
        ]

    @app.post("/agents/design/from-photo")
    async def design_from_photo(
        file: UploadFile = File(...),
        headline: str = Form("Düzeni Kolaylaştırır"),
        subtitle: str = Form("Mürekkepsiz Bluetooth Etiket Yazıcı"),
        cta_text: str = Form("niimbotturkiye.com"),
        aspect: str = Form("4:5"),
    ) -> dict[str, str]:
        raw = await file.read()
        if not raw:
            raise HTTPException(status_code=400, detail="Boş fotoğraf dosyası.")
        out_path = orch.visual_agent.render_custom_photo_post(
            photo_bytes=raw,
            headline=headline,
            subtitle=subtitle,
            cta_text=cta_text,
            aspect=aspect,
        )
        return {
            "filename": out_path.name,
            "asset_url": f"/assets/{out_path.name}",
        }

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "llm_provider": orch.llm.active_provider,
            "instagram_mode": "live" if orch.ig_client.is_live_configured else "dry_run",
            "catalog_products": orch.store.count(),
            "pending_drafts": len(orch.queue.list_drafts(ApprovalStatus.PENDING)),
        }

    @app.get("/catalog/products")
    def list_products(q: str | None = None) -> list[dict[str, Any]]:
        items = orch.store.search(q, limit=20) if q else orch.store.list_all()
        return [p.model_dump() for p in items]

    @app.post("/catalog/sync")
    def sync_catalog(req: SyncRequest | None = None) -> dict[str, Any]:
        return orch.sync_catalog(
            xml_url=req.xml_url if req else None,
            mode=req.mode if req else "auto",
        )

    @app.get("/catalog/opportunities")
    def get_opportunities() -> list[dict[str, Any]]:
        return [o.model_dump() for o in orch.watcher.detect_opportunities()]

    @app.post("/agents/dm/simulate")
    def simulate_dm(msg: DMIncomingMessage) -> dict[str, Any]:
        result = orch.handle_dm(msg, auto_send=False)
        return result["response"].model_dump()

    @app.post("/agents/content/generate-weekly")
    def generate_weekly(
        render_visuals: bool = True,
        theme: str = "auto",
        use_ai_backdrop: bool = False,
    ) -> list[dict[str, Any]]:
        drafts = orch.generate_and_enqueue_weekly_plan(
            render_visuals=render_visuals,
            theme=theme,
            use_ai_backdrop=use_ai_backdrop,
        )
        return [d.model_dump() for d in drafts]

    @app.get("/queue/drafts")
    def list_drafts(status: ApprovalStatus | None = None) -> list[dict[str, Any]]:
        return [d.model_dump() for d in orch.queue.list_drafts(status)]

    @app.post("/queue/drafts/{draft_id}/redesign")
    def redesign_draft(draft_id: str, body: RedesignRequest | None = None) -> dict[str, Any]:
        try:
            updated = orch.redesign_draft(
                draft_id=draft_id,
                theme=body.theme if body else "auto",
                use_ai_backdrop=body.use_ai_backdrop if body else False,
            )
            return updated.model_dump()
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/queue/drafts/{draft_id}/approve-publish")
    def approve_and_publish(draft_id: str, body: ApprovalActionRequest | None = None) -> dict[str, Any]:
        try:
            res = orch.approve_and_publish(
                draft_id=draft_id,
                public_image_url=body.public_image_url if body else None,
                reviewer_note=body.reviewer_note if body else None,
            )
            return {
                "draft": res["draft"].model_dump(),
                "publish_result": res["publish_result"],
            }
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/queue/drafts/{draft_id}/reject")
    def reject_draft(draft_id: str, body: ApprovalActionRequest | None = None) -> dict[str, Any]:
        updated = orch.queue.update_status(
            draft_id,
            ApprovalStatus.REJECTED,
            reviewer_note=body.reviewer_note if body else "Reddedildi",
        )
        if not updated:
            raise HTTPException(status_code=404, detail=f"Taslak bulunamadı: {draft_id}")
        return updated.model_dump()

    # Meta Instagram Webhook Doğrulama (GET)
    @app.get("/webhooks/instagram")
    def verify_instagram_webhook(
        hub_mode: str = Query(default="", alias="hub.mode"),
        hub_verify_token: str = Query(default="", alias="hub.verify_token"),
        hub_challenge: str = Query(default="", alias="hub.challenge"),
    ) -> PlainTextResponse:
        if hub_mode == "subscribe" and hub_verify_token == orch.settings.ig_webhook_verify_token:
            return PlainTextResponse(content=hub_challenge, status_code=200)
        raise HTTPException(status_code=403, detail="Webhook doğrulama token'ı geçersiz.")

    # Meta Instagram Webhook Olay Alma (POST: DM ve Yorumlar)
    @app.post("/webhooks/instagram")
    def receive_instagram_webhook(payload: dict[str, Any]) -> dict[str, Any]:
        handled: list[dict[str, Any]] = []
        for entry in payload.get("entry", []):
            # DM mesajları
            for event in entry.get("messaging", []):
                sender_id = event.get("sender", {}).get("id")
                text = event.get("message", {}).get("text")
                if sender_id and text:
                    res = orch.handle_dm(
                        DMIncomingMessage(sender_id=str(sender_id), text=str(text), channel="dm"),
                        auto_send=True,
                    )
                    handled.append(
                        {
                            "type": "dm",
                            "sender_id": sender_id,
                            "intent": res["response"].intent.value,
                            "handoff": res["response"].needs_human_handoff,
                            "delivery": res["delivery"],
                        }
                    )

            # Gönderi yorumları (changes -> field == "comments")
            for change in entry.get("changes", []):
                if change.get("field") == "comments":
                    val = change.get("value", {})
                    text = val.get("text")
                    sender_id = val.get("from", {}).get("id", "commenter")
                    username = val.get("from", {}).get("username", "musteri")
                    if text:
                        res = orch.handle_dm(
                            DMIncomingMessage(
                                sender_id=str(sender_id),
                                sender_username=str(username),
                                text=str(text),
                                channel="comment",
                            ),
                            auto_send=True,
                        )
                        handled.append(
                            {
                                "type": "comment",
                                "username": username,
                                "intent": res["response"].intent.value,
                                "delivery": res["delivery"],
                            }
                        )

        return {"status": "received", "processed_events": len(handled), "events": handled}

    return app


app = create_app()
