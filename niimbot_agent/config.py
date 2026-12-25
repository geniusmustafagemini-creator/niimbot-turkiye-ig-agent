"""Konfigürasyon yönetimi (.env destekli)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(env_path: Path) -> None:
    """Basit, bağımlılıksız .env yükleyici."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    project_root: Path
    data_dir: Path
    output_dir: Path
    db_path: Path

    # Site & Entegra
    site_base_url: str
    entegra_xml_url: str

    # LLM sağlayıcıları (boş bırakılırsa deterministik demo modu çalışır)
    llm_provider: str  # "auto" | "gemini" | "openai" | "mock"
    gemini_api_key: str
    gemini_model: str
    openai_api_key: str
    openai_model: str

    # Meta / Instagram Graph API
    ig_business_account_id: str
    ig_access_token: str
    ig_webhook_verify_token: str
    ig_graph_api_version: str
    dry_run_publish: bool

    # UTM varsayılanları
    default_utm_source: str = "instagram"
    default_utm_medium: str = "ai_agent"

    @classmethod
    def load(cls, root: Path | None = None) -> "Settings":
        project_root = root or Path(__file__).resolve().parent.parent
        _load_dotenv(project_root / ".env")

        data_dir = Path(os.getenv("NIIMBOT_DATA_DIR", str(project_root / "data")))
        output_dir = Path(os.getenv("NIIMBOT_OUTPUT_DIR", str(project_root / "output")))
        data_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)

        db_path = Path(os.getenv("NIIMBOT_DB_PATH", str(data_dir / "niimbot_agent.db")))

        return cls(
            project_root=project_root,
            data_dir=data_dir,
            output_dir=output_dir,
            db_path=db_path,
            site_base_url=os.getenv("NIIMBOT_SITE_URL", "https://www.niimbotturkiye.com").rstrip("/"),
            entegra_xml_url=os.getenv("ENTEGRA_XML_URL", ""),
            llm_provider=os.getenv("LLM_PROVIDER", "auto").lower(),
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            ig_business_account_id=os.getenv("IG_BUSINESS_ACCOUNT_ID", ""),
            ig_access_token=os.getenv("IG_ACCESS_TOKEN", ""),
            ig_webhook_verify_token=os.getenv("IG_WEBHOOK_VERIFY_TOKEN", "niimbot-verify-token"),
            ig_graph_api_version=os.getenv("IG_GRAPH_API_VERSION", "v21.0"),
            dry_run_publish=os.getenv("DRY_RUN_PUBLISH", "true").lower() in ("1", "true", "yes"),
        )
