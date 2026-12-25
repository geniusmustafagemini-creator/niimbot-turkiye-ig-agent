"""Resmi Meta Instagram Graph API istemcisi (Dry-Run ve Canlı mod destekli).

Yalnızca resmi Graph API uç noktalarını kullanır (tarayıcı/unofficial otomasyon içermez):
- POST /{ig-user-id}/media (medya konteyneri oluşturma)
- POST /{ig-user-id}/media_publish (yayınlama)
- POST /{ig-user-id}/messages (Instagram DM yanıtı)
- POST /{comment-id}/replies (yorum yanıtı)
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any

from niimbot_agent.config import Settings
from niimbot_agent.models import ContentDraft


class InstagramGraphClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        host = (
            "https://graph.instagram.com"
            if settings.ig_access_token.startswith("IG")
            else "https://graph.facebook.com"
        )
        self.base_url = f"{host}/{settings.ig_graph_api_version}"

    @property
    def is_live_configured(self) -> bool:
        return bool(
            not self.settings.dry_run_publish
            and self.settings.ig_business_account_id
            and self.settings.ig_access_token
        )

    def _post_form(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        payload = {**params, "access_token": self.settings.ig_access_token}
        encoded = urllib.parse.urlencode(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/{path.lstrip('/')}",
            data=encoded,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def publish_image_post(self, draft: ContentDraft, public_image_url: str) -> dict[str, Any]:
        """Onaylı taslağı Instagram'a gönderir (Dry-Run modda simüle eder)."""
        full_caption = f"{draft.caption}\n\n{' '.join(draft.hashtags)}"
        if not self.is_live_configured:
            return {
                "mode": "dry_run",
                "published": True,
                "media_id": f"dryrun_media_{uuid.uuid4().hex[:10]}",
                "ig_account_id": self.settings.ig_business_account_id or "not_configured",
                "image_url": public_image_url,
                "caption_preview": full_caption[:160],
            }

        account_id = self.settings.ig_business_account_id
        container = self._post_form(
            f"{account_id}/media",
            {"image_url": public_image_url, "caption": full_caption},
        )
        creation_id = container["id"]
        published = self._post_form(
            f"{account_id}/media_publish",
            {"creation_id": creation_id},
        )
        return {
            "mode": "live",
            "published": True,
            "creation_id": creation_id,
            "media_id": published.get("id"),
        }

    def send_dm_reply(self, recipient_ig_id: str, text: str) -> dict[str, Any]:
        """Instagram Messaging API üzerinden DM yanıtı gönderir."""
        if not self.is_live_configured:
            return {
                "mode": "dry_run",
                "sent": True,
                "recipient_id": recipient_ig_id,
                "message_id": f"dryrun_dm_{uuid.uuid4().hex[:10]}",
                "text": text,
            }

        account_id = self.settings.ig_business_account_id
        url = f"{self.base_url}/{account_id}/messages?access_token={urllib.parse.quote(self.settings.ig_access_token)}"
        body = {
            "recipient": {"id": recipient_ig_id},
            "message": {"text": text},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return {"mode": "live", "sent": True, **json.loads(resp.read().decode("utf-8"))}
        except urllib.error.URLError as exc:
            return {"mode": "live", "sent": False, "error": str(exc)}
