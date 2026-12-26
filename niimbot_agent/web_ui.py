"""Telefon uyumlu Niimbot Türkiye Instagram AI Agent Yönetim & Stüdyo Tasarım Paneli."""

from __future__ import annotations

MOBILE_DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
  <title>Niimbot Türkiye — IG AI Stüdyo & Ajan Paneli</title>
  <style>
    :root {
      --bg: #080d1a;
      --surface: #131c31;
      --card: #1c2842;
      --border: #2a3b5c;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #0ea5e9;
      --accent-2: #6366f1;
      --green: #10b981;
      --red: #f43f5e;
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at 80% -10%, rgba(14,165,233,0.16), transparent 45%), var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding-bottom: 88px;
    }
    header {
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(8, 13, 26, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .brand h1 { font-size: 16px; font-weight: 800; letter-spacing: 0.2px; }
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
    main { max-width: 740px; margin: 0 auto; padding: 14px; }
    .stats {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin-bottom: 14px;
    }
    .stat {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 11px 12px;
      text-align: center;
    }
    .stat strong { display: block; font-size: 20px; color: #38bdf8; }
    .stat small { font-size: 11px; color: var(--muted); }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 15px;
      margin-bottom: 14px;
    }
    .card h2 { font-size: 15px; font-weight: 700; margin-bottom: 8px; }
    .meta { font-size: 12px; color: var(--muted); margin-bottom: 10px; display: flex; flex-wrap: wrap; gap: 6px; }
    .tag {
      font-size: 11px;
      padding: 3px 9px;
      border-radius: 8px;
      background: var(--card);
      color: #cbd5e1;
      border: 1px solid var(--border);
      font-weight: 600;
    }
    .tag.pending { color: #fcd34d; border-color: rgba(245, 158, 11, 0.45); }
    .tag.published { color: #6ee7b7; border-color: rgba(16, 185, 129, 0.45); }
    .tag.rejected { color: #fda4af; border-color: rgba(244, 63, 94, 0.45); }
    .tag.theme { color: #7dd3fc; border-color: rgba(56, 189, 248, 0.4); }
    .carousel-strip {
      display: flex;
      gap: 12px;
      overflow-x: auto;
      scroll-snap-type: x mandatory;
      padding: 4px 2px 10px;
      margin: 6px 0 10px;
      -webkit-overflow-scrolling: touch;
    }
    .slide-card {
      flex: 0 0 84%;
      scroll-snap-align: start;
      background: #0b1220;
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
    }
    .slide-card img {
      width: 100%;
      max-height: 430px;
      object-fit: contain;
      display: block;
      background: #060a14;
    }
    .slide-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 12px;
      background: var(--card);
      font-size: 12px;
      color: var(--muted);
    }
    .slide-bar a {
      color: #38bdf8;
      text-decoration: none;
      font-weight: 700;
    }
    .caption-box {
      background: #0b1220;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 11px;
      font-size: 13px;
      white-space: pre-wrap;
      color: #e2e8f0;
      margin-bottom: 10px;
    }
    .controls-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 8px;
      margin-bottom: 10px;
    }
    .toggle-row {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 13px;
      color: #cbd5e1;
      background: #0b1220;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 10px 12px;
    }
    .toggle-row input[type="checkbox"] {
      width: 18px;
      height: 18px;
      margin: 0;
      accent-color: var(--accent);
    }
    .redesign-row {
      display: flex;
      gap: 8px;
      align-items: center;
      margin-bottom: 10px;
    }
    .redesign-row select { margin-bottom: 0; flex: 1; padding: 9px 10px; font-size: 13px; }
    .redesign-row button { flex: 0 0 auto; min-width: auto; padding: 9px 14px; font-size: 13px; }
    .btn-row { display: flex; gap: 8px; flex-wrap: wrap; }
    button {
      border: none;
      border-radius: 12px;
      padding: 11px 14px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      color: #fff;
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      flex: 1;
      min-width: 120px;
      transition: opacity 0.15s;
    }
    button:active { opacity: 0.82; }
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
      max-width: 90%;
      text-align: center;
      box-shadow: 0 8px 24px rgba(0,0,0,0.45);
    }
    nav.bottom-nav {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: rgba(8, 13, 26, 0.97);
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
      background: rgba(14, 165, 233, 0.14);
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
      <h1>Niimbot Türkiye IG Stüdyo</h1>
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

    <!-- TAB 1: STÜDYO & ONAY KUYRUĞU -->
    <section id="tab-queue" class="tab-panel active">
      <div class="card">
        <h2>🎨 @niimbot Tarzı Stüdyo & Yaşam Tarzı Üret</h2>
        <div class="controls-grid">
          <select id="globalTheme">
            <option value="auto">Sahne: Otomatik (@niimbot Tarzı)</option>
            <option value="kitchen_sunlit">☀️ Gün Işıklı Mutfak & Kavanoz</option>
            <option value="boutique_marble">🧴 Butik, Parfüm & Hediye (Krem Mermer)</option>
            <option value="plinth_studio">🏛️ Global Stüdyo (Beyaz Podyum)</option>
            <option value="journal_cozy">📓 Ajanda & Hobi (Sıcak Ahşap)</option>
            <option value="pro_studio">🔬 Ofis, Kablo & Laboratuvar</option>
          </select>
          <label class="toggle-row">
            <input type="checkbox" id="useAiBackdrop" />
            <span>✨ Ücretli Gemini Image API varsa özel AI sahne üret</span>
          </label>
        </div>
        <div class="btn-row">
          <button onclick="generateWeekly()">✨ Haftalık Plan & Slaytları Üret</button>
          <button class="secondary" onclick="loadDrafts()">🔄 Yenile</button>
        </div>
      </div>

      <div class="card">
        <h2>📸 Kendi Fotoğrafından @niimbot Postu Yap</h2>
        <input type="file" id="customPhotoFile" accept="image/*" />
        <input id="customHeadline" placeholder="Kısa başlık (örn: Mutfakta Kusursuz Düzen)" value="Düzeni Kolaylaştırır" />
        <input id="customSubtitle" placeholder="Alt başlık" value="Mürekkepsiz Bluetooth Etiket Yazıcı" />
        <select id="customAspect">
          <option value="4:5">Format: Instagram Post (4:5)</option>
          <option value="9:16">Format: Story / Reels (9:16)</option>
        </select>
        <button class="secondary" onclick="createFromPhoto()">📸 Fotoğrafı @niimbot Tarzında Tasarla</button>
        <div id="customPhotoResult" style="margin-top:10px;"></div>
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
    <button class="active" onclick="switchTab('queue', this)"><span>🎨</span>Stüdyo</button>
    <button onclick="switchTab('dm', this)"><span>💬</span>DM Test</button>
    <button onclick="switchTab('catalog', this)"><span>🏷️</span>Katalog</button>
    <button onclick="switchTab('settings', this)"><span>⚙️</span>Ayarlar</button>
  </nav>

  <script>
    const THEME_OPTIONS = [
      ['auto', 'Otomatik (@niimbot)'],
      ['kitchen_sunlit', '☀️ Mutfak & Kavanoz'],
      ['boutique_marble', '🧴 Butik & Mermer'],
      ['plinth_studio', '🏛️ Global Stüdyo Podyum'],
      ['journal_cozy', '📓 Ajanda & Ahşap'],
      ['pro_studio', '🔬 Ofis & Pro']
    ];
    let draftsCache = {};

    async function createFromPhoto() {
      const fileInput = document.getElementById('customPhotoFile');
      if (!fileInput.files || !fileInput.files[0]) {
        showToast('Lütfen önce galeriden bir fotoğraf seçin.');
        return;
      }
      showToast('@niimbot tarzında hazırlanıyor...');
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);
      fd.append('headline', document.getElementById('customHeadline').value || 'Düzeni Kolaylaştırır');
      fd.append('subtitle', document.getElementById('customSubtitle').value || '');
      fd.append('aspect', document.getElementById('customAspect').value || '4:5');
      const res = await fetch('/agents/design/from-photo', { method: 'POST', body: fd });
      const d = await res.json();
      if (!res.ok) {
        showToast(d.detail || 'Fotoğraf işlenemedi.');
        return;
      }
      const url = d.asset_url + '?t=' + Date.now();
      document.getElementById('customPhotoResult').innerHTML = `
        <div class="slide-card" style="flex:none; width:100%;">
          <img src="${url}" alt="Özel @niimbot Tasarımı" />
          <div class="slide-bar">
            <span>@niimbot Tasarımı Hazır</span>
            <a href="${d.asset_url}" download="${d.filename}">⬇️ Galeriye İndir</a>
          </div>
        </div>`;
      showToast('Tasarım hazır! Aşağıdan galeriye indirebilirsiniz.');
    }

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.style.display = 'block';
      setTimeout(() => t.style.display = 'none', 3200);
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
      draftsCache = {};
      const box = document.getElementById('draftsContainer');
      if (!drafts.length) {
        box.innerHTML = '<div class="card"><p style="color:var(--muted); font-size:14px;">Henüz taslak yok. Yukarıdaki <b>Haftalık Plan & Slaytları Üret</b> butonuna dokunun (gerçek ürün fotoğrafları için önce Katalog sekmesinden canlı siteyi güncelleyebilirsiniz).</p></div>';
        return;
      }
      const ts = Date.now();
      box.innerHTML = drafts.map(d => {
        draftsCache[d.id] = d;
        const assets = (d.visual_asset_paths || []).map(p => p.split('/').pop()).filter(Boolean);
        const slidesHtml = assets.length ? `
          <div class="carousel-strip">
            ${assets.map((fname, idx) => `
              <div class="slide-card">
                <img src="/assets/${encodeURIComponent(fname)}?t=${ts}" alt="${d.title} - Slayt ${idx + 1}" />
                <div class="slide-bar">
                  <span>Slayt ${idx + 1} / ${assets.length}</span>
                  <a href="/assets/${encodeURIComponent(fname)}" download="${fname}">⬇️ Galeriye İndir</a>
                </div>
              </div>
            `).join('')}
          </div>` : '';

        const themeOpts = THEME_OPTIONS.map(([k, lbl]) =>
          `<option value="${k}" ${d.design_theme === k ? 'selected' : ''}>${lbl}</option>`
        ).join('');

        const actions = d.status === 'pending' ? `
          <div class="btn-row">
            <button class="green" onclick="approveDraft('${d.id}')">✅ Onayla</button>
            <button class="secondary" onclick="copyCaption('${d.id}')">📋 Metni Kopyala</button>
            <button class="red" onclick="rejectDraft('${d.id}')">✖ Reddet</button>
          </div>` : `
          <div class="btn-row">
            <button class="secondary" onclick="copyCaption('${d.id}')">📋 Metni & Hashtagleri Kopyala</button>
          </div>`;

        return `
          <div class="card">
            <h2>${d.title}</h2>
            <div class="meta">
              <span class="tag">${d.format.toUpperCase()} (${assets.length} slayt)</span>
              <span class="tag ${d.status}">${d.status.toUpperCase()}</span>
              <span class="tag theme">🎨 ${d.design_theme || 'auto'}</span>
              ${d.ai_backdrop_used ? '<span class="tag published">✨ AI Sahne</span>' : ''}
            </div>
            ${slidesHtml}
            <div class="redesign-row">
              <select id="theme-${d.id}">${themeOpts}</select>
              <button class="secondary" onclick="redesignDraft('${d.id}')">🎨 Yeniden Tasarla</button>
            </div>
            <div class="caption-box">${d.caption}</div>
            ${actions}
          </div>`;
      }).join('');
      loadHealth();
    }

    async function generateWeekly() {
      const theme = document.getElementById('globalTheme').value;
      const ai = document.getElementById('useAiBackdrop').checked;
      showToast(ai ? 'Gemini AI arka planı + stüdyo slaytları üretiliyor...' : 'Çok slaytlı stüdyo tasarımları üretiliyor...');
      await fetch(`/agents/content/generate-weekly?render_visuals=true&theme=${encodeURIComponent(theme)}&use_ai_backdrop=${ai}`, { method: 'POST' });
      showToast('Yeni çok slaytlı tasarımlar hazır! Sağa kaydırıp inceleyin.');
      loadDrafts();
    }

    async function redesignDraft(id) {
      const theme = document.getElementById('theme-' + id).value;
      const ai = document.getElementById('useAiBackdrop').checked;
      showToast('Yeni tema ile yeniden tasarlanıyor...');
      await fetch(`/queue/drafts/${id}/redesign`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ theme, use_ai_backdrop: ai })
      });
      showToast('Tasarım güncellendi!');
      loadDrafts();
    }

    function copyCaption(id) {
      const d = draftsCache[id];
      if (!d) return;
      const full = d.caption + '\\n\\n' + (d.hashtags || []).join(' ');
      navigator.clipboard?.writeText(full);
      showToast('Caption ve hashtagler kopyalandı!');
    }

    async function approveDraft(id) {
      showToast('Onaylanıyor...');
      const res = await fetch(`/queue/drafts/${id}/approve-publish`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reviewer_note: 'Mobil panelden onaylandı' })
      });
      const data = await res.json();
      showToast('Onaylandı (' + data.publish_result.mode + ')');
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
