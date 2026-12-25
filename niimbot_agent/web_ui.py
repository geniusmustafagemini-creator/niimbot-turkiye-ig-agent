"""Telefon uyumlu Niimbot Türkiye Instagram AI Agent Yönetim & Onay Paneli (HTML)."""

from __future__ import annotations

MOBILE_DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
  <title>Niimbot Türkiye — IG AI Ajan Paneli</title>
  <style>
    :root {
      --bg: #0f172a;
      --surface: #1e293b;
      --card: #243045;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #0ea5e9;
      --accent-dark: #0284c7;
      --green: #10b981;
      --red: #ef4444;
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding-bottom: 84px;
    }
    header {
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(15, 23, 42, 0.94);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .brand h1 { font-size: 16px; font-weight: 700; letter-spacing: 0.2px; }
    .brand span { font-size: 12px; color: var(--muted); }
    .pill {
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      background: rgba(14, 165, 233, 0.16);
      color: #7dd3fc;
      border: 1px solid rgba(14, 165, 233, 0.35);
      white-space: nowrap;
    }
    .pill.live { background: rgba(16, 185, 129, 0.16); color: #6ee7b7; border-color: rgba(16, 185, 129, 0.4); }
    main { max-width: 720px; margin: 0 auto; padding: 14px; }
    .stats {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin-bottom: 14px;
    }
    .stat {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 10px 12px;
      text-align: center;
    }
    .stat strong { display: block; font-size: 20px; color: var(--accent); }
    .stat small { font-size: 11px; color: var(--muted); }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px;
      margin-bottom: 12px;
    }
    .card h2 { font-size: 15px; margin-bottom: 6px; }
    .meta { font-size: 12px; color: var(--muted); margin-bottom: 10px; display: flex; flex-wrap: wrap; gap: 6px; }
    .tag {
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 8px;
      background: var(--card);
      color: #cbd5e1;
      border: 1px solid var(--border);
    }
    .tag.pending { color: #fcd34d; border-color: rgba(245, 158, 11, 0.4); }
    .tag.published { color: #6ee7b7; border-color: rgba(16, 185, 129, 0.4); }
    .tag.rejected { color: #fca5a5; border-color: rgba(239, 68, 68, 0.4); }
    .preview-img {
      width: 100%;
      max-height: 360px;
      object-fit: contain;
      border-radius: 12px;
      background: #0b1220;
      border: 1px solid var(--border);
      margin: 10px 0;
    }
    .caption-box {
      background: #0b1220;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px;
      font-size: 13px;
      white-space: pre-wrap;
      color: #e2e8f0;
      margin-bottom: 10px;
    }
    .btn-row { display: flex; gap: 8px; flex-wrap: wrap; }
    button {
      border: none;
      border-radius: 12px;
      padding: 11px 14px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      color: #fff;
      background: var(--accent);
      flex: 1;
      min-width: 120px;
      transition: opacity 0.15s;
    }
    button:active { opacity: 0.8; }
    button.green { background: var(--green); }
    button.red { background: var(--red); }
    button.secondary { background: var(--card); border: 1px solid var(--border); color: var(--text); }
    button:disabled { opacity: 0.5; cursor: not-allowed; }
    input, textarea, select {
      width: 100%;
      background: #0b1220;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 11px 12px;
      font-size: 14px;
      margin-bottom: 10px;
    }
    .quick-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .quick-pills button {
      flex: none;
      min-width: auto;
      padding: 6px 10px;
      font-size: 12px;
      border-radius: 999px;
      background: var(--card);
      border: 1px solid var(--border);
    }
    .toast {
      position: fixed;
      top: 66px;
      left: 50%;
      transform: translateX(-50%);
      background: #0284c7;
      color: #fff;
      padding: 10px 16px;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 600;
      z-index: 50;
      display: none;
      box-shadow: 0 8px 24px rgba(0,0,0,0.4);
    }
    nav.bottom-nav {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: rgba(15, 23, 42, 0.97);
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      padding: 8px 6px 12px;
      z-index: 30;
    }
    nav.bottom-nav button {
      background: transparent;
      color: var(--muted);
      padding: 6px 4px;
      min-width: auto;
      font-size: 12px;
      border-radius: 10px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
    }
    nav.bottom-nav button.active {
      color: #38bdf8;
      background: rgba(14, 165, 233, 0.12);
    }
    .code-line {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px;
      background: #0b1220;
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--border);
      word-break: break-all;
      margin: 6px 0;
    }
    a { color: #38bdf8; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>Niimbot Türkiye IG Ajanı</h1>
      <span>@niimbot.turkiye • niimbotturkiye.com</span>
    </div>
    <div id="modePill" class="pill">Yükleniyor...</div>
  </header>

  <div id="toast" class="toast"></div>

  <main>
    <div class="stats">
      <div class="stat"><strong id="statProducts">-</strong><small>Ürün</small></div>
      <div class="stat"><strong id="statPending">-</strong><small>Onay Bekleyen</small></div>
      <div class="stat"><strong id="statLlm">-</strong><small>LLM Modu</small></div>
    </div>

    <!-- TAB 1: ONAY KUYRUĞU -->
    <section id="tab-queue" class="tab-panel active">
      <div class="card">
        <div class="btn-row">
          <button onclick="generateWeekly()">✨ Haftalık Plan & Görsel Üret</button>
          <button class="secondary" onclick="loadDrafts()">🔄 Yenile</button>
        </div>
      </div>
      <div id="draftsContainer"></div>
    </section>

    <!-- TAB 2: DM & YORUM TESTİ -->
    <section id="tab-dm" class="tab-panel">
      <div class="card">
        <h2>DM & Yorum Ajanını Test Et</h2>
        <div class="quick-pills">
          <button onclick="fillDm('dm', 'Parfüm şişeleri için şeffaf ve altın yaldız renkli etiket basmak istiyorum hangisi uygun?')">Parfüm + Altın</button>
          <button onclick="fillDm('dm', 'B21S ile 100x150 Trendyol kargo etiketi basabilir miyim?')">Kargo Etiketi</button>
          <button onclick="fillDm('comment', 'LİNK')">Yorum: LİNK</button>
          <button onclick="fillDm('dm', 'Siparişim arızalı geldi iade istiyorum 0532 123 45 67')">İade / KVKK</button>
        </div>
        <select id="dmChannel">
          <option value="dm">Kanal: Instagram DM</option>
          <option value="comment">Kanal: Gönderi Yorumu</option>
        </select>
        <textarea id="dmText" rows="3" placeholder="Müşteri mesajını yazın..."></textarea>
        <button onclick="simulateDm()">🤖 Ajan Yanıtını Gör</button>
      </div>
      <div id="dmResult"></div>
    </section>

    <!-- TAB 3: KATALOG -->
    <section id="tab-catalog" class="tab-panel">
      <div class="card">
        <input id="catalogSearch" placeholder="Ürün veya kullanım alanı ara (örn: şeffaf, M2_H, kablo)..." oninput="loadCatalog()" />
        <button class="secondary" onclick="syncCatalog()">🌐 Canlı Siteden Güncelle (niimbotturkiye.com)</button>
      </div>
      <div id="catalogContainer"></div>
    </section>

    <!-- TAB 4: AYARLAR & WEBHOOK -->
    <section id="tab-settings" class="tab-panel">
      <div class="card">
        <h2>Meta Instagram Webhook Bilgisi</h2>
        <p style="font-size:13px; color:var(--muted); margin-bottom:8px;">
          Meta Developer panelinde Instagram Webhook URL olarak aşağıdaki adresi tanımlayın:
        </p>
        <div id="webhookUrl" class="code-line"></div>
        <button class="secondary" onclick="copyWebhook()">📋 Webhook Adresini Kopyala</button>
      </div>
      <div class="card">
        <h2>API Dokümantasyonu</h2>
        <p style="font-size:13px; color:var(--muted); margin-bottom:8px;">
          Tüm uç noktaları test etmek için Swagger arayüzü:
        </p>
        <a href="/docs" target="_blank">/docs — OpenAPI / Swagger</a>
      </div>
    </section>
  </main>

  <nav class="bottom-nav">
    <button class="active" onclick="switchTab('queue', this)"><span>✅</span>Onaylar</button>
    <button onclick="switchTab('dm', this)"><span>💬</span>DM Test</button>
    <button onclick="switchTab('catalog', this)"><span>🏷️</span>Katalog</button>
    <button onclick="switchTab('settings', this)"><span>⚙️</span>Ayarlar</button>
  </nav>

  <script>
    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.style.display = 'block';
      setTimeout(() => t.style.display = 'none', 2800);
    }

    function switchTab(name, btn) {
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('nav.bottom-nav button').forEach(b => b.classList.remove('active'));
      document.getElementById('tab-' + name).classList.add('active');
      if (btn) btn.classList.add('active');
      if (name === 'queue') loadDrafts();
      if (name === 'catalog') loadCatalog();
    }

    async function loadHealth() {
      const res = await fetch('/health');
      const d = await res.json();
      document.getElementById('statProducts').textContent = d.catalog_products;
      document.getElementById('statPending').textContent = d.pending_drafts;
      document.getElementById('statLlm').textContent = d.llm_provider.toUpperCase();
      const pill = document.getElementById('modePill');
      pill.textContent = d.instagram_mode === 'live' ? 'IG: CANLI' : 'IG: DRY-RUN';
      pill.classList.toggle('live', d.instagram_mode === 'live');
      document.getElementById('webhookUrl').textContent = window.location.origin + '/webhooks/instagram';
    }

    async function loadDrafts() {
      const res = await fetch('/queue/drafts');
      const drafts = await res.json();
      const box = document.getElementById('draftsContainer');
      if (!drafts.length) {
        box.innerHTML = '<div class="card"><p style="color:var(--muted); font-size:14px;">Henüz taslak yok. Yukarıdaki <b>Haftalık Plan & Görsel Üret</b> butonuna dokunun.</p></div>';
        return;
      }
      box.innerHTML = drafts.map(d => {
        const assetFile = (d.visual_asset_paths && d.visual_asset_paths[0]) ? d.visual_asset_paths[0].split('/').pop() : '';
        const imgHtml = assetFile ? `<img class="preview-img" src="/assets/${encodeURIComponent(assetFile)}" alt="${d.title}" />` : '';
        const actions = d.status === 'pending' ? `
          <div class="btn-row">
            <button class="green" onclick="approveDraft('${d.id}')">✅ Onayla & Yayınla</button>
            <button class="red" onclick="rejectDraft('${d.id}')">✖ Reddet</button>
          </div>` : '';
        return `
          <div class="card">
            <h2>${d.title}</h2>
            <div class="meta">
              <span class="tag">${d.format.toUpperCase()}</span>
              <span class="tag ${d.status}">${d.status.toUpperCase()}</span>
              <span class="tag">${d.id}</span>
            </div>
            ${imgHtml}
            <div class="caption-box">${d.caption}</div>
            ${actions}
          </div>`;
      }).join('');
      loadHealth();
    }

    async function generateWeekly() {
      showToast('Haftalık plan ve görseller üretiliyor...');
      await fetch('/agents/content/generate-weekly?render_visuals=true', { method: 'POST' });
      showToast('3 yeni taslak onay kuyruğuna eklendi!');
      loadDrafts();
    }

    async function approveDraft(id) {
      showToast('Yayınlanıyor...');
      const res = await fetch(`/queue/drafts/${id}/approve-publish`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reviewer_note: 'Mobil panelden onaylandı' })
      });
      const data = await res.json();
      showToast('Yayınlandı (' + data.publish_result.mode + ')');
      loadDrafts();
    }

    async function rejectDraft(id) {
      await fetch(`/queue/drafts/${id}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reviewer_note: 'Mobil panelden reddedildi' })
      });
      showToast('Taslak reddedildi');
      loadDrafts();
    }

    function fillDm(channel, text) {
      document.getElementById('dmChannel').value = channel;
      document.getElementById('dmText').value = text;
    }

    async function simulateDm() {
      const channel = document.getElementById('dmChannel').value;
      const text = document.getElementById('dmText').value.trim();
      if (!text) return;
      const res = await fetch('/agents/dm/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sender_id: 'mobile_demo', sender_username: 'musteri', text, channel })
      });
      const d = await res.json();
      document.getElementById('dmResult').innerHTML = `
        <div class="card">
          <h2>Ajan Kararı</h2>
          <div class="meta">
            <span class="tag">Niyet: ${d.intent}</span>
            <span class="tag ${d.needs_human_handoff ? 'rejected' : 'published'}">İnsan Devri: ${d.needs_human_handoff ? 'EVET' : 'HAYIR'}</span>
            ${d.kvkk_warning_triggered ? '<span class="tag pending">KVKK UYARISI</span>' : ''}
          </div>
          <div class="caption-box">${d.reply_text}</div>
        </div>`;
    }

    async function loadCatalog() {
      const q = document.getElementById('catalogSearch').value.trim();
      const url = q ? '/catalog/products?q=' + encodeURIComponent(q) : '/catalog/products';
      const res = await fetch(url);
      const items = await res.json();
      document.getElementById('catalogContainer').innerHTML = items.map(p => `
        <div class="card">
          <h2>${p.name}</h2>
          <div class="meta">
            <span class="tag">${p.series}</span>
            <span class="tag">${p.category}</span>
            <span class="tag published">${Number(p.price_try).toLocaleString('tr-TR', {minimumFractionDigits:2})} TL</span>
            ${p.discount_percent > 0 ? `<span class="tag pending">%${p.discount_percent} İndirim</span>` : ''}
          </div>
          <a href="${p.url}" target="_blank" style="font-size:12px;">niimbotturkiye.com ürün sayfası →</a>
        </div>`).join('');
    }

    async function syncCatalog() {
      showToast('niimbotturkiye.com canlı taranıyor...');
      const res = await fetch('/catalog/sync', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ mode: 'auto' })
      });
      const d = await res.json();
      showToast(`Güncellendi (${d.source}): ${d.total_in_store} ürün`);
      loadCatalog();
      loadHealth();
    }

    function copyWebhook() {
      const text = document.getElementById('webhookUrl').textContent;
      navigator.clipboard?.writeText(text);
      showToast('Webhook adresi kopyalandı!');
    }

    loadHealth();
    loadDrafts();
  </script>
</body>
</html>
"""
