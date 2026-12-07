"""Interface Webmail v3.0 (Operate-mode Linear/Superhuman UX, Escudo Anti-Phishing, Leitor DMARC, IA e PWA)."""

from __future__ import annotations

import html
import os


LOGIN_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#090d16">
  <link rel="manifest" href="/manifest.json">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <title>__BRAND_NAME__ • Login</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    body {
      min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px;
      background: radial-gradient(circle at 20% 0%, rgba(56,189,248,0.12), transparent 45%), #090d16;
      color: #f8fafc;
    }
    .card {
      width: 100%; max-width: 400px; background: #0f1624;
      border: 1px solid rgba(255,255,255,0.09); border-radius: 16px; padding: 32px;
      box-shadow: 0 24px 60px rgba(0,0,0,0.55);
    }
    .logo { font-size: 20px; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 6px; display: flex; align-items: center; gap: 10px; }
    .logo-badge { width: 32px; height: 32px; border-radius: 9px; background: rgba(56,189,248,0.14); border: 1px solid rgba(56,189,248,0.35); display: inline-flex; align-items: center; justify-content: center; }
    .sub { font-size: 13px; color: #94a3b8; margin-bottom: 24px; line-height: 1.45; }
    label { display: block; font-size: 12px; color: #cbd5e1; margin-bottom: 6px; font-weight: 600; }
    input {
      width: 100%; padding: 10px 13px; border-radius: 9px; border: 1px solid rgba(255,255,255,0.12);
      background: #060911; color: #fff; font-size: 13.5px; margin-bottom: 15px; outline: none; transition: border-color 0.15s;
    }
    input:focus { border-color: __BRAND_COLOR__; }
    button {
      width: 100%; padding: 11px; border: none; border-radius: 9px; font-size: 13.5px; font-weight: 700;
      color: #041019; cursor: pointer; background: __BRAND_COLOR__; transition: opacity 0.15s;
    }
    button:hover { opacity: 0.92; }
    .err { color: #f87171; font-size: 12px; margin-top: 12px; display: none; text-align: center; }
  </style>
</head>
<body>
  <form class="card" onsubmit="doLogin(event)">
    <div class="logo"><span class="logo-badge">✉️</span> __BRAND_NAME__</div>
    <div class="sub">Webmail corporativo com Escudo Anti-Phishing, Leitor DMARC e Co-Piloto de IA.</div>
    <label>E-mail corporativo</label>
    <input type="email" id="email" required autocomplete="username" placeholder="admin@sentineldns.net">
    <label>Senha</label>
    <input type="password" id="password" required autocomplete="current-password" placeholder="••••••••">
    <button type="submit" id="loginBtn">Entrar na Caixa</button>
    <div id="errBox" class="err"></div>
  </form>
  <script>
    async function doLogin(e) {
      e.preventDefault();
      const err = document.getElementById('errBox');
      const btn = document.getElementById('loginBtn');
      err.style.display = 'none';
      btn.disabled = true;
      const res = await fetch('/api/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          email: document.getElementById('email').value,
          password: document.getElementById('password').value
        })
      });
      btn.disabled = false;
      if (res.ok) { window.location.href = '/'; return; }
      const data = await res.json().catch(() => ({}));
      err.innerText = data.error || 'Credenciais inválidas';
      err.style.display = 'block';
    }
  </script>
</body>
</html>"""


APP_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#090d16">
  <link rel="manifest" href="/manifest.json">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <title>__BRAND_NAME__ • Webmail</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #090d16;
      --sidebar: #070b13;
      --list: #0b101d;
      --surface: #111827;
      --border: rgba(255, 255, 255, 0.075);
      --border-strong: rgba(255, 255, 255, 0.14);
      --accent: __BRAND_COLOR__;
      --emerald: #10b981;
      --amber: #f59e0b;
      --danger: #ef4444;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --dim: #64748b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    html, body { height: 100%; background: var(--bg); color: var(--text); overflow: hidden; -webkit-font-smoothing: antialiased; }
    .mono { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; }

    /* App Shell */
    .shell { display: grid; grid-template-columns: 256px 395px 1fr; height: 100vh; width: 100vw; }
    .sidebar {
      background: var(--sidebar); border-right: 1px solid var(--border); padding: 14px 12px;
      display: flex; flex-direction: column; gap: 14px; overflow-y: auto; z-index: 40;
    }
    .brand-bar { display: flex; justify-content: space-between; align-items: center; gap: 6px; padding: 2px 4px; }
    .brand-title { font-size: 15px; font-weight: 800; letter-spacing: -0.02em; display: flex; align-items: center; gap: 8px; }
    .kbd-hint {
      font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--muted);
      background: rgba(255,255,255,0.05); border: 1px solid var(--border); border-radius: 5px; padding: 2px 5px;
    }

    /* Buttons */
    .btn {
      border: 1px solid transparent; border-radius: 8px; padding: 7px 12px; font-size: 12.5px; font-weight: 600;
      cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      text-decoration: none; color: var(--text); transition: background 0.15s, border-color 0.15s, opacity 0.15s;
      white-space: nowrap;
    }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary { background: var(--accent); color: #041019; font-weight: 700; }
    .btn-primary:hover { opacity: 0.92; }
    .btn-ghost { background: rgba(255,255,255,0.035); border-color: var(--border); color: #cbd5e1; padding: 6px 10px; font-size: 12px; }
    .btn-ghost:hover { background: rgba(255,255,255,0.075); border-color: var(--border-strong); color: #fff; }
    .btn-ai { background: rgba(168,85,247,0.12); border-color: rgba(168,85,247,0.35); color: #e9d5ff; padding: 6px 10px; font-size: 12px; }
    .btn-ai:hover { background: rgba(168,85,247,0.22); }
    .btn-danger { background: rgba(239,68,68,0.12); border-color: rgba(239,68,68,0.35); color: #fca5a5; padding: 6px 10px; font-size: 12px; }
    .btn-danger:hover { background: rgba(239,68,68,0.22); }

    /* Navigation */
    .section-lbl {
      font-size: 10.5px; text-transform: uppercase; color: var(--dim); font-weight: 700;
      letter-spacing: 0.06em; padding: 0 8px; margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center;
    }
    .nav-item {
      width: 100%; text-align: left; background: transparent; border: 1px solid transparent; color: var(--muted);
      padding: 6.5px 9px; border-radius: 7px; cursor: pointer; font-size: 12.5px; font-weight: 500;
      display: flex; justify-content: space-between; align-items: center; gap: 6px; transition: background 0.12s, color 0.12s;
    }
    .nav-item:hover { background: rgba(255,255,255,0.04); color: #e2e8f0; }
    .nav-item.active { background: rgba(56,189,248,0.12); border-color: rgba(56,189,248,0.25); color: #fff; font-weight: 600; }
    .badge { background: var(--accent); color: #041019; font-size: 10.5px; font-weight: 800; padding: 1px 6.5px; border-radius: 999px; }
    .badge-muted { background: rgba(255,255,255,0.07); color: var(--muted); font-size: 10.5px; font-weight: 600; padding: 1px 6px; border-radius: 999px; }
    .lbl-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex-shrink: 0; }

    /* List Pane */
    .list-pane {
      background: var(--list); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-width: 0; height: 100vh;
    }
    .list-top { padding: 11px 12px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
    .search-row { display: flex; gap: 6px; align-items: center; }
    .mobile-menu-btn { display: none; }
    .search-wrap {
      flex: 1; display: flex; align-items: center; background: #060911; border: 1px solid var(--border);
      border-radius: 8px; padding: 0 9px; gap: 6px;
    }
    .search-wrap:focus-within { border-color: var(--accent); }
    .search-wrap input {
      flex: 1; background: transparent; border: none; padding: 7.5px 0; color: #fff; font-size: 12.5px; outline: none; min-width: 0;
    }
    .list-subbar { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 11.5px; color: var(--muted); }
    .bulk-bar {
      padding: 8px 12px; background: rgba(56,189,248,0.1); border-bottom: 1px solid rgba(56,189,248,0.28);
      display: none; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; font-size: 12px;
    }
    .bulk-bar.open { display: flex; }

    .email-list { flex: 1; overflow-y: auto; }
    .email-row {
      padding: 11px 12px; border-bottom: 1px solid var(--border); cursor: pointer;
      display: grid; grid-template-columns: 20px 34px 1fr; gap: 10px; align-items: flex-start;
      transition: background 0.1s; position: relative;
    }
    .email-row:hover { background: rgba(255,255,255,0.028); }
    .email-row.active { background: rgba(56,189,248,0.09); box-shadow: inset 3px 0 0 var(--accent); }
    .email-row.unread { background: rgba(255,255,255,0.018); }
    .email-row.unread .email-peer-name, .email-row.unread .email-subj-text { font-weight: 700; color: #fff; }
    .avatar {
      width: 34px; height: 34px; border-radius: 9px; font-size: 12px; font-weight: 700;
      display: flex; align-items: center; justify-content: center; color: #fff; flex-shrink: 0; user-select: none;
    }
    .email-main { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
    .email-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 12px; }
    .email-peer-name { color: #cbd5e1; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: flex; align-items: center; gap: 5px; }
    .unread-dot { width: 6.5px; height: 6.5px; border-radius: 50%; background: var(--accent); flex-shrink: 0; }
    .thread-pill { font-size: 10px; padding: 0 5px; border-radius: 4px; background: rgba(255,255,255,0.09); color: #cbd5e1; font-weight: 700; }
    .email-subj-row { display: flex; align-items: center; gap: 5px; min-width: 0; }
    .email-subj-text { font-size: 12.8px; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .email-snip { font-size: 11.5px; color: var(--dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .pill { font-size: 10px; font-weight: 700; padding: 1px 6px; border-radius: 4px; white-space: nowrap; flex-shrink: 0; }
    .pill-dmarc { background: rgba(16,185,129,0.14); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.3); }
    .pill-crit { background: rgba(239,68,68,0.16); color: #fca5a5; border: 1px solid rgba(239,68,68,0.38); }
    .pill-warn { background: rgba(245,158,11,0.15); color: #fcd34d; border: 1px solid rgba(245,158,11,0.35); }
    .star-btn { background: none; border: none; cursor: pointer; font-size: 13.5px; color: #475569; padding: 0 2px; }
    .star-btn.on { color: #facc15; }

    /* Read Pane */
    .read-pane { display: flex; flex-direction: column; min-width: 0; height: 100vh; background: var(--bg); overflow-y: auto; }
    .read-head {
      padding: 16px 22px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 11px; background: #0c1220;
    }
    .read-actions { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
    .sec-banner {
      margin: 12px 20px 0; padding: 12px 15px; border-radius: 10px; font-size: 12.5px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }
    .sec-banner.critical { background: rgba(239,68,68,0.11); border: 1px solid rgba(239,68,68,0.4); color: #fecaca; }
    .sec-banner.warning { background: rgba(245,158,11,0.1); border: 1px solid rgba(245,158,11,0.38); color: #fde68a; }
    .dmarc-card {
      margin: 12px 20px 0; padding: 14px 16px; border-radius: 10px; background: rgba(16,185,129,0.06);
      border: 1px solid rgba(16,185,129,0.28); font-size: 12.5px;
    }
    .dmarc-table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 12px; }
    .dmarc-table th, .dmarc-table td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }
    .dmarc-table th { color: var(--muted); font-size: 11px; text-transform: uppercase; }
    .ai-card {
      margin: 12px 20px 0; padding: 13px 16px; border-radius: 10px; background: rgba(168,85,247,0.09);
      border: 1px solid rgba(168,85,247,0.32); font-size: 12.8px; line-height: 1.55; color: #f3e8ff;
    }
    .att-bar { padding: 9px 20px; border-bottom: 1px solid var(--border); display: flex; gap: 8px; flex-wrap: wrap; }
    .att-chip {
      font-size: 12px; padding: 5px 10px; border-radius: 7px; background: rgba(56,189,248,0.09);
      border: 1px solid rgba(56,189,248,0.25); color: #e0f2fe; text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
    }
    .thread-bar { margin: 10px 20px 0; display: flex; gap: 6px; flex-wrap: wrap; align-items: center; font-size: 11.5px; color: var(--muted); }
    .read-body { flex: 1; padding: 12px 20px 18px; display: flex; flex-direction: column; min-height: 360px; }
    .read-frame { width: 100%; flex: 1; border: 1px solid var(--border); border-radius: 10px; background: #ffffff; min-height: 400px; }

    /* Modals & Spotlight */
    .modal-bg {
      position: fixed; inset: 0; background: rgba(3,6,12,0.78); backdrop-filter: blur(6px);
      display: none; align-items: center; justify-content: center; padding: 14px; z-index: 1000;
    }
    .modal-bg.open { display: flex; }
    .modal {
      width: 100%; max-width: 740px; background: #0f1624; border: 1px solid var(--border-strong);
      border-radius: 14px; padding: 20px; display: flex; flex-direction: column; gap: 11px; max-height: 92vh; overflow-y: auto;
      box-shadow: 0 25px 70px rgba(0,0,0,0.65);
    }
    .modal input, .modal select, .modal textarea {
      width: 100%; background: #060911; border: 1px solid var(--border-strong); border-radius: 8px;
      padding: 8.5px 11px; color: #fff; font-size: 13px; outline: none;
    }
    .modal input:focus, .modal select:focus, .modal textarea:focus { border-color: var(--accent); }
    .rich-editor {
      min-height: 190px; max-height: 320px; overflow-y: auto; background: #060911;
      border: 1px solid var(--border-strong); border-radius: 8px; padding: 12px; color: #f8fafc; font-size: 13.5px; line-height: 1.55; outline: none;
    }
    .rich-editor:focus { border-color: var(--accent); }
    .tabs { display: flex; gap: 5px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 10px; }
    .tab-btn {
      background: transparent; border: 1px solid transparent; color: var(--muted);
      padding: 6px 10px; border-radius: 7px; font-size: 12px; font-weight: 600; cursor: pointer;
    }
    .tab-btn:hover { color: #fff; background: rgba(255,255,255,0.04); }
    .tab-btn.active { background: rgba(56,189,248,0.14); border-color: rgba(56,189,248,0.3); color: #fff; }
    .card-row {
      padding: 10px 12px; border-radius: 8px; background: #070b13; border: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; font-size: 12.5px;
    }
    .cmd-item {
      padding: 9px 12px; border-radius: 8px; cursor: pointer; display: flex; justify-content: space-between; align-items: center;
      font-size: 13px; color: #e2e8f0; border: 1px solid transparent;
    }
    .cmd-item:hover, .cmd-item.selected { background: rgba(56,189,248,0.13); border-color: rgba(56,189,248,0.28); }
    .toast {
      position: fixed; right: 18px; bottom: 18px; background: #111827; border: 1px solid rgba(56,189,248,0.4);
      color: #fff; padding: 10px 15px; border-radius: 9px; font-size: 12.5px; font-weight: 600;
      box-shadow: 0 14px 35px rgba(0,0,0,0.6); z-index: 2500; display: none;
    }
    .mobile-back-btn { display: none; }
    .drawer-backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.65); z-index: 35; }

    /* Mobile App Mode */
    @media (max-width: 1024px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar {
        position: fixed; left: 0; top: 0; bottom: 0; width: 275px;
        transform: translateX(-100%); transition: transform 0.2s ease;
      }
      .sidebar.open { transform: translateX(0); }
      .drawer-backdrop.open { display: block; }
      .mobile-menu-btn { display: inline-flex; }
      .read-pane { display: none; position: fixed; inset: 0; z-index: 30; }
      .read-pane.mobile-open { display: flex; }
      .mobile-back-btn { display: inline-flex; }
    }
  </style>
</head>
<body>
  <datalist id="contactsDatalist"></datalist>
  <div id="toastBox" class="toast"></div>
  <div id="drawerBackdrop" class="drawer-backdrop" onclick="toggleMobileDrawer(false)"></div>

  <div class="shell">
    <!-- SIDEBAR -->
    <aside class="sidebar" id="sidebarEl">
      <div class="brand-bar">
        <div class="brand-title">✉️ <span id="brandTitleText">__BRAND_NAME__</span></div>
        <button class="btn btn-ghost" style="padding:4px 8px;" onclick="openCommandPalette()" title="Paleta de Comandos (Ctrl+K)">⌘K</button>
      </div>

      <div style="display:grid;grid-template-columns:1fr auto auto;gap:5px;">
        <button class="btn btn-primary" onclick="openCompose()">✍️ Escrever</button>
        <button class="btn btn-ghost" title="Sincronizar Recebidos (Resend)" onclick="syncInboundNow()" id="syncBtn">🔄</button>
        <button class="btn btn-ghost" title="Ativar Alertas no Navegador" onclick="enableNotifications()" id="notifBtn">🔔</button>
      </div>

      <div>
        <div class="section-lbl"><span>Pastas</span></div>
        <button class="nav-item active" data-folder="inbox" onclick="setFolder('inbox', this)"><span>📥 Caixa de Entrada</span><span id="cnt-inbox"></span></button>
        <button class="nav-item" data-folder="starred" onclick="setFolder('starred', this)"><span>⭐ Favoritos</span><span id="cnt-starred"></span></button>
        <button class="nav-item" data-folder="drafts" onclick="setFolder('drafts', this)"><span>📝 Rascunhos</span><span id="cnt-drafts"></span></button>
        <button class="nav-item" data-folder="snoozed" onclick="setFolder('snoozed', this)"><span>⏰ Adiados</span><span id="cnt-snoozed"></span></button>
        <button class="nav-item" data-folder="sent" onclick="setFolder('sent', this)"><span>📤 Caixa de Envio</span><span id="cnt-sent"></span></button>
        <button class="nav-item" data-folder="archive" onclick="setFolder('archive', this)"><span>🗄️ Arquivo</span><span id="cnt-archive"></span></button>
        <button class="nav-item" data-folder="spam" onclick="setFolder('spam', this)"><span>🚫 Spam</span><span id="cnt-spam"></span></button>
        <button class="nav-item" data-folder="trash" onclick="setFolder('trash', this)"><span>🗑️ Lixeira</span><span id="cnt-trash"></span></button>
        <button class="nav-item" data-folder="contacts" onclick="openContactsView(this)"><span>👥 Contatos</span><span id="cnt-contacts" class="badge-muted">0</span></button>
      </div>

      <div>
        <div class="section-lbl">
          <span>Etiquetas</span>
          <button class="btn btn-ghost" style="padding:1px 6px;font-size:10.5px;" onclick="openAdminModal('labels')">+</button>
        </div>
        <div id="labelsNav"></div>
      </div>

      <div>
        <div class="section-lbl">
          <span>Caixas &amp; Equipe</span>
          <button class="btn btn-ghost" style="padding:1px 6px;font-size:10.5px;" onclick="openAdminModal('mailboxes')">⚙️ Gerir</button>
        </div>
        <div id="mailboxesNav"></div>
      </div>

      <div>
        <div class="section-lbl"><span>Domínios Ativos</span></div>
        <div id="domainsNav" style="display:flex;flex-direction:column;gap:4px;"></div>
      </div>

      <div style="margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;flex-direction:column;gap:6px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
          <button class="btn btn-ghost" style="flex:1;justify-content:flex-start;overflow:hidden;" onclick="openAdminModal('profile')">
            👤 <span id="userInfoBox" style="overflow:hidden;text-overflow:ellipsis;">Perfil</span>
          </button>
          <button class="btn btn-ghost" title="Atalhos de teclado (?)" onclick="openShortcutsModal()">?</button>
          <button class="btn btn-ghost" title="Sair" onclick="logout()">↪</button>
        </div>
      </div>
    </aside>

    <!-- EMAIL LIST PANE -->
    <section class="list-pane">
      <div class="list-top">
        <div class="search-row">
          <button class="btn btn-ghost mobile-menu-btn" onclick="toggleMobileDrawer(true)">☰</button>
          <div class="search-wrap">
            <span style="color:var(--dim);font-size:12px;">🔎</span>
            <input type="text" id="searchInput" placeholder="Buscar ( / ) assunto, remetente, texto..." oninput="loadEmails()">
          </div>
          <button class="btn btn-ghost" onclick="refreshAll()" title="Atualizar">↻</button>
        </div>
        <div class="list-subbar">
          <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;">
            <input type="checkbox" id="selectAllChk" onchange="toggleSelectAll(this.checked)">
            <span id="folderTitleLbl" style="font-weight:700;color:#e2e8f0;">📥 Caixa de Entrada</span>
          </label>
          <div style="display:flex;gap:5px;align-items:center;">
            <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer;">
              <input type="checkbox" id="unreadOnlyChk" onchange="loadEmails()"> Não lidos
            </label>
            <button class="btn btn-ghost" style="padding:2px 7px;font-size:11px;" id="markAllReadBtn" onclick="markAllRead()">✓ Ler tudo</button>
            <button class="btn btn-danger" style="padding:2px 7px;font-size:11px;display:none;" id="emptyTrashBtn" onclick="emptyTrash()">🧹 Esvaziar</button>
          </div>
        </div>
      </div>

      <!-- Bulk Actions Bar -->
      <div class="bulk-bar" id="bulkBar">
        <strong id="bulkCountLbl">0 selecionados</strong>
        <div style="display:flex;gap:4px;flex-wrap:wrap;">
          <button class="btn btn-ghost" style="padding:3px 7px;font-size:11px;" onclick="runBulk('read')">✓ Lido</button>
          <button class="btn btn-ghost" style="padding:3px 7px;font-size:11px;" onclick="runBulk('archive')">🗄️ Arquivar</button>
          <button class="btn btn-ghost" style="padding:3px 7px;font-size:11px;" onclick="runBulk('spam')">🚫 Spam</button>
          <button class="btn btn-danger" style="padding:3px 7px;font-size:11px;" onclick="runBulk('block_senders')">⛔ Bloquear</button>
          <button class="btn btn-danger" style="padding:3px 7px;font-size:11px;" onclick="runBulk('trash')">🗑️</button>
        </div>
      </div>

      <div class="email-list" id="emailList"></div>
    </section>

    <!-- READING PANE -->
    <main class="read-pane" id="readPane">
      <div style="margin:auto;text-align:center;color:var(--dim);padding:32px;max-width:420px;">
        <div style="font-size:30px;margin-bottom:10px;">⚡</div>
        <div style="font-weight:700;color:#cbd5e1;margin-bottom:6px;">Pronto para triagem rápida</div>
        <div style="font-size:12.5px;line-height:1.55;">Selecione um e-mail ou use <span class="kbd-hint">j</span> / <span class="kbd-hint">k</span> para navegar, <span class="kbd-hint">c</span> para escrever e <span class="kbd-hint">Ctrl+K</span> para abrir comandos.</div>
      </div>
    </main>
  </div>

  <!-- COMPOSE MODAL -->
  <div class="modal-bg" id="composeModal">
    <form class="modal" onsubmit="sendEmail(event)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <strong style="font-size:15.5px;" id="composeTitle">✍️ Nova Mensagem</strong>
        <div style="display:flex;gap:6px;align-items:center;">
          <select id="templatePicker" style="width:auto;padding:5px 8px;font-size:12px;" onchange="applyQuickTemplate(this.value)">
            <option value="">📋 Modelo Rápido...</option>
          </select>
          <button type="button" class="btn btn-ghost" onclick="toggleCcBcc()">+ CC/CCO</button>
          <button type="button" class="btn btn-ghost" onclick="closeCompose()">✕</button>
        </div>
      </div>
      <input type="hidden" id="composeDraftId" value="">
      <input type="hidden" id="composeInReplyTo" value="">

      <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
        <span style="font-size:12px;color:var(--muted);font-weight:600;">De:</span>
        <select id="sendFrom" onchange="applyMailboxSignatureIfFresh()"></select>
      </div>

      <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
        <span style="font-size:12px;color:var(--muted);font-weight:600;">Para:</span>
        <input type="text" id="sendTo" list="contactsDatalist" placeholder="destinatario@exemplo.com (múltiplos separados por vírgula)" required>
      </div>

      <div id="ccBccWrap" style="display:none;flex-direction:column;gap:8px;">
        <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
          <span style="font-size:12px;color:var(--muted);font-weight:600;">CC:</span>
          <input type="text" id="sendCc" list="contactsDatalist" placeholder="copia@exemplo.com">
        </div>
        <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
          <span style="font-size:12px;color:var(--muted);font-weight:600;">CCO:</span>
          <input type="text" id="sendBcc" list="contactsDatalist" placeholder="copia-oculta@exemplo.com">
        </div>
      </div>

      <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
        <span style="font-size:12px;color:var(--muted);font-weight:600;">Assunto:</span>
        <input type="text" id="sendSubject" placeholder="Assunto da mensagem" required>
      </div>

      <div style="display:flex;gap:5px;flex-wrap:wrap;align-items:center;">
        <button type="button" class="btn btn-ghost" onclick="fmtCmd('bold')"><b>B</b></button>
        <button type="button" class="btn btn-ghost" onclick="fmtCmd('italic')"><i>I</i></button>
        <button type="button" class="btn btn-ghost" onclick="fmtCmd('underline')"><u>U</u></button>
        <button type="button" class="btn btn-ghost" onclick="fmtCmd('insertUnorderedList')">• Lista</button>
        <button type="button" class="btn btn-ghost" onclick="insertLinkCmd()">🔗 Link</button>
        <button type="button" class="btn btn-ghost" onclick="appendSignatureManual()">✒️ Assinatura</button>
        <button type="button" class="btn btn-ai" onclick="polishDraftWithAI()" id="polishAiBtn">✨ Revisar com IA</button>
        <label class="btn btn-ghost" style="cursor:pointer;margin-left:auto;">
          📎 Anexar
          <input type="file" id="composeFiles" multiple style="display:none;" onchange="handleFileSelect(event)">
        </label>
      </div>

      <div id="composeEditor" class="rich-editor" contenteditable="true"></div>
      <div id="composeAttList" style="display:flex;gap:6px;flex-wrap:wrap;"></div>

      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <button type="button" class="btn btn-ghost" onclick="saveDraft()">💾 Salvar Rascunho</button>
        <button type="submit" class="btn btn-primary" id="sendBtn">🚀 Enviar Agora</button>
      </div>
    </form>
  </div>

  <!-- COMMAND PALETTE (Ctrl+K) -->
  <div class="modal-bg" id="cmdModal" onclick="if(event.target===this)closeCommandPalette()">
    <div class="modal" style="max-width:520px;padding:14px;">
      <input type="text" id="cmdInput" placeholder="⚡ Digite um comando, pasta, caixa ou ação..." oninput="renderCommandItems()">
      <div id="cmdList" style="display:flex;flex-direction:column;gap:3px;max-height:320px;overflow-y:auto;"></div>
    </div>
  </div>

  <!-- SHORTCUTS MODAL -->
  <div class="modal-bg" id="shortcutsModal" onclick="if(event.target===this)this.classList.remove('open')">
    <div class="modal" style="max-width:440px;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>⌨️ Atalhos Rápidos</strong>
        <button class="btn btn-ghost" onclick="document.getElementById('shortcutsModal').classList.remove('open')">✕</button>
      </div>
      <div style="display:grid;grid-template-columns:1fr auto;gap:8px;font-size:12.5px;color:#cbd5e1;">
        <span>Paleta de Comandos</span><span class="kbd-hint">Ctrl + K</span>
        <span>Escrever novo e-mail</span><span class="kbd-hint">c</span>
        <span>Próximo / Anterior na lista</span><span class="kbd-hint">j / k</span>
        <span>Responder / Resp. a todos</span><span class="kbd-hint">r / a</span>
        <span>Encaminhar</span><span class="kbd-hint">f</span>
        <span>Arquivar / Mover p/ Lixeira</span><span class="kbd-hint">e / #</span>
        <span>Focar na busca</span><span class="kbd-hint">/</span>
      </div>
    </div>
  </div>

  <!-- ADMIN & SETTINGS MODAL -->
  <div class="modal-bg" id="adminModal">
    <div class="modal" style="max-width:820px;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong style="font-size:15.5px;">⚙️ Configurações &amp; Gestão Completa</strong>
        <button type="button" class="btn btn-ghost" onclick="document.getElementById('adminModal').classList.remove('open')">✕</button>
      </div>

      <div class="tabs">
        <button class="tab-btn active" data-tab="mailboxes" onclick="switchAdminTab('mailboxes', this)">📬 Caixas &amp; Assinaturas</button>
        <button class="tab-btn" data-tab="domains" onclick="switchAdminTab('domains', this)">🌐 Domínios &amp; DNS</button>
        <button class="tab-btn" data-tab="rules" onclick="switchAdminTab('rules', this)">🤖 Regras</button>
        <button class="tab-btn" data-tab="templates" onclick="switchAdminTab('templates', this)">📋 Modelos Rápidos</button>
        <button class="tab-btn" data-tab="labels" onclick="switchAdminTab('labels', this)">🏷️ Etiquetas</button>
        <button class="tab-btn" data-tab="team" onclick="switchAdminTab('team', this)">👥 Equipe</button>
        <button class="tab-btn" data-tab="apikeys" onclick="switchAdminTab('apikeys', this)">🔑 API Keys</button>
        <button class="tab-btn" data-tab="branding" onclick="switchAdminTab('branding', this)">🎨 Marca</button>
        <button class="tab-btn" data-tab="profile" onclick="switchAdminTab('profile', this)">👤 Meu Perfil &amp; Senha</button>
      </div>

      <div id="adminTabContent" style="display:flex;flex-direction:column;gap:12px;"></div>
    </div>
  </div>

  <script>
    let currentUser = null;
    let currentFolder = 'inbox';
    let currentLabelId = '';
    let currentMailboxId = '';
    let mailboxes = [];
    let domains = [];
    let contacts = [];
    let labels = [];
    let templates = [];
    let emails = [];
    let selectedEmail = null;
    let selectedIds = new Set();
    let pendingAttachments = [];
    let lastInboxUnread = null;
    let darkReaderFrame = localStorage.getItem('sm_dark_frame') === '1';

    const AVATAR_COLORS = ['#0284c7', '#059669', '#7c3aed', '#d97706', '#dc2626', '#2563eb', '#0d9488', '#db2777'];
    const FOLDER_LABELS = {
      inbox: '📥 Caixa de Entrada',
      starred: '⭐ Favoritos',
      drafts: '📝 Rascunhos',
      snoozed: '⏰ Adiados',
      sent: '📤 Caixa de Envio',
      archive: '🗄️ Arquivo',
      spam: '🚫 Spam',
      trash: '🗑️ Lixeira',
      contacts: '👥 Contatos'
    };

    function esc(v) {
      return String(v ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }

    function avatarInfo(raw) {
      const s = String(raw || '?').trim();
      const namePart = s.split('<')[0].replace(/"/g, '').trim() || s;
      const clean = namePart.includes('@') ? namePart.split('@')[0] : namePart;
      const parts = clean.split(/[\s._-]+/).filter(Boolean);
      const initials = ((parts[0]?.[0] || '') + (parts[1]?.[0] || parts[0]?.[1] || '')).toUpperCase() || '?';
      let hash = 0;
      for (let i = 0; i < s.length; i++) hash = ((hash << 5) - hash) + s.charCodeAt(i);
      const bg = AVATAR_COLORS[Math.abs(hash) % AVATAR_COLORS.length];
      return { initials, bg, cleanName: namePart };
    }

    function toast(msg) {
      const el = document.getElementById('toastBox');
      el.innerText = msg;
      el.style.display = 'block';
      clearTimeout(window._toastTimer);
      window._toastTimer = setTimeout(() => { el.style.display = 'none'; }, 3800);
    }

    function fmtDate(raw) {
      if (!raw) return '';
      const s = String(raw).trim();
      const iso = s.includes('T') ? s : s.replace(' ', 'T') + (s.endsWith('Z') ? '' : 'Z');
      const d = new Date(iso);
      if (isNaN(d.getTime())) return s.slice(0, 16);
      const now = new Date();
      if (d.toDateString() === now.toDateString()) {
        return d.toLocaleTimeString('pt-BR', {hour: '2-digit', minute: '2-digit'});
      }
      return d.toLocaleDateString('pt-BR', {day: '2-digit', month: '2-digit'}) + ' ' +
             d.toLocaleTimeString('pt-BR', {hour: '2-digit', minute: '2-digit'});
    }

    function fmtSize(bytes) {
      const n = Number(bytes || 0);
      if (n < 1024) return n + ' B';
      if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
      return (n / (1024 * 1024)).toFixed(1) + ' MB';
    }

    function toggleMobileDrawer(open) {
      document.getElementById('sidebarEl').classList.toggle('open', open);
      document.getElementById('drawerBackdrop').classList.toggle('open', open);
    }

    function closeMobileReadPane() {
      document.getElementById('readPane').classList.remove('mobile-open');
    }

    async function enableNotifications() {
      if (!('Notification' in window)) { toast('Navegador sem suporte a notificações.'); return; }
      const perm = await Notification.requestPermission();
      toast(perm === 'granted' ? '🔔 Alertas nativos ativados!' : 'Permissão de notificação negada.');
    }

    async function init() {
      if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js').catch(() => {});
      }
      const meRes = await fetch('/api/me');
      if (!meRes.ok) { window.location.href = '/login'; return; }
      currentUser = await meRes.json();
      document.getElementById('userInfoBox').innerText = currentUser.name;
      if (currentUser.branding && currentUser.branding.brand_name) {
        document.getElementById('brandTitleText').innerText = currentUser.branding.brand_name;
      }

      await Promise.all([loadDomains(), loadMailboxes(), loadLabels(), loadTemplates(), loadContacts(), loadStats()]);
      await loadEmails();

      setInterval(async () => {
        await Promise.all([loadStats(true), loadMailboxes()]);
        if (currentFolder === 'inbox' && !currentLabelId && !document.getElementById('searchInput').value.trim() && selectedIds.size === 0) {
          await loadEmails(true);
        }
      }, 15000);
    }

    async function refreshAll() {
      await Promise.all([loadStats(), loadMailboxes(), loadLabels(), loadContacts()]);
      if (currentFolder === 'contacts') openContactsView();
      else await loadEmails();
      toast('Caixa atualizada!');
    }

    async function syncInboundNow() {
      const btn = document.getElementById('syncBtn');
      btn.disabled = true;
      try {
        const res = await fetch('/api/inbound/sync', {method: 'POST'});
        const data = await res.json().catch(() => ({}));
        await Promise.all([loadStats(), loadMailboxes(), loadEmails()]);
        if (res.ok) toast(data.imported > 0 ? `📥 ${data.imported} novo(s) e-mail(s) recebido(s)!` : '📥 Entrada sincronizada!');
      } finally {
        btn.disabled = false;
      }
    }

    async function loadStats(isBackground = false) {
      const res = await fetch(`/api/stats?mailbox_id=${encodeURIComponent(currentMailboxId)}`);
      if (!res.ok) return;
      const data = await res.json();
      const f = data.folders || {};

      const inbUnread = (f.inbox && f.inbox.unread) || 0;
      if (isBackground && lastInboxUnread !== null && inbUnread > lastInboxUnread) {
        toast('📩 Novo e-mail recebido na Caixa de Entrada!');
        if ('Notification' in window && Notification.permission === 'granted') {
          new Notification('Novo e-mail recebido', {body: 'Você recebeu uma nova mensagem no SentinelMail.', icon: '/icon.svg'});
        }
      }
      lastInboxUnread = inbUnread;

      document.getElementById('cnt-inbox').innerHTML = inbUnread ? `<span class="badge">${inbUnread}</span>` : ((f.inbox && f.inbox.total) ? `<span class="badge-muted">${f.inbox.total}</span>` : '');
      document.getElementById('cnt-starred').innerHTML = (f.starred && f.starred.total) ? `<span class="badge-muted">${f.starred.total}</span>` : '';
      document.getElementById('cnt-drafts').innerHTML = (f.drafts && f.drafts.total) ? `<span class="badge">${f.drafts.total}</span>` : '';
      document.getElementById('cnt-snoozed').innerHTML = (f.snoozed && f.snoozed.total) ? `<span class="badge-muted">${f.snoozed.total}</span>` : '';
      document.getElementById('cnt-sent').innerHTML = (f.sent && f.sent.total) ? `<span class="badge-muted">${f.sent.total}</span>` : '';
      document.getElementById('cnt-archive').innerHTML = (f.archive && f.archive.total) ? `<span class="badge-muted">${f.archive.total}</span>` : '';
      document.getElementById('cnt-spam').innerHTML = (f.spam && f.spam.unread) ? `<span class="badge">${f.spam.unread}</span>` : ((f.spam && f.spam.total) ? `<span class="badge-muted">${f.spam.total}</span>` : '');
      document.getElementById('cnt-trash').innerHTML = (f.trash && f.trash.total) ? `<span class="badge-muted">${f.trash.total}</span>` : '';
    }

    async function loadLabels() {
      const res = await fetch('/api/labels');
      if (!res.ok) return;
      labels = await res.json();
      const nav = document.getElementById('labelsNav');
      nav.innerHTML = labels.map(l => `
        <button class="nav-item ${currentLabelId === l.id ? 'active' : ''}" onclick="setLabelFilter('${esc(l.id)}', '${esc(l.name)}')">
          <span style="display:inline-flex;align-items:center;gap:7px;"><span class="lbl-dot" style="background:${esc(l.color)};"></span>${esc(l.name)}</span>
        </button>
      `).join('');
    }

    async function loadTemplates() {
      const res = await fetch('/api/templates');
      if (!res.ok) return;
      templates = await res.json();
      const sel = document.getElementById('templatePicker');
      sel.innerHTML = '<option value="">📋 Modelo Rápido...</option>' +
        templates.map(t => `<option value="${esc(t.id)}">${esc(t.title)}</option>`).join('');
    }

    async function loadDomains() {
      const res = await fetch('/api/domains');
      if (!res.ok) return;
      domains = await res.json();
      const el = document.getElementById('domainsNav');
      el.innerHTML = domains.length
        ? domains.map(d => `<div style="font-size:11.5px;color:#34d399;padding:4px 8px;background:rgba(16,185,129,0.07);border:1px solid rgba(16,185,129,0.2);border-radius:6px;display:flex;justify-content:space-between;align-items:center;"><span>🌐 ${esc(d.hostname)}</span><span style="font-size:10px;opacity:0.75;">ativo</span></div>`).join('')
        : '<div style="font-size:11.5px;color:var(--dim);padding:0 8px;">Nenhum domínio</div>';
    }

    async function loadMailboxes() {
      const res = await fetch('/api/mailboxes');
      if (!res.ok) return;
      mailboxes = await res.json();
      const box = document.getElementById('mailboxesNav');
      const totalUnread = mailboxes.reduce((acc, m) => acc + Number(m.unread_count || 0), 0);
      const allBtn = `<button class="nav-item ${!currentMailboxId ? 'active' : ''}" onclick="setMailbox('')"><span>📬 Todas as Caixas</span>${totalUnread ? `<span class="badge">${totalUnread}</span>` : ''}</button>`;
      box.innerHTML = allBtn + mailboxes.map(m => `
        <button class="nav-item ${m.id === currentMailboxId ? 'active' : ''}" onclick="setMailbox('${esc(m.id)}')" title="${esc(m.display_name)} <${esc(m.address)}>">
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${m.is_shared ? '👥' : '📧'} ${esc(m.address)}</span>
          ${m.unread_count ? `<span class="badge">${m.unread_count}</span>` : ''}
        </button>
      `).join('');

      const sel = document.getElementById('sendFrom');
      const prev = sel.value;
      sel.innerHTML = mailboxes.map(m => `<option value="${esc(m.id)}">${esc(m.display_name)} &lt;${esc(m.address)}&gt;</option>`).join('');
      if (prev && mailboxes.some(m => m.id === prev)) sel.value = prev;
      else if (currentMailboxId) sel.value = currentMailboxId;
    }

    async function loadContacts() {
      const res = await fetch('/api/contacts');
      if (!res.ok) return;
      contacts = await res.json();
      document.getElementById('cnt-contacts').innerText = contacts.length;
      document.getElementById('contactsDatalist').innerHTML = contacts.filter(c => !c.blocked).map(c =>
        `<option value="${esc(c.email)}">${esc(c.display_name || c.email)}</option>`
      ).join('');
    }

    function setMailbox(id) {
      currentMailboxId = id;
      selectedIds.clear();
      updateBulkBar();
      toggleMobileDrawer(false);
      loadMailboxes();
      loadStats();
      if (currentFolder === 'contacts') openContactsView();
      else loadEmails();
    }

    function setFolder(f, el) {
      currentFolder = f;
      currentLabelId = '';
      selectedIds.clear();
      updateBulkBar();
      toggleMobileDrawer(false);
      document.querySelectorAll('[data-folder]').forEach(b => b.classList.remove('active'));
      if (el) el.classList.add('active');
      loadLabels();
      document.getElementById('folderTitleLbl').innerText = FOLDER_LABELS[f] || f;
      document.getElementById('emptyTrashBtn').style.display = (f === 'trash') ? 'inline-flex' : 'none';
      document.getElementById('markAllReadBtn').style.display = (f === 'inbox' || f === 'spam') ? 'inline-flex' : 'none';
      loadEmails();
    }

    function setLabelFilter(lblId, lblName) {
      currentLabelId = lblId;
      currentFolder = 'inbox';
      selectedIds.clear();
      updateBulkBar();
      toggleMobileDrawer(false);
      document.querySelectorAll('[data-folder]').forEach(b => b.classList.remove('active'));
      loadLabels();
      document.getElementById('folderTitleLbl').innerText = '🏷️ ' + lblName;
      loadEmails();
    }

    function toggleSelectEmail(ev, id) {
      ev.stopPropagation();
      if (selectedIds.has(id)) selectedIds.delete(id);
      else selectedIds.add(id);
      updateBulkBar();
    }

    function toggleSelectAll(checked) {
      selectedIds.clear();
      if (checked) emails.forEach(e => selectedIds.add(e.id));
      updateBulkBar();
      loadEmails(true);
    }

    function updateBulkBar() {
      const bar = document.getElementById('bulkBar');
      document.getElementById('bulkCountLbl').innerText = `${selectedIds.size} selecionado(s)`;
      bar.classList.toggle('open', selectedIds.size > 0);
      if (selectedIds.size === 0) document.getElementById('selectAllChk').checked = false;
    }

    async function runBulk(action) {
      if (!selectedIds.size) return;
      const res = await fetch('/api/emails/bulk', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ids: Array.from(selectedIds), action})
      });
      if (res.ok) {
        selectedIds.clear();
        updateBulkBar();
        await Promise.all([loadEmails(), loadStats(), loadMailboxes()]);
        toast('Ação em lote aplicada!');
      }
    }

    async function loadEmails(preserveScroll = false) {
      if (currentFolder === 'contacts') return;
      const q = encodeURIComponent(document.getElementById('searchInput').value.trim());
      const unread = document.getElementById('unreadOnlyChk').checked ? '1' : '0';
      const url = `/api/emails?mailbox_id=${encodeURIComponent(currentMailboxId)}&folder=${encodeURIComponent(currentFolder)}&label=${encodeURIComponent(currentLabelId)}&q=${q}&unread=${unread}`;
      const res = await fetch(url);
      if (!res.ok) return;
      emails = await res.json();
      const list = document.getElementById('emailList');
      const prevScroll = list.scrollTop;

      if (!emails.length) {
        list.innerHTML = `
          <div style="padding:44px 20px;text-align:center;color:var(--dim);font-size:12.5px;">
            <div style="font-size:26px;margin-bottom:8px;">✨</div>
            <div style="color:#cbd5e1;font-weight:600;margin-bottom:4px;">Tudo limpo por aqui</div>
            <div>Nenhuma mensagem encontrada para este filtro.</div>
          </div>`;
        return;
      }

      const isOutbound = (currentFolder === 'sent' || currentFolder === 'drafts');
      const labelMap = Object.fromEntries(labels.map(l => [l.id, l]));

      list.innerHTML = emails.map(e => {
        let hasAtt = false;
        let rowLbls = [];
        try { hasAtt = JSON.parse(e.attachments_json || '[]').length > 0; } catch {}
        try { rowLbls = JSON.parse(e.labels_json || '[]'); } catch {}

        const rawPeer = isOutbound ? (e.recipient || '(sem destinatário)') : (e.sender || '(desconhecido)');
        const av = avatarInfo(rawPeer);
        const peerDisplay = isOutbound ? ('Para: ' + av.cleanName) : av.cleanName;

        let secBadge = '';
        if (e.risk_level === 'dmarc') secBadge = '<span class="pill pill-dmarc">🛡️ DMARC</span>';
        else if (e.risk_level === 'critical') secBadge = '<span class="pill pill-crit">🚨 Golpe/Phishing</span>';
        else if (e.risk_level === 'warning') secBadge = '<span class="pill pill-warn">⚠️ Suspeito</span>';

        const lblChips = rowLbls.map(lid => {
          const l = labelMap[lid];
          if (!l || (e.risk_level === 'dmarc' && lid === 'lbl_dmarc')) return '';
          return `<span class="pill" style="background:${esc(l.color)}22;color:${esc(l.color)};border:1px solid ${esc(l.color)}55;">${esc(l.name)}</span>`;
        }).join('');

        return `
          <div class="email-row ${e.is_read ? '' : 'unread'} ${selectedEmail && selectedEmail.id === e.id ? 'active' : ''}" onclick="handleEmailClick('${esc(e.id)}')">
            <div style="padding-top:8px;" onclick="event.stopPropagation()">
              <input type="checkbox" ${selectedIds.has(e.id) ? 'checked' : ''} onchange="toggleSelectEmail(event, '${esc(e.id)}')">
            </div>
            <div class="avatar" style="background:${av.bg};">${esc(av.initials)}</div>
            <div class="email-main">
              <div class="email-top">
                <span class="email-peer-name">
                  ${!e.is_read ? '<span class="unread-dot"></span>' : ''}
                  ${esc(peerDisplay)}
                  ${e.thread_count > 1 ? `<span class="thread-pill">${e.thread_count}</span>` : ''}
                </span>
                <span style="display:inline-flex;align-items:center;gap:5px;flex-shrink:0;">
                  ${hasAtt ? '<span title="Anexo">📎</span>' : ''}
                  <span style="color:var(--dim);font-size:11px;">${esc(fmtDate(e.received_at))}</span>
                  <button class="star-btn ${e.is_starred ? 'on' : ''}" onclick="toggleStar(event, '${esc(e.id)}', ${e.is_starred ? 0 : 1})">★</button>
                </span>
              </div>
              <div class="email-subj-row">
                ${secBadge}
                ${lblChips}
                ${e.folder === 'drafts' ? '<span class="pill pill-warn">Rascunho</span>' : ''}
                <span class="email-subj-text">${esc(e.subject || '(Sem assunto)')}</span>
              </div>
              <div class="email-snip">${esc((e.body_text || '').slice(0, 95))}</div>
            </div>
          </div>
        `;
      }).join('');
      if (preserveScroll) list.scrollTop = prevScroll;
    }

    async function handleEmailClick(id) {
      const item = emails.find(x => x.id === id);
      if (item && item.folder === 'drafts') {
        const res = await fetch('/api/emails/' + encodeURIComponent(id));
        if (!res.ok) return;
        openDraftInCompose(await res.json());
        return;
      }
      await openEmail(id);
    }

    async function toggleStar(ev, id, val) {
      ev.stopPropagation();
      await fetch('/api/emails/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({is_starred: val})
      });
      await Promise.all([loadEmails(true), loadStats()]);
    }

    function buildEmailIframeDoc(rawHtml, rawText) {
      const bodyContent = rawHtml || `<pre style="white-space:pre-wrap;font-family:sans-serif;">${esc(rawText || '')}</pre>`;
      const themeCss = darkReaderFrame
        ? `body{background:#0d1320;color:#e2e8f0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:18px;line-height:1.6;word-break:break-word;} a{color:#38bdf8;} blockquote{border-left:3px solid #334155;margin:10px 0;padding-left:12px;color:#94a3b8;}`
        : `body{background:#ffffff;color:#0f172a;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:18px;line-height:1.6;word-break:break-word;} img{max-width:100%;height:auto;} blockquote{border-left:3px solid #cbd5e1;margin:10px 0;padding-left:12px;color:#475569;}`;
      return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${themeCss}</style></head><body>${bodyContent}</body></html>`;
    }

    function toggleReaderTheme() {
      darkReaderFrame = !darkReaderFrame;
      localStorage.setItem('sm_dark_frame', darkReaderFrame ? '1' : '0');
      if (selectedEmail) renderSelectedEmailPane();
    }

    async function openEmail(id) {
      const res = await fetch('/api/emails/' + encodeURIComponent(id));
      if (!res.ok) return;
      selectedEmail = await res.json();
      document.getElementById('readPane').classList.add('mobile-open');

      if (!selectedEmail.is_read) {
        await fetch('/api/emails/' + encodeURIComponent(id), {
          method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({is_read: 1})
        });
        selectedEmail.is_read = 1;
        loadMailboxes();
        loadStats();
      }
      renderSelectedEmailPane();
      loadEmails(true);
    }

    function renderSelectedEmailPane() {
      if (!selectedEmail) return;
      const e = selectedEmail;
      let atts = [];
      let reasons = [];
      let curLbls = [];
      try { atts = JSON.parse(e.attachments_json || '[]'); } catch {}
      try { reasons = JSON.parse(e.risk_reasons_json || '[]'); } catch {}
      try { curLbls = JSON.parse(e.labels_json || '[]'); } catch {}

      // 1. Escudo Anti-Phishing Banner
      let secBannerHtml = '';
      if (e.risk_level === 'critical' || e.risk_level === 'warning') {
        const cls = e.risk_level === 'critical' ? 'critical' : 'warning';
        const title = e.risk_level === 'critical' ? '🚨 Alerta Crítico de Phishing / Falsificação' : '⚠️ Atenção: Sinais Suspeitos nesta Mensagem';
        secBannerHtml = `
          <div class="sec-banner ${cls}">
            <div>
              <strong>${title} (Score ${e.risk_score}/100)</strong>
              <ul style="margin:4px 0 0 18px;font-size:12px;">
                ${reasons.map(r => `<li>${esc(r)}</li>`).join('')}
              </ul>
            </div>
            <button class="btn btn-danger" onclick="blockSenderFromEmail('${esc(e.id)}')">⛔ Bloquear Remetente + Mover p/ Spam</button>
          </div>
        `;
      }

      // 2. Decodificador Visual DMARC
      let dmarcHtml = '';
      if (e.dmarc_report) {
        const dm = e.dmarc_report;
        dmarcHtml = `
          <div class="dmarc-card">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
              <div>
                <strong style="color:#6ee7b7;">🛡️ Relatório DMARC Decodificado • ${esc(dm.org_name)}</strong>
                <div style="color:var(--muted);font-size:11.5px;margin-top:2px;">Domínio: <b>${esc(dm.domain)}</b> • Política DNS: <code>p=${esc(dm.policy)}</code> • Volume: <b>${dm.total_messages}</b> e-mail(s)</div>
              </div>
              <span class="pill pill-dmarc" style="font-size:12px;padding:4px 10px;">✅ ${dm.pass_rate}% Autenticado (SPF/DKIM)</span>
            </div>
            <table class="dmarc-table">
              <thead><tr><th>IP de Origem</th><th>Qtd</th><th>DKIM</th><th>SPF</th><th>Ação Aplicada</th></tr></thead>
              <tbody>
                ${(dm.records || []).map(r => `
                  <tr>
                    <td class="mono">${esc(r.source_ip)}</td>
                    <td>${r.count}</td>
                    <td style="color:${r.dkim === 'pass' ? '#34d399' : '#f87171'};font-weight:700;">${esc(r.dkim.toUpperCase())}</td>
                    <td style="color:${r.spf === 'pass' ? '#34d399' : '#f87171'};font-weight:700;">${esc(r.spf.toUpperCase())}</td>
                    <td>${esc(r.disposition)}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        `;
      }

      // 3. Barra de Anexos
      const attHtml = atts.length ? `
        <div class="att-bar">
          ${atts.map(a => a.id
            ? `<a class="att-chip" href="/api/attachments/${encodeURIComponent(a.id)}" target="_blank">📎 ${esc(a.filename)} <span style="opacity:0.7;">(${fmtSize(a.size)})</span></a>`
            : `<span class="att-chip">📎 ${esc(a.filename)} (${fmtSize(a.size)})</span>`
          ).join('')}
        </div>
      ` : '';

      // 4. Histórico da Thread
      const siblings = e.thread_messages || [];
      const threadHtml = siblings.length > 1 ? `
        <div class="thread-bar">
          <span>💬 Conversa (${siblings.length} mensagens):</span>
          ${siblings.map((s, idx) => `
            <button class="btn btn-ghost" style="padding:2px 8px;font-size:11px;${s.id === e.id ? 'border-color:var(--accent);color:#fff;' : ''}" onclick="openEmail('${esc(s.id)}')">
              #${idx + 1} ${s.folder === 'sent' ? '📤' : '📥'} ${esc(fmtDate(s.received_at))}
            </button>
          `).join('')}
        </div>
      ` : '';

      const moveBackBtn = (e.folder !== 'inbox' && e.folder !== 'sent')
        ? `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'inbox'})">📥 Entrada</button>` : '';
      const delBtn = (e.folder === 'trash')
        ? `<button class="btn btn-danger" onclick="deletePermanent('${esc(e.id)}')">❌ Excluir Definitivo</button>`
        : `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'trash'})">🗑️ Lixeira</button>`;

      const labelOptions = labels.map(l =>
        `<option value="${esc(l.id)}" ${curLbls.includes(l.id) ? 'selected' : ''}>${curLbls.includes(l.id) ? '✓ ' : '+ '}${esc(l.name)}</option>`
      ).join('');

      const pane = document.getElementById('readPane');
      pane.innerHTML = `
        <div class="read-head">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
            <div style="min-width:0;">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                <button class="btn btn-ghost mobile-back-btn" onclick="closeMobileReadPane()">← Voltar</button>
                <h2 style="font-size:17px;font-weight:700;line-height:1.3;">${esc(e.subject || '(Sem assunto)')}</h2>
              </div>
              <div style="font-size:12px;color:var(--muted);line-height:1.5;">
                De: <strong style="color:#fff;">${esc(e.sender)}</strong> • Para: <span style="color:#cbd5e1;">${esc(e.recipient)}</span>
                ${e.cc ? ` • CC: <span style="color:#cbd5e1;">${esc(e.cc)}</span>` : ''}
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:6px;flex-shrink:0;">
              <button class="btn btn-ghost" onclick="toggleReaderTheme()" title="Alternar fundo claro/escuro do e-mail">${darkReaderFrame ? '☀️ Claro' : '🌙 Escuro'}</button>
              <span style="font-size:11.5px;color:var(--dim);">${esc(fmtDate(e.received_at))}</span>
            </div>
          </div>

          <div class="read-actions">
            <button class="btn btn-primary" onclick="replySelected(false)">↩️ Responder</button>
            <button class="btn btn-ghost" onclick="replySelected(true)">↩️ Todos</button>
            <button class="btn btn-ghost" onclick="forwardSelected()">➡️ Encaminhar</button>
            <button class="btn btn-ai" onclick="aiSummarizeSelected()" id="aiSumBtn">✨ Resumir IA</button>
            <button class="btn btn-ai" onclick="aiDraftReplySelected()" id="aiRepBtn">✨ Responder c/ IA</button>
            <select style="background:#060911;color:#cbd5e1;border:1px solid var(--border);border-radius:7px;padding:5px 8px;font-size:12px;" onchange="snoozeSelected(this.value);this.selectedIndex=0;">
              <option value="">⏰ Adiar...</option>
              <option value="in_3h">Daqui 3 horas</option>
              <option value="tomorrow_9">Amanhã 09:00</option>
              <option value="next_week">Próxima semana</option>
            </select>
            <select style="background:#060911;color:#cbd5e1;border:1px solid var(--border);border-radius:7px;padding:5px 8px;font-size:12px;" onchange="toggleLabelOnSelected(this.value);this.selectedIndex=0;">
              <option value="">🏷️ Etiqueta...</option>
              ${labelOptions}
            </select>
            <button class="btn btn-ghost" onclick="markUnread('${esc(e.id)}')">📩 Não lido</button>
            ${moveBackBtn}
            ${e.folder !== 'archive' ? `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'archive'})">🗄️ Arquivar</button>` : ''}
            ${e.folder !== 'spam' ? `<button class="btn btn-ghost" onclick="blockSenderFromEmail('${esc(e.id)}')">⛔ Bloquear/Spam</button>` : ''}
            ${delBtn}
          </div>
        </div>
        ${secBannerHtml}
        <div id="aiSummarySlot"></div>
        ${dmarcHtml}
        ${threadHtml}
        ${attHtml}
        <div class="read-body">
          <iframe class="read-frame" style="background:${darkReaderFrame ? '#0d1320' : '#ffffff'};" sandbox="" srcdoc="${esc(buildEmailIframeDoc(e.body_html, e.body_text))}"></iframe>
        </div>
      `;
    }

    async function snoozeSelected(preset) {
      if (!selectedEmail || !preset) return;
      const res = await fetch(`/api/emails/${encodeURIComponent(selectedEmail.id)}/snooze`, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({preset})
      });
      if (res.ok) {
        toast('⏰ E-mail adiado! Ele voltará para a Entrada no horário escolhido.');
        selectedEmail = null;
        closeMobileReadPane();
        document.getElementById('readPane').innerHTML = '<div style="margin:auto;color:var(--dim);">E-mail adiado.</div>';
        await Promise.all([loadEmails(), loadStats(), loadMailboxes()]);
      }
    }

    async function toggleLabelOnSelected(lblId) {
      if (!selectedEmail || !lblId) return;
      let cur = [];
      try { cur = JSON.parse(selectedEmail.labels_json || '[]'); } catch {}
      if (cur.includes(lblId)) cur = cur.filter(x => x !== lblId);
      else cur.push(lblId);
      selectedEmail.labels_json = JSON.stringify(cur);
      await fetch('/api/emails/' + encodeURIComponent(selectedEmail.id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({labels: cur})
      });
      renderSelectedEmailPane();
      loadEmails(true);
    }

    async function blockSenderFromEmail(id) {
      const res = await fetch(`/api/emails/${encodeURIComponent(id)}/block-sender`, {method: 'POST'});
      const data = await res.json().catch(() => ({}));
      if (res.ok) {
        toast(`⛔ Remetente ${data.blocked_email} bloqueado e movido para Spam!`);
        selectedEmail = null;
        closeMobileReadPane();
        document.getElementById('readPane').innerHTML = '<div style="margin:auto;color:var(--dim);">Remetente bloqueado e movido para Spam.</div>';
        await Promise.all([loadEmails(), loadStats(), loadMailboxes(), loadContacts()]);
      }
    }

    // ================= CO-PILOTO DE IA =================
    async function aiSummarizeSelected() {
      if (!selectedEmail) return;
      const slot = document.getElementById('aiSummarySlot');
      slot.innerHTML = '<div class="ai-card">✨ Analisando e resumindo mensagem com IA...</div>';
      const res = await fetch('/api/ai/assist', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({action: 'summarize', email_id: selectedEmail.id})
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) {
        slot.innerHTML = `<div class="ai-card" style="color:#fca5a5;">❌ ${esc(d.error || 'Erro na IA')}</div>`;
        return;
      }
      slot.innerHTML = `
        <div class="ai-card">
          <div style="display:flex;justify-content:space-between;margin-bottom:6px;font-size:11.5px;color:#d8b4fe;">
            <strong>✨ Resumo Executivo IA</strong><span>Motor: ${esc(d.provider)}</span>
          </div>
          <div style="white-space:pre-wrap;">${esc(d.result)}</div>
        </div>
      `;
    }

    async function aiDraftReplySelected() {
      if (!selectedEmail) return;
      const btn = document.getElementById('aiRepBtn');
      if (btn) { btn.disabled = true; btn.innerText = '✨ Gerando...'; }
      try {
        const res = await fetch('/api/ai/assist', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({action: 'reply', email_id: selectedEmail.id, tone: 'profissional e cordial'})
        });
        const d = await res.json().catch(() => ({}));
        if (!res.ok) { toast('❌ ' + (d.error || 'Falha na IA')); return; }
        replySelected(false);
        const ed = document.getElementById('composeEditor');
        ed.innerHTML = `<p>${esc(d.result).replace(/\n/g, '<br>')}</p>` + ed.innerHTML;
        toast(`✨ Resposta sugerida por ${d.provider}!`);
      } finally {
        if (btn) { btn.disabled = false; btn.innerText = '✨ Responder c/ IA'; }
      }
    }

    async function polishDraftWithAI() {
      const ed = document.getElementById('composeEditor');
      const txt = ed.innerText.trim();
      if (!txt) { toast('Escreva um rascunho primeiro para a IA revisar.'); return; }
      const btn = document.getElementById('polishAiBtn');
      btn.disabled = true;
      try {
        const res = await fetch('/api/ai/assist', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({action: 'polish', draft_text: txt})
        });
        const d = await res.json().catch(() => ({}));
        if (res.ok) {
          ed.innerHTML = `<p>${esc(d.result).replace(/\n/g, '<br>')}</p>`;
          toast('✨ Texto revisado pela IA!');
        } else toast('❌ ' + (d.error || 'Erro'));
      } finally {
        btn.disabled = false;
      }
    }

    function applyQuickTemplate(tplId) {
      if (!tplId) return;
      const t = templates.find(x => x.id === tplId);
      if (!t) return;
      if (t.subject && !document.getElementById('sendSubject').value) {
        document.getElementById('sendSubject').value = t.subject;
      }
      const ed = document.getElementById('composeEditor');
      ed.innerHTML = t.body_html + ed.innerHTML;
      document.getElementById('templatePicker').selectedIndex = 0;
      toast('📋 Modelo inserido!');
    }

    async function markUnread(id) {
      await fetch('/api/emails/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({is_read: 0})
      });
      toast('Marcado como não lido.');
      await Promise.all([loadEmails(true), loadMailboxes(), loadStats()]);
    }

    async function patchEmail(id, body) {
      await fetch('/api/emails/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify(body)
      });
      selectedEmail = null;
      closeMobileReadPane();
      document.getElementById('readPane').innerHTML = '<div style="margin:auto;color:var(--dim);">Mensagem atualizada.</div>';
      await Promise.all([loadEmails(), loadMailboxes(), loadStats()]);
    }

    async function deletePermanent(id) {
      if (!confirm('Excluir esta mensagem permanentemente?')) return;
      await fetch('/api/emails/' + encodeURIComponent(id), {method: 'DELETE'});
      selectedEmail = null;
      closeMobileReadPane();
      document.getElementById('readPane').innerHTML = '<div style="margin:auto;color:var(--dim);">Mensagem excluída permanentemente.</div>';
      await Promise.all([loadEmails(), loadStats()]);
      toast('Mensagem excluída.');
    }

    async function markAllRead() {
      await fetch('/api/emails/mark-all-read', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({folder: currentFolder, mailbox_id: currentMailboxId})
      });
      await Promise.all([loadEmails(), loadMailboxes(), loadStats()]);
      toast('Pasta marcada como lida.');
    }

    async function emptyTrash() {
      if (!confirm('Esvaziar permanentemente todos os itens da Lixeira?')) return;
      const res = await fetch('/api/trash/empty', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({mailbox_id: currentMailboxId})
      });
      const d = await res.json().catch(() => ({}));
      selectedEmail = null;
      await Promise.all([loadEmails(), loadStats()]);
      toast(`Lixeira esvaziada (${d.deleted || 0} removidos).`);
    }

    // ================= COMPOSE =================
    function fmtCmd(cmd) { document.execCommand(cmd, false, null); document.getElementById('composeEditor').focus(); }
    function insertLinkCmd() { const u = prompt('URL (https://...):', 'https://'); if (u) document.execCommand('createLink', false, u); }
    function toggleCcBcc(forceOpen = false) {
      const w = document.getElementById('ccBccWrap');
      w.style.display = (forceOpen || w.style.display === 'none') ? 'flex' : 'none';
    }
    function getSelectedMailboxObj() {
      const id = document.getElementById('sendFrom').value;
      return mailboxes.find(m => m.id === id) || mailboxes[0] || null;
    }
    function appendSignatureManual() {
      const m = getSelectedMailboxObj();
      if (!m || !m.signature) { toast('Configure uma assinatura para esta caixa em ⚙️ Gerir.'); return; }
      document.getElementById('composeEditor').innerHTML += `<br><br><div class="sm-sig">--<br>${m.signature.replace(/\n/g, '<br>')}</div>`;
    }
    function applyMailboxSignatureIfFresh() {
      const ed = document.getElementById('composeEditor');
      if (ed.innerText.trim() === '') {
        const m = getSelectedMailboxObj();
        if (m && m.signature) ed.innerHTML = `<br><br><div class="sm-sig">--<br>${m.signature.replace(/\n/g, '<br>')}</div>`;
      }
    }

    function openCompose(prefill = {}) {
      document.getElementById('composeDraftId').value = prefill.draft_id || '';
      document.getElementById('composeInReplyTo').value = prefill.in_reply_to || '';
      document.getElementById('composeTitle').innerText = prefill.title || '✍️ Nova Mensagem';
      if (prefill.mailbox_id) document.getElementById('sendFrom').value = prefill.mailbox_id;
      else if (currentMailboxId) document.getElementById('sendFrom').value = currentMailboxId;

      document.getElementById('sendTo').value = prefill.to || '';
      document.getElementById('sendCc').value = prefill.cc || '';
      document.getElementById('sendBcc').value = prefill.bcc || '';
      document.getElementById('sendSubject').value = prefill.subject || '';
      toggleCcBcc(Boolean(prefill.cc || prefill.bcc));

      pendingAttachments = [];
      renderPendingAttachments();

      const ed = document.getElementById('composeEditor');
      ed.innerHTML = prefill.html || '';
      if (!prefill.html) applyMailboxSignatureIfFresh();

      document.getElementById('composeModal').classList.add('open');
    }

    function openDraftInCompose(draft) {
      openCompose({
        title: '📝 Editando Rascunho',
        draft_id: draft.id,
        mailbox_id: draft.mailbox_id,
        to: draft.recipient || '',
        cc: draft.cc || '',
        bcc: draft.bcc || '',
        subject: draft.subject === '(Rascunho sem assunto)' ? '' : (draft.subject || ''),
        html: draft.body_html || esc(draft.body_text || '').replace(/\n/g, '<br>')
      });
    }

    function closeCompose() { document.getElementById('composeModal').classList.remove('open'); }

    function replySelected(replyAll = false) {
      if (!selectedEmail) return;
      const replyTarget = selectedEmail.reply_to || selectedEmail.sender;
      const ccVal = (replyAll && selectedEmail.cc) ? selectedEmail.cc : '';
      const subj = /^re:/i.test(selectedEmail.subject || '') ? selectedEmail.subject : ('Re: ' + (selectedEmail.subject || ''));
      const quote = `<br><br><blockquote style="border-left:3px solid #64748b;padding-left:10px;color:#94a3b8;">Em ${esc(fmtDate(selectedEmail.received_at))}, ${esc(selectedEmail.sender)} escreveu:<br>${selectedEmail.body_html || esc(selectedEmail.body_text || '').replace(/\n/g, '<br>')}</blockquote>`;
      openCompose({
        title: replyAll ? '↩️ Responder a Todos' : '↩️ Responder',
        mailbox_id: selectedEmail.mailbox_id,
        to: replyTarget,
        cc: ccVal,
        subject: subj,
        in_reply_to: selectedEmail.message_id || '',
        html: quote
      });
    }

    function forwardSelected() {
      if (!selectedEmail) return;
      const subj = /^(fwd?|enc):/i.test(selectedEmail.subject || '') ? selectedEmail.subject : ('Enc: ' + (selectedEmail.subject || ''));
      const quote = `<br><br><div style="border-top:1px solid #475569;padding-top:10px;color:#94a3b8;">---------- Mensagem encaminhada ----------<br><b>De:</b> ${esc(selectedEmail.sender)}<br><b>Data:</b> ${esc(fmtDate(selectedEmail.received_at))}<br><b>Assunto:</b> ${esc(selectedEmail.subject)}<br><br>${selectedEmail.body_html || esc(selectedEmail.body_text || '').replace(/\n/g, '<br>')}</div>`;
      openCompose({title: '➡️ Encaminhar Mensagem', mailbox_id: selectedEmail.mailbox_id, subject: subj, html: quote});
    }

    function handleFileSelect(ev) {
      Array.from(ev.target.files || []).forEach(file => {
        const reader = new FileReader();
        reader.onload = () => {
          const b64 = String(reader.result || '').split(',')[1] || '';
          pendingAttachments.push({filename: file.name, content_type: file.type || 'application/octet-stream', size: file.size, content_base64: b64});
          renderPendingAttachments();
        };
        reader.readAsDataURL(file);
      });
      ev.target.value = '';
    }

    function renderPendingAttachments() {
      document.getElementById('composeAttList').innerHTML = pendingAttachments.map((a, idx) => `
        <span class="att-chip">
          📎 ${esc(a.filename)} (${fmtSize(a.size)})
          <button type="button" style="background:none;border:none;color:#fca5a5;cursor:pointer;font-weight:800;" onclick="pendingAttachments.splice(${idx},1);renderPendingAttachments();">✕</button>
        </span>
      `).join('');
    }

    async function saveDraft() {
      const ed = document.getElementById('composeEditor');
      const res = await fetch('/api/drafts', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          draft_id: document.getElementById('composeDraftId').value,
          mailbox_id: document.getElementById('sendFrom').value,
          to: document.getElementById('sendTo').value,
          cc: document.getElementById('sendCc').value,
          bcc: document.getElementById('sendBcc').value,
          subject: document.getElementById('sendSubject').value,
          body_html: ed.innerHTML,
          body_text: ed.innerText
        })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        document.getElementById('composeDraftId').value = d.draft_id || '';
        toast('💾 Rascunho salvo!');
        await Promise.all([loadStats(), loadEmails(true)]);
      } else toast('❌ ' + (d.error || 'Erro'));
    }

    async function sendEmail(e) {
      e.preventDefault();
      const btn = document.getElementById('sendBtn');
      const ed = document.getElementById('composeEditor');
      btn.disabled = true;
      btn.innerText = '⏳ Enviando...';
      try {
        const res = await fetch('/api/send', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({
            draft_id: document.getElementById('composeDraftId').value,
            mailbox_id: document.getElementById('sendFrom').value,
            to: document.getElementById('sendTo').value,
            cc: document.getElementById('sendCc').value,
            bcc: document.getElementById('sendBcc').value,
            in_reply_to: document.getElementById('composeInReplyTo').value,
            subject: document.getElementById('sendSubject').value,
            body_html: ed.innerHTML,
            body_text: ed.innerText,
            attachments: pendingAttachments
          })
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) { toast('❌ ' + (data.error || 'Falha ao enviar')); return; }
        closeCompose();
        toast('✅ ' + (data.detail || 'E-mail enviado!'));
        await Promise.all([loadStats(), loadContacts(), loadEmails()]);
      } finally {
        btn.disabled = false;
        btn.innerText = '🚀 Enviar Agora';
      }
    }

    // ================= CONTATOS =================
    async function openContactsView(el) {
      currentFolder = 'contacts';
      currentLabelId = '';
      toggleMobileDrawer(false);
      document.querySelectorAll('[data-folder]').forEach(b => b.classList.remove('active'));
      if (el) el.classList.add('active');
      document.getElementById('folderTitleLbl').innerText = '👥 Contatos';
      document.getElementById('emptyTrashBtn').style.display = 'none';
      document.getElementById('markAllReadBtn').style.display = 'none';
      await loadContacts();

      document.getElementById('emailList').innerHTML = contacts.length ? contacts.map(c => {
        const av = avatarInfo(c.display_name || c.email);
        return `
          <div class="email-row" style="grid-template-columns:34px 1fr;" onclick="openCompose({to: '${esc(c.email)}'})">
            <div class="avatar" style="background:${c.blocked ? '#dc2626' : av.bg};">${c.blocked ? '⛔' : esc(av.initials)}</div>
            <div class="email-main">
              <div class="email-top">
                <span class="email-peer-name">${esc(c.display_name || c.email)}</span>
                <button class="btn btn-ghost" style="padding:2px 7px;font-size:11px;" onclick="event.stopPropagation();toggleBlockContact('${esc(c.id)}', ${c.blocked ? 0 : 1})">
                  ${c.blocked ? 'Desbloquear' : 'Bloquear'}
                </button>
              </div>
              <div class="email-snip">${esc(c.email)} • ${c.blocked ? 'Bloqueado (vai p/ Spam)' : esc(c.source || '')}</div>
            </div>
          </div>
        `;
      }).join('') : '<div style="padding:28px;text-align:center;color:var(--dim);">Nenhum contato salvo.</div>';

      document.getElementById('readPane').innerHTML = `
        <div style="padding:28px;max-width:460px;">
          <h3 style="margin-bottom:8px;">👥 Novo Contato</h3>
          <p style="font-size:12.5px;color:var(--muted);margin-bottom:16px;">Clique em qualquer contato à esquerda para escrever para ele, ou cadastre abaixo.</p>
          <form onsubmit="addContactManual(event)" style="display:grid;gap:10px;">
            <input type="text" id="newCntName" placeholder="Nome completo" style="padding:9px 12px;border-radius:8px;background:#060911;border:1px solid var(--border-strong);color:#fff;">
            <input type="email" id="newCntEmail" placeholder="email@dominio.com" required style="padding:9px 12px;border-radius:8px;background:#060911;border:1px solid var(--border-strong);color:#fff;">
            <button type="submit" class="btn btn-primary">➕ Salvar Contato</button>
          </form>
        </div>
      `;
    }

    async function addContactManual(e) {
      e.preventDefault();
      const res = await fetch('/api/contacts', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({display_name: document.getElementById('newCntName').value, email: document.getElementById('newCntEmail').value})
      });
      if (res.ok) { toast('Contato salvo!'); openContactsView(); }
    }

    async function toggleBlockContact(id, blocked) {
      await fetch('/api/contacts/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({blocked})
      });
      toast(blocked ? '⛔ Remetente bloqueado!' : 'Contato desbloqueado.');
      openContactsView();
    }

    // ================= COMMAND PALETTE & SHORTCUTS =================
    function openCommandPalette() {
      document.getElementById('cmdModal').classList.add('open');
      const inp = document.getElementById('cmdInput');
      inp.value = '';
      renderCommandItems();
      setTimeout(() => inp.focus(), 40);
    }
    function closeCommandPalette() { document.getElementById('cmdModal').classList.remove('open'); }

    function getCommands() {
      const base = [
        {label: '✍️ Escrever novo e-mail', hint: 'c', run: () => openCompose()},
        {label: '🔄 Sincronizar Caixa de Entrada (Resend)', hint: 'Sync', run: () => syncInboundNow()},
        {label: '📥 Ir para Caixa de Entrada', hint: 'Pasta', run: () => setFolder('inbox', document.querySelector('[data-folder="inbox"]'))},
        {label: '📤 Ir para Caixa de Envio', hint: 'Pasta', run: () => setFolder('sent', document.querySelector('[data-folder="sent"]'))},
        {label: '📝 Ir para Rascunhos', hint: 'Pasta', run: () => setFolder('drafts', document.querySelector('[data-folder="drafts"]'))},
        {label: '🚫 Ir para Spam', hint: 'Pasta', run: () => setFolder('spam', document.querySelector('[data-folder="spam"]'))},
        {label: '👥 Abrir Agenda de Contatos', hint: 'Agenda', run: () => openContactsView(document.querySelector('[data-folder="contacts"]'))},
        {label: '🌙 Alternar tema Claro/Escuro na leitura', hint: 'Visual', run: () => toggleReaderTheme()},
        {label: '⚙️ Configurações: Caixas & Assinaturas', hint: 'Admin', run: () => openAdminModal('mailboxes')},
        {label: '🔑 Configurações: API Keys de Envio', hint: 'Admin', run: () => openAdminModal('apikeys')},
        {label: '👤 Alterar Minha Senha / Perfil', hint: 'Conta', run: () => openAdminModal('profile')},
      ];
      mailboxes.forEach(m => {
        base.push({label: `📧 Filtrar caixa: ${m.address}`, hint: 'Caixa', run: () => setMailbox(m.id)});
      });
      return base;
    }

    function renderCommandItems() {
      const q = document.getElementById('cmdInput').value.trim().toLowerCase();
      const cmds = getCommands().filter(c => !q || c.label.toLowerCase().includes(q));
      window._filteredCmds = cmds;
      document.getElementById('cmdList').innerHTML = cmds.map((c, idx) => `
        <div class="cmd-item ${idx === 0 ? 'selected' : ''}" onclick="execCommandIdx(${idx})">
          <span>${esc(c.label)}</span><span class="kbd-hint">${esc(c.hint)}</span>
        </div>
      `).join('');
    }

    function execCommandIdx(idx) {
      const c = (window._filteredCmds || [])[idx];
      closeCommandPalette();
      if (c) c.run();
    }

    function openShortcutsModal() { document.getElementById('shortcutsModal').classList.add('open'); }

    document.addEventListener('keydown', ev => {
      if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') {
        ev.preventDefault();
        openCommandPalette();
        return;
      }
      if (ev.key === 'Escape') {
        document.querySelectorAll('.modal-bg.open').forEach(m => m.classList.remove('open'));
        return;
      }
      if (document.getElementById('cmdModal').classList.contains('open') && ev.key === 'Enter') {
        ev.preventDefault();
        execCommandIdx(0);
        return;
      }
      const tag = (ev.target.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || ev.target.isContentEditable) return;
      if (document.querySelector('.modal-bg.open')) return;

      if (ev.key === 'c') { ev.preventDefault(); openCompose(); }
      else if (ev.key === '/') { ev.preventDefault(); document.getElementById('searchInput').focus(); }
      else if (ev.key === '?') { ev.preventDefault(); openShortcutsModal(); }
      else if (ev.key === 'r' && selectedEmail) { ev.preventDefault(); replySelected(false); }
      else if (ev.key === 'a' && selectedEmail) { ev.preventDefault(); replySelected(true); }
      else if (ev.key === 'f' && selectedEmail) { ev.preventDefault(); forwardSelected(); }
      else if (ev.key === 'e' && selectedEmail) { ev.preventDefault(); patchEmail(selectedEmail.id, {folder: 'archive'}); }
      else if (ev.key === '#' && selectedEmail) { ev.preventDefault(); patchEmail(selectedEmail.id, {folder: 'trash'}); }
      else if ((ev.key === 'j' || ev.key === 'k') && emails.length) {
        ev.preventDefault();
        const curIdx = selectedEmail ? emails.findIndex(x => x.id === selectedEmail.id) : -1;
        const nextIdx = ev.key === 'j' ? Math.min(emails.length - 1, curIdx + 1) : Math.max(0, curIdx - 1);
        if (emails[nextIdx]) handleEmailClick(emails[nextIdx].id);
      }
    });

    // ================= MODAL DE GESTÃO & PERFIL =================
    function openAdminModal(tab = 'mailboxes') {
      toggleMobileDrawer(false);
      document.getElementById('adminModal').classList.add('open');
      document.querySelectorAll('#adminModal .tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
      renderAdminTab(tab);
    }

    function switchAdminTab(tab, btn) {
      document.querySelectorAll('#adminModal .tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderAdminTab(tab);
    }

    async function renderAdminTab(tab) {
      const box = document.getElementById('adminTabContent');
      box.innerHTML = '<div style="color:var(--dim);font-size:12.5px;">Carregando...</div>';

      if (tab === 'mailboxes') {
        await loadMailboxes();
        box.innerHTML = `
          <form onsubmit="createMailbox(event)" style="display:grid;grid-template-columns:1fr 1fr auto;gap:8px;">
            <input type="email" id="newBoxAddr" placeholder="nova@sentineldns.net" required>
            <input type="text" id="newBoxName" placeholder="Nome de exibição (ex: Comercial)" required>
            <button type="submit" class="btn btn-primary">➕ Criar Caixa</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${mailboxes.map(m => `
              <div class="card-row" style="flex-direction:column;align-items:stretch;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                  <div><strong>${esc(m.display_name)}</strong> &lt;<span class="mono" style="color:var(--accent);">${esc(m.address)}</span>&gt;</div>
                  <button class="btn btn-ghost" onclick="saveMailboxSig('${esc(m.id)}')">💾 Salvar Assinatura</button>
                </div>
                <textarea id="sig-${esc(m.id)}" rows="2" placeholder="Assinatura automática desta caixa">${esc(m.signature || '')}</textarea>
              </div>
            `).join('')}
          </div>
        `;
      } else if (tab === 'domains') {
        const [, cfgRes] = await Promise.all([loadDomains(), fetch('/api/settings')]);
        const cfg = cfgRes.ok ? await cfgRes.json() : {endpoints:{}, providers:{}};
        const ep = cfg.endpoints || {};
        const pv = cfg.providers || {};
        box.innerHTML = `
          <form onsubmit="createDomain(event)" style="display:grid;grid-template-columns:1fr auto;gap:8px;">
            <input type="text" id="newDomHost" placeholder="novodominio.com.br" required>
            <button type="submit" class="btn btn-primary">🌐 Adicionar Domínio</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${domains.map(d => `
              <div class="card-row">
                <span>🌐 <strong>${esc(d.hostname)}</strong> <span style="color:#34d399;font-size:11px;">• ativo</span></span>
                <button class="btn btn-danger" onclick="deleteDomain('${esc(d.id)}')">Remover</button>
              </div>
            `).join('')}
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:4px;">
            <strong style="font-size:12.5px;">🔍 Saúde DNS &amp; Entregabilidade (MX / SPF / DKIM / DMARC)</strong>
            <button type="button" class="btn btn-primary" onclick="checkDnsHealthNow()" id="dnsChkBtn">🔍 Verificar DNS Agora</button>
          </div>
          <div id="dnsHealthResults" style="display:flex;flex-direction:column;gap:8px;"></div>
          <div class="card-row" style="flex-direction:column;align-items:flex-start;gap:6px;">
            <div>🚀 Resend Outbound: <b style="color:${pv.resend_outbound ? '#34d399' : '#f87171'}">${pv.resend_outbound ? 'Ativo' : 'Off'}</b> • Resend Inbound Svix: <b style="color:${pv.resend_webhook_secret ? '#34d399' : '#fbbf24'}">${pv.resend_webhook_secret ? 'Ativo' : 'Secret Padrão'}</b> • Relay Cloudflare: <b style="color:${pv.inbound_webhook_secret ? '#34d399' : '#f87171'}">${pv.inbound_webhook_secret ? 'Ativo' : 'Off'}</b> • IA Gratuita: <b style="color:${pv.ai_copilot ? '#c084fc' : '#94a3b8'}">${pv.ai_copilot ? 'Conectada' : 'Off'}</b></div>
            <div class="mono">Cloudflare Relay: <span style="color:var(--accent);">${esc(ep.cloudflare_inbound || '/api/inbound')}</span></div>
            <div class="mono">Resend Inbound: <span style="color:var(--accent);">${esc(ep.resend_inbound || '/api/inbound/resend')}</span></div>
            <div class="mono">API Transacional: <span style="color:var(--accent);">${esc(ep.transactional_send || '/api/v1/send')}</span></div>
          </div>
        `;
      } else if (tab === 'rules') {
        const [rRes] = await Promise.all([fetch('/api/rules'), loadLabels()]);
        const rules = rRes.ok ? await rRes.json() : [];
        box.innerHTML = `
          <form onsubmit="createRuleForm(event)" style="display:grid;gap:8px;">
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;">
              <input type="text" id="ruleName" placeholder="Nome (ex: Arquivar DMARC)" required>
              <select id="ruleField">
                <option value="subject">Assunto contém</option>
                <option value="sender">Remetente contém</option>
                <option value="recipient">Destinatário contém</option>
                <option value="body">Corpo contém</option>
              </select>
              <input type="text" id="rulePattern" placeholder="Texto (ex: Report domain:)" required>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr auto auto;gap:8px;align-items:center;">
              <select id="ruleFolder">
                <option value="">Manter na Entrada</option>
                <option value="archive">🗄️ Mover p/ Arquivo</option>
                <option value="spam">🚫 Mover p/ Spam</option>
                <option value="trash">🗑️ Mover p/ Lixeira</option>
              </select>
              <select id="ruleLabel">
                <option value="">Sem etiqueta extra</option>
                ${labels.map(l => `<option value="${esc(l.id)}">🏷️ ${esc(l.name)}</option>`).join('')}
              </select>
              <label style="font-size:12px;display:inline-flex;align-items:center;gap:5px;white-space:nowrap;">
                <input type="checkbox" id="ruleMarkRead" style="width:auto;"> Marcar lido
              </label>
              <button type="submit" class="btn btn-primary">➕ Criar Regra</button>
            </div>
          </form>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:var(--muted);">Regras rodam automaticamente ao receber novos e-mails.</span>
            <button type="button" class="btn btn-ghost" onclick="runRulesNow()">⚡ Aplicar na Entrada Agora</button>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${rules.length ? rules.map(r => `
              <div class="card-row">
                <div>
                  <strong>${esc(r.name)}</strong> • <span class="mono" style="color:var(--accent);">${esc(r.field)} ~ "${esc(r.pattern)}"</span>
                  <div style="font-size:11px;color:var(--dim);">Ação: ${esc(r.action_folder || 'manter')} ${r.mark_read ? '• marcar lido' : ''}</div>
                </div>
                <button class="btn btn-danger" onclick="deleteRule('${esc(r.id)}')">Excluir</button>
              </div>
            `).join('') : '<div style="font-size:12px;color:var(--dim);">Nenhuma regra criada ainda.</div>'}
          </div>
        `;
      } else if (tab === 'templates') {
        await loadTemplates();
        box.innerHTML = `
          <form onsubmit="createTemplateForm(event)" style="display:grid;gap:8px;">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
              <input type="text" id="tplTitle" placeholder="Nome do modelo (ex: Orçamento Enviado)" required>
              <input type="text" id="tplSubj" placeholder="Assunto sugerido (opcional)">
            </div>
            <textarea id="tplBody" rows="3" placeholder="Texto/HTML da resposta rápida..." required></textarea>
            <button type="submit" class="btn btn-primary" style="justify-self:start;">➕ Salvar Modelo Rápido</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${templates.map(t => `
              <div class="card-row">
                <div><strong>${esc(t.title)}</strong><div style="font-size:11.5px;color:var(--dim);">${esc(t.body_html.replace(/<[^>]+>/g, ' ').slice(0, 90))}...</div></div>
                <button class="btn btn-danger" onclick="deleteTemplate('${esc(t.id)}')">Excluir</button>
              </div>
            `).join('')}
          </div>
        `;
      } else if (tab === 'labels') {
        await loadLabels();
        box.innerHTML = `
          <form onsubmit="createLabelForm(event)" style="display:grid;grid-template-columns:1fr 110px auto;gap:8px;">
            <input type="text" id="lblName" placeholder="Nova etiqueta (ex: VIP, Jurídico)" required>
            <input type="color" id="lblColor" value="#38bdf8" style="height:38px;padding:3px;">
            <button type="submit" class="btn btn-primary">➕ Criar Etiqueta</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${labels.map(l => `
              <div class="card-row">
                <span style="display:inline-flex;align-items:center;gap:8px;"><span class="lbl-dot" style="background:${esc(l.color)};"></span><strong>${esc(l.name)}</strong></span>
                <button class="btn btn-danger" onclick="deleteLabel('${esc(l.id)}')">Remover</button>
              </div>
            `).join('')}
          </div>
        `;
      } else if (tab === 'team') {
        const uRes = await fetch('/api/users');
        const users = uRes.ok ? await uRes.json() : [];
        box.innerHTML = `
          <form onsubmit="createUser(event)" style="display:grid;grid-template-columns:1fr 1fr 1fr auto;gap:8px;">
            <input type="text" id="newUserName" placeholder="Nome" required>
            <input type="email" id="newUserEmail" placeholder="usuario@dominio.com" required>
            <input type="password" id="newUserPass" placeholder="Senha (mín. 6)" required>
            <button type="submit" class="btn btn-primary">👤 Criar Conta</button>
          </form>
          <form onsubmit="shareMailboxForm(event)" style="display:grid;grid-template-columns:1fr 1fr auto;gap:8px;">
            <select id="shareMboxId">${mailboxes.map(m => `<option value="${esc(m.id)}">${esc(m.address)}</option>`).join('')}</select>
            <select id="shareUserId">${users.map(u => `<option value="${esc(u.id)}">${esc(u.name)} (${esc(u.email)})</option>`).join('')}</select>
            <button type="submit" class="btn btn-ghost">🤝 Compartilhar Caixa</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${users.map(u => `<div class="card-row"><span>👤 <strong>${esc(u.name)}</strong> (${esc(u.email)})</span><span class="badge-muted">${esc(u.role)}</span></div>`).join('')}
          </div>
        `;
      } else if (tab === 'apikeys') {
        const kRes = await fetch('/api/api-keys');
        const keys = kRes.ok ? await kRes.json() : [];
        box.innerHTML = `
          <form onsubmit="createApiKey(event)" style="display:grid;grid-template-columns:1fr 1fr auto;gap:8px;">
            <input type="text" id="newKeyName" placeholder="Nome da chave (ex: App Externo)" required>
            <select id="newKeyMbox">
              <option value="">Todas as caixas (Global)</option>
              ${mailboxes.map(m => `<option value="${esc(m.id)}">${esc(m.address)}</option>`).join('')}
            </select>
            <button type="submit" class="btn btn-primary">🔑 Gerar Chave</button>
          </form>
          <div id="newKeyReveal" style="display:none;" class="card-row"></div>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${keys.map(k => `
              <div class="card-row">
                <div><strong>${esc(k.name)}</strong> • <span class="mono" style="color:var(--accent);">${esc(k.prefix)}...</span><div style="font-size:11px;color:var(--dim);">Caixa: ${esc(k.mailbox_address || 'Global')} • Último uso: ${esc(k.last_used_at || 'nunca')}</div></div>
                <button class="btn btn-danger" onclick="deleteApiKey('${esc(k.id)}')">Revogar</button>
              </div>
            `).join('')}
          </div>
        `;
      } else if (tab === 'branding') {
        const cfgRes = await fetch('/api/settings');
        const cfg = cfgRes.ok ? await cfgRes.json() : {};
        box.innerHTML = `
          <form onsubmit="saveBranding(event)" style="display:grid;gap:10px;max-width:400px;">
            <label style="font-size:12px;color:var(--muted);">Nome do Webmail</label>
            <input type="text" id="brandNameInp" value="${esc(cfg.brand_name || 'Sentinel Mail')}" required>
            <label style="font-size:12px;color:var(--muted);">Cor Principal (Hex)</label>
            <input type="text" id="brandColorInp" value="${esc(cfg.brand_color || '#38bdf8')}" required>
            <button type="submit" class="btn btn-primary">🎨 Salvar Marca</button>
          </form>
        `;
      } else if (tab === 'profile') {
        box.innerHTML = `
          <form onsubmit="saveProfileForm(event)" style="display:grid;gap:10px;max-width:420px;">
            <label style="font-size:12px;color:var(--muted);">Meu Nome de Exibição</label>
            <input type="text" id="profName" value="${esc(currentUser?.name || '')}" required>
            <label style="font-size:12px;color:var(--muted);">Senha Atual (preencha apenas se quiser trocar a senha)</label>
            <input type="password" id="profCurPass" placeholder="••••••••">
            <label style="font-size:12px;color:var(--muted);">Nova Senha</label>
            <input type="password" id="profNewPass" placeholder="Mínimo 6 caracteres">
            <button type="submit" class="btn btn-primary">💾 Atualizar Perfil / Senha</button>
          </form>
        `;
      }
    }

    async function checkDnsHealthNow() {
      const btn = document.getElementById('dnsChkBtn');
      const box = document.getElementById('dnsHealthResults');
      if (btn) btn.disabled = true;
      box.innerHTML = '<div style="font-size:12px;color:var(--muted);">Consultando registros MX, SPF, DKIM e DMARC...</div>';
      try {
        const res = await fetch('/api/domains/health');
        const list = res.ok ? await res.json() : [];
        box.innerHTML = list.map(d => `
          <div class="card-row" style="flex-direction:column;align-items:stretch;gap:6px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <strong>🌐 ${esc(d.domain)}</strong>
              <span class="pill ${d.score === 100 ? 'pill-dmarc' : 'pill-warn'}">Saúde: ${d.score}/100</span>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;font-size:11.5px;">
              <span>MX: <b style="color:${d.mx.ok ? '#34d399' : '#f87171'}">${d.mx.ok ? 'OK' : 'Ausente'}</b></span>
              <span>SPF: <b style="color:${d.spf.ok ? '#34d399' : '#f87171'}">${d.spf.ok ? 'OK' : 'Ausente'}</b></span>
              <span>DKIM: <b style="color:${d.dkim.ok ? '#34d399' : '#fbbf24'}">${d.dkim.ok ? 'OK' : 'Não detectado'}</b></span>
              <span>DMARC: <b style="color:${d.dmarc.ok ? '#34d399' : '#f87171'}">${d.dmarc.ok ? 'OK' : 'Ausente'}</b></span>
            </div>
          </div>
        `).join('');
      } finally {
        if (btn) btn.disabled = false;
      }
    }

    async function createRuleForm(e) {
      e.preventDefault();
      const res = await fetch('/api/rules', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          name: document.getElementById('ruleName').value,
          field: document.getElementById('ruleField').value,
          pattern: document.getElementById('rulePattern').value,
          action_folder: document.getElementById('ruleFolder').value,
          action_label_id: document.getElementById('ruleLabel').value,
          mark_read: document.getElementById('ruleMarkRead').checked
        })
      });
      if (res.ok) { toast('🤖 Regra criada!'); renderAdminTab('rules'); }
    }

    async function deleteRule(id) {
      await fetch('/api/rules/' + encodeURIComponent(id), {method: 'DELETE'});
      renderAdminTab('rules');
    }

    async function runRulesNow() {
      const res = await fetch('/api/rules/run', {method: 'POST'});
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        toast(`⚡ Regras aplicadas em ${d.matched || 0} e-mail(s)!`);
        await Promise.all([loadEmails(), loadStats(), loadMailboxes()]);
      }
    }

    async function createTemplateForm(e) {
      e.preventDefault();
      const htmlBody = '<p>' + esc(document.getElementById('tplBody').value).replace(/\n/g, '<br>') + '</p>';
      await fetch('/api/templates', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({title: document.getElementById('tplTitle').value, subject: document.getElementById('tplSubj').value, body_html: htmlBody})
      });
      toast('Modelo salvo!');
      renderAdminTab('templates');
    }
    async function deleteTemplate(id) { await fetch('/api/templates/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('templates'); }

    async function createLabelForm(e) {
      e.preventDefault();
      await fetch('/api/labels', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({name: document.getElementById('lblName').value, color: document.getElementById('lblColor').value})
      });
      toast('Etiqueta criada!');
      renderAdminTab('labels');
    }
    async function deleteLabel(id) { await fetch('/api/labels/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('labels'); }

    async function saveProfileForm(e) {
      e.preventDefault();
      const res = await fetch('/api/profile', {
        method: 'PATCH', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          name: document.getElementById('profName').value,
          current_password: document.getElementById('profCurPass').value,
          new_password: document.getElementById('profNewPass').value
        })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        currentUser.name = document.getElementById('profName').value;
        document.getElementById('userInfoBox').innerText = currentUser.name;
        toast('✅ Perfil atualizado com sucesso!');
      } else toast('❌ ' + (d.error || 'Erro'));
    }

    async function saveMailboxSig(id) {
      const sig = document.getElementById('sig-' + id).value;
      const res = await fetch('/api/mailboxes/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({signature: sig})
      });
      if (res.ok) { await loadMailboxes(); toast('Assinatura salva!'); }
    }
    async function createDomain(e) {
      e.preventDefault();
      const res = await fetch('/api/domains', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ hostname: document.getElementById('newDomHost').value })
      });
      if (res.ok) { toast('Domínio adicionado!'); renderAdminTab('domains'); loadDomains(); }
    }
    async function deleteDomain(id) { await fetch('/api/domains/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('domains'); loadDomains(); }
    async function createMailbox(e) {
      e.preventDefault();
      const res = await fetch('/api/mailboxes', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ address: document.getElementById('newBoxAddr').value, display_name: document.getElementById('newBoxName').value, is_shared: true })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) { toast('Caixa criada!'); renderAdminTab('mailboxes'); loadDomains(); } else toast('❌ ' + (d.error || 'Erro'));
    }
    async function createUser(e) {
      e.preventDefault();
      const res = await fetch('/api/users', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ name: document.getElementById('newUserName').value, email: document.getElementById('newUserEmail').value, password: document.getElementById('newUserPass').value })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) { toast('Usuário criado!'); renderAdminTab('team'); } else toast('❌ ' + (d.error || 'Erro'));
    }
    async function shareMailboxForm(e) {
      e.preventDefault();
      const mid = document.getElementById('shareMboxId').value;
      const uid = document.getElementById('shareUserId').value;
      const res = await fetch(`/api/mailboxes/${encodeURIComponent(mid)}/share`, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({user_id: uid})
      });
      if (res.ok) toast('🤝 Acesso liberado!');
    }
    async function createApiKey(e) {
      e.preventDefault();
      const res = await fetch('/api/api-keys', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ name: document.getElementById('newKeyName').value, mailbox_id: document.getElementById('newKeyMbox').value })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        await renderAdminTab('apikeys');
        const rev = document.getElementById('newKeyReveal');
        rev.style.display = 'flex';
        rev.innerHTML = `<div>✅ Copie sua chave agora: <code class="mono" style="color:#34d399;user-select:all;">${esc(d.api_key)}</code></div>`;
      }
    }
    async function deleteApiKey(id) { if (!confirm('Revogar esta API Key?')) return; await fetch('/api/api-keys/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('apikeys'); }
    async function saveBranding(e) {
      e.preventDefault();
      const name = document.getElementById('brandNameInp').value;
      const color = document.getElementById('brandColorInp').value;
      const res = await fetch('/api/settings', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({brand_name: name, brand_color: color})
      });
      if (res.ok) {
        document.getElementById('brandTitleText').innerText = name;
        document.documentElement.style.setProperty('--accent', color);
        toast('🎨 Marca atualizada!');
      }
    }
    async function logout() { await fetch('/api/logout', {method:'POST'}); window.location.href = '/login'; }

    init();
  </script>
</body>
</html>"""


def render_login_html(brand_name: str | None = None, brand_color: str | None = None) -> str:
    b_name = html.escape(brand_name or os.getenv("BRAND_NAME", "Sentinel Mail"))
    b_color = html.escape(brand_color or os.getenv("BRAND_COLOR", "#38bdf8"))
    return LOGIN_TEMPLATE.replace("__BRAND_NAME__", b_name).replace("__BRAND_COLOR__", b_color)


def render_app_html(brand_name: str | None = None, brand_color: str | None = None) -> str:
    b_name = html.escape(brand_name or os.getenv("BRAND_NAME", "Sentinel Mail"))
    b_color = html.escape(brand_color or os.getenv("BRAND_COLOR", "#38bdf8"))
    return APP_TEMPLATE.replace("__BRAND_NAME__", b_name).replace("__BRAND_COLOR__", b_color)
