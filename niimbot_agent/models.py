"""Sistem genelinde kullanılan Pydantic veri modelleri."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ProductType(str, Enum):
    PRINTER = "printer"
    LABEL_ROLL = "label_roll"
    RIBBON = "ribbon"
    ACCESSORY = "accessory"


class PrintTechnology(str, Enum):
    DIRECT_THERMAL = "direct_thermal"  # Mürekkepsiz, siyah-beyaz (B21 Pro'da özel etiketle kırmızı+siyah)
    THERMAL_TRANSFER = "thermal_transfer"  # Ribon/şerit ile renkli ve 8-10 yıl kalıcı baskı (M2_H, N1)
    NOT_APPLICABLE = "n/a"


class Product(BaseModel):
    sku: str
    name: str
    series: str  # D11, B1, B21S, B21_PRO, M2_H, N1, B4, B_SERIES_ROLL, D_SERIES_ROLL, M2_ROLL
    product_type: ProductType
    category: str
    price_try: float
    original_price_try: float | None = None
    discount_percent: int = 0
    in_stock: bool = True
    stock_qty: int = 25
    is_new: bool = False
    is_trending: bool = False
    print_tech: PrintTechnology = PrintTechnology.NOT_APPLICABLE
    dpi: int | None = None
    width_mm_range: str | None = None
    compatible_series: list[str] = Field(default_factory=list)
    use_cases: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    url: str
    image_url: str = ""
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DMIntent(str, Enum):
    PRODUCT_RECOMMENDATION = "product_recommendation"
    COMPATIBILITY_CHECK = "compatibility_check"
    COLOR_PRINT_QUESTION = "color_print_question"
    SHIPPING_LABEL_QUESTION = "shipping_label_question"
    APP_OR_USAGE_QUESTION = "app_or_usage_question"
    PRICE_OR_STOCK = "price_or_stock"
    COMMENT_LINK_TRIGGER = "comment_link_trigger"
    ESCALATION_SUPPORT = "escalation_support"
    ESCALATION_B2B = "escalation_b2b"
    GENERAL = "general"


class DMIncomingMessage(BaseModel):
    sender_id: str
    sender_username: str = "musteri"
    text: str
    channel: str = "dm"  # "dm" | "comment"
    post_product_sku: str | None = None


class DMResponse(BaseModel):
    intent: DMIntent
    reply_text: str
    recommended_skus: list[str] = Field(default_factory=list)
    recommended_links: list[str] = Field(default_factory=list)
    needs_human_handoff: bool = False
    handoff_reason: str | None = None
    kvkk_warning_triggered: bool = False
    confidence: float = 0.9


class ContentFormat(str, Enum):
    CAROUSEL = "carousel"
    REELS = "reels"
    STORY = "story"
    SINGLE_POST = "single_post"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PUBLISHED = "published"


class ContentDraft(BaseModel):
    id: str | None = None
    format: ContentFormat
    title: str
    hook: str
    caption: str
    slides_or_scenes: list[str] = Field(default_factory=list)
    hashtags: list[str] = Field(default_factory=list)
    cta: str
    featured_skus: list[str] = Field(default_factory=list)
    product_url_with_utm: str = ""
    visual_asset_paths: list[str] = Field(default_factory=list)
    design_theme: str = "auto"
    ai_backdrop_used: bool = False
    scheduled_for: str | None = None
    status: ApprovalStatus = ApprovalStatus.PENDING
    reviewer_note: str | None = None
    published_media_id: str | None = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CatalogOpportunity(BaseModel):
    opportunity_type: str  # "high_discount" | "new_arrival" | "trending_bundle" | "seasonal"
    sku: str
    product_name: str
    summary: str
    suggested_angle: str
    metadata: dict[str, Any] = Field(default_factory=dict)
