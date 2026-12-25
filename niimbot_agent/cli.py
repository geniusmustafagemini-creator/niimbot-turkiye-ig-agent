"""Niimbot Türkiye Instagram AI Agent — Etkileşimli CLI & Demo Aracı."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from niimbot_agent.config import Settings
from niimbot_agent.models import ApprovalStatus, DMIncomingMessage
from niimbot_agent.orchestrator import NiimbotOrchestrator


def run_demo(orch: NiimbotOrchestrator) -> None:
    print("=" * 72)
    print("NIIMBOT TÜRKİYE (@niimbot.turkiye) YAPAY ZEKA AJAN PROTOTİPİ — DEMO")
    print("=" * 72)
    print(f"LLM Sağlayıcı : {orch.llm.active_provider}")
    print(f"Instagram Modu: {'LIVE' if orch.ig_client.is_live_configured else 'DRY-RUN'}")
    print(f"Katalog Ürünü : {orch.store.count()} adet (niimbotturkiye.com)")

    print("\n[1] KATALOG TAKİP AJANI — Tespit Edilen Fırsatlar")
    print("-" * 72)
    opportunities = orch.watcher.detect_opportunities(limit=3)
    for idx, opp in enumerate(opportunities, start=1):
        print(f"  {idx}. [{opp.opportunity_type}] {opp.product_name}")
        print(f"     Özet: {opp.summary}")
        print(f"     Açı : {opp.suggested_angle}")

    print("\n[2] DM & YORUM SATIŞ AJANI — Gerçek Müşteri Senaryoları")
    print("-" * 72)
    scenarios = [
        DMIncomingMessage(
            sender_id="ig_user_1",
            sender_username="parfum_butik",
            text="Merhaba, parfüm şişeleri için şeffaf ve altın yaldız renkli etiket basmak istiyorum hangisi uygun?",
            channel="dm",
        ),
        DMIncomingMessage(
            sender_id="ig_user_2",
            sender_username="eticaret_magaza",
            text="B21S ile Trendyol kargo etiketi (100x150) basabilir miyim?",
            channel="dm",
        ),
        DMIncomingMessage(
            sender_id="ig_user_3",
            sender_username="duzenli_ev",
            text="LİNK",
            channel="comment",
            post_product_sku="NIIM-B1-SPACEBLUE",
        ),
        DMIncomingMessage(
            sender_id="ig_user_4",
            sender_username="musteri_destek",
            text="Siparişim 3 gündür gelmedi iade etmek istiyorum telefonum 0532 123 45 67",
            channel="dm",
        ),
    ]
    for sc in scenarios:
        res = orch.handle_dm(sc, auto_send=False)["response"]
        print(f"\n  >> ({sc.channel.upper()}) @{sc.sender_username}: {sc.text}")
        print(f"     Niyet: {res.intent.value} | İnsan Devri: {res.needs_human_handoff} | KVKK Uyarısı: {res.kvkk_warning_triggered}")
        for line in res.reply_text.splitlines():
            print(f"     {line}")

    print("\n[3] İÇERİK STRATEJİSTİ + GÖRSEL ŞABLON AJANI — Haftalık Plan & Onay Kuyruğu")
    print("-" * 72)
    drafts = orch.generate_and_enqueue_weekly_plan(render_visuals=True)
    for d in drafts:
        print(f"  • [{d.id}] ({d.format.value.upper()}) {d.title}")
        print(f"    Kanca  : {d.hook}")
        print(f"    Görsel : {', '.join(d.visual_asset_paths)}")
        print(f"    Durum  : {d.status.value}")

    if drafts:
        first_id = drafts[0].id
        assert first_id is not None
        pub = orch.approve_and_publish(first_id, reviewer_note="Demo onayı")
        print(f"\n[4] İNSAN ONAYI & YAYIN (DRY-RUN) — {first_id}")
        print("-" * 72)
        print(f"  Yayın Sonucu: {json.dumps(pub['publish_result'], ensure_ascii=False)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Niimbot Türkiye Instagram AI Agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("demo", help="Tüm ajanları uçtan uca demo senaryosuyla çalıştır")

    p_sync = sub.add_parser("sync", help="Canlı niimbotturkiye.com sitesinden veya Entegra XML'den kataloğu güncelle")
    p_sync.add_argument("--mode", choices=("auto", "live_site", "xml", "seed"), default="auto")
    p_sync.add_argument("--xml-url", default=None)
    p_sync.add_argument("--xml-file", type=Path, default=None)

    p_dm = sub.add_parser("dm", help="Tek bir DM/yorum mesajını ajanla test et")
    p_dm.add_argument("text", help="Müşteri mesajı")
    p_dm.add_argument("--channel", choices=("dm", "comment"), default="dm")
    p_dm.add_argument("--sku", default=None, help="Yorum yapılan gönderideki ürün SKU'su")

    sub.add_parser("plan", help="Haftalık içerik planı + marka görselleri üret ve onay kuyruğuna ekle")

    p_queue = sub.add_parser("queue", help="Onay kuyruğunu listele veya onayla")
    p_queue.add_argument("--approve", default=None, help="Onaylanıp yayınlanacak draft_id")
    p_queue.add_argument("--status", default=None, choices=("pending", "approved", "rejected", "published"))

    args = parser.parse_args()
    orch = NiimbotOrchestrator(Settings.load())

    if args.command == "demo":
        run_demo(orch)
    elif args.command == "sync":
        print(json.dumps(orch.sync_catalog(xml_url=args.xml_url, xml_file=args.xml_file, mode=args.mode), ensure_ascii=False, indent=2))
    elif args.command == "dm":
        res = orch.handle_dm(DMIncomingMessage(sender_id="cli_user", text=args.text, channel=args.channel, post_product_sku=args.sku))
        print(json.dumps(res["response"].model_dump(), ensure_ascii=False, indent=2))
    elif args.command == "plan":
        drafts = orch.generate_and_enqueue_weekly_plan(render_visuals=True)
        print(json.dumps([d.model_dump() for d in drafts], ensure_ascii=False, indent=2))
    elif args.command == "queue":
        if args.approve:
            res = orch.approve_and_publish(args.approve, reviewer_note="CLI onayı")
            print(json.dumps({"status": res["draft"].status.value, "publish_result": res["publish_result"]}, ensure_ascii=False, indent=2))
        else:
            st = ApprovalStatus(args.status) if args.status else None
            drafts = orch.queue.list_drafts(status=st)
            print(json.dumps([d.model_dump() for d in drafts], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
