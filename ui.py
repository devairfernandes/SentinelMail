"""Interface Webmail v3.0 (Operate-mode Linear/Superhuman UX, Escudo Anti-Phishing, Leitor DMARC, IA e PWA)."""

from __future__ import annotations

import html
import os


LOGIN_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#05070c">
  <meta name="description" content="Webmail corporativo blindado com Escudo Anti-Phishing/BEC, Decodificador DMARC visual, Co-Piloto de IA, Caixas Compartilhadas e API Transacional.">
  <link rel="manifest" href="/manifest.json">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <title>__BRAND_NAME__ — Webmail Corporativo Blindado &amp; IA</title>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #05070c;
      --core: #0a0e17;
      --core-elev: #0e1422;
      --accent: __BRAND_COLOR__;
      --emerald: #10b981;
      --amber: #f59e0b;
      --danger: #ef4444;
      --violet: #a855f7;
      --text: #f8fafc;
      --muted: #94a3b8;
      --dim: #64748b;
      --hairline: rgba(255, 255, 255, 0.08);
      --hairline-bright: rgba(255, 255, 255, 0.15);
      --ease-spring: cubic-bezier(0.32, 0.72, 0, 1);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; }
    html { scroll-behavior: smooth; background: var(--bg); color: var(--text); -webkit-font-smoothing: antialiased; }
    body {
      min-height: 100dvh; overflow-x: hidden; position: relative;
      background:
        radial-gradient(ellipse 70% 50% at 16% 8%, rgba(56, 189, 248, 0.13), transparent 60%),
        radial-gradient(ellipse 55% 45% at 86% 22%, rgba(16, 185, 129, 0.08), transparent 62%),
        radial-gradient(ellipse 60% 50% at 50% 95%, rgba(168, 85, 247, 0.08), transparent 65%),
        var(--bg);
    }
    /* Architectural Grid Backdrop (GPU-safe fixed layer) */
    body::before {
      content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
      background-image:
        linear-gradient(to right, rgba(255,255,255,0.024) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255,255,255,0.024) 1px, transparent 1px);
      background-size: 56px 56px;
      mask-image: radial-gradient(ellipse 80% 60% at 50% 18%, #000 35%, transparent 100%);
      -webkit-mask-image: radial-gradient(ellipse 80% 60% at 50% 18%, #000 35%, transparent 100%);
    }
    .mono { font-family: 'JetBrains Mono', monospace; }
    .container { width: 100%; max-width: 1200px; margin: 0 auto; padding: 0 24px; position: relative; z-index: 2; }

    /* Floating Fluid Island Navbar */
    .nav-wrap {
      position: sticky; top: 18px; z-index: 40; display: flex; justify-content: center; padding: 0 16px;
    }
    .nav-island {
      display: flex; align-items: center; justify-content: space-between; gap: 28px;
      width: 100%; max-width: 1152px; padding: 9px 12px 9px 20px; border-radius: 999px;
      background: rgba(10, 14, 23, 0.76); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
      border: 1px solid var(--hairline-bright);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 18px 50px rgba(0,0,0,0.5);
    }
    .brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: #fff; font-weight: 800; font-size: 15.5px; letter-spacing: -0.02em; }
    .brand-icon {
      width: 30px; height: 30px; border-radius: 9px; display: inline-flex; align-items: center; justify-content: center;
      background: linear-gradient(145deg, rgba(56,189,248,0.22), rgba(16,185,129,0.1));
      border: 1px solid rgba(56,189,248,0.4); color: var(--accent);
    }
    .nav-links { display: flex; align-items: center; gap: 24px; }
    .nav-links a { color: var(--muted); text-decoration: none; font-size: 13px; font-weight: 600; transition: color 0.25s var(--ease-spring); }
    .nav-links a:hover { color: #fff; }
    .nav-right { display: flex; align-items: center; gap: 12px; }
    .status-pill {
      display: inline-flex; align-items: center; gap: 7px; padding: 5px 11px; border-radius: 999px;
      background: rgba(16,185,129,0.09); border: 1px solid rgba(16,185,129,0.26);
      color: #6ee7b7; font-size: 11px; font-weight: 700; letter-spacing: 0.04em;
    }
    .pulse-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--emerald); box-shadow: 0 0 10px var(--emerald); }

    /* Double-Bezel (Doppelrand) Machined Architecture */
    .bezel-outer {
      padding: 7px; border-radius: 28px;
      background: rgba(255, 255, 255, 0.028);
      border: 1px solid rgba(255, 255, 255, 0.08);
      box-shadow: 0 32px 90px rgba(0, 0, 0, 0.65);
    }
    .bezel-core {
      border-radius: 21px; background: var(--core);
      border: 1px solid rgba(255, 255, 255, 0.07);
      box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.13);
      padding: 30px;
    }

    /* Button-in-Button Pill CTAs */
    .pill-btn {
      display: inline-flex; align-items: center; justify-content: space-between; gap: 12px;
      border-radius: 999px; padding: 7px 7px 7px 20px; font-size: 13.5px; font-weight: 700;
      text-decoration: none; cursor: pointer; border: 1px solid transparent;
      transition: transform 0.35s var(--ease-spring), background 0.35s var(--ease-spring), border-color 0.35s var(--ease-spring);
    }
    .pill-btn:active { transform: scale(0.98); }
    .pill-btn .icon-orb {
      width: 30px; height: 30px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
      transition: transform 0.35s var(--ease-spring); flex-shrink: 0;
    }
    .pill-btn:hover .icon-orb { transform: translate(2px, -1px) scale(1.05); }
    .pill-primary { background: var(--accent); color: #041019; }
    .pill-primary .icon-orb { background: rgba(4, 16, 25, 0.14); color: #041019; }
    .pill-ghost { background: rgba(255,255,255,0.04); border-color: var(--hairline-bright); color: #f1f5f9; }
    .pill-ghost:hover { background: rgba(255,255,255,0.08); }
    .pill-ghost .icon-orb { background: rgba(255,255,255,0.08); color: #fff; }
    .pill-sm { padding: 5px 5px 5px 15px; font-size: 12.5px; }
    .pill-sm .icon-orb { width: 25px; height: 25px; }

    /* Eyebrow Tag */
    .eyebrow {
      display: inline-flex; align-items: center; gap: 8px; border-radius: 999px;
      padding: 5px 13px; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.16em;
      font-weight: 700; color: var(--accent); background: rgba(56,189,248,0.09);
      border: 1px solid rgba(56,189,248,0.26); margin-bottom: 20px;
    }

    /* Hero Editorial Split */
    .hero-sec { padding: 62px 0 84px; }
    .hero-grid { display: grid; grid-template-columns: 1.18fr 428px; gap: 52px; align-items: center; }
    .hero-title {
      font-size: 48px; font-weight: 800; line-height: 1.09; letter-spacing: -0.035em;
      color: #ffffff; margin-bottom: 20px;
    }
    .hero-title .grad {
      background: linear-gradient(120deg, #ffffff 20%, var(--accent) 75%, #6ee7b7 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .hero-lead { font-size: 16.5px; line-height: 1.65; color: var(--muted); max-width: 560px; margin-bottom: 30px; }
    .cta-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 38px; }
    .metrics-bar {
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px;
      padding-top: 24px; border-top: 1px solid var(--hairline);
    }
    .metric-val { font-size: 18px; font-weight: 800; color: #fff; letter-spacing: -0.02em; margin-bottom: 3px; }
    .metric-lbl { font-size: 11.5px; color: var(--dim); font-weight: 600; }

    /* Login Vault Form */
    .vault-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
    .vault-title { font-size: 19px; font-weight: 800; letter-spacing: -0.02em; color: #fff; margin-bottom: 4px; }
    .vault-sub { font-size: 12.5px; color: var(--muted); }
    .enc-tag {
      font-size: 10px; font-weight: 700; padding: 4px 9px; border-radius: 999px;
      background: rgba(16,185,129,0.1); border: 1px solid rgba(16,185,129,0.28); color: #6ee7b7;
    }
    .field-lbl { display: block; font-size: 12px; color: #cbd5e1; margin-bottom: 7px; font-weight: 600; }
    .inp-shell {
      position: relative; display: flex; align-items: center; margin-bottom: 15px;
      background: #050811; border: 1px solid rgba(255,255,255,0.11); border-radius: 12px;
      transition: border-color 0.25s var(--ease-spring), box-shadow 0.25s var(--ease-spring);
    }
    .inp-shell:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(56,189,248,0.13); }
    .inp-icon { padding-left: 13px; color: var(--dim); display: inline-flex; }
    .inp-shell input {
      width: 100%; background: transparent; border: none; padding: 12px 13px;
      color: #fff; font-size: 13.5px; outline: none;
    }
    .eye-btn {
      background: none; border: none; color: var(--dim); cursor: pointer; padding: 0 13px;
      display: inline-flex; align-items: center; transition: color 0.2s;
    }
    .eye-btn:hover { color: #cbd5e1; }
    .login-submit {
      width: 100%; margin-top: 4px; padding: 8px 8px 8px 22px; border-radius: 999px; border: none;
      background: var(--accent); color: #041019; font-size: 14px; font-weight: 800; cursor: pointer;
      display: flex; align-items: center; justify-content: space-between;
      transition: transform 0.3s var(--ease-spring), opacity 0.2s;
    }
    .login-submit:hover { opacity: 0.94; }
    .login-submit:active { transform: scale(0.985); }
    .login-submit .icon-orb {
      width: 32px; height: 32px; border-radius: 50%; background: rgba(4,16,25,0.15);
      display: inline-flex; align-items: center; justify-content: center;
    }
    .err { color: #fca5a5; background: rgba(239,68,68,0.11); border: 1px solid rgba(239,68,68,0.3); border-radius: 10px; padding: 9px 12px; font-size: 12px; margin-top: 12px; display: none; text-align: center; }
    .vault-promo {
      margin-top: 18px; padding: 12px 14px; border-radius: 13px;
      background: rgba(56,189,248,0.05); border: 1px solid rgba(56,189,248,0.18);
      display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 12px;
    }
    .vault-foot {
      margin-top: 16px; padding-top: 14px; border-top: 1px solid var(--hairline);
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      font-size: 11.5px; color: var(--dim);
    }
    .vault-foot a { color: #cbd5e1; text-decoration: none; font-weight: 600; }
    .vault-foot a:hover { color: var(--accent); }

    /* Section Headers */
    .sec { padding: 84px 0; }
    .sec-head { max-width: 680px; margin-bottom: 42px; }
    .sec-title { font-size: 34px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.15; color: #fff; margin-bottom: 12px; }
    .sec-sub { font-size: 15px; color: var(--muted); line-height: 1.6; }

    /* Interactive Product Simulator */
    .sim-tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }
    .sim-tab {
      padding: 9px 16px; border-radius: 999px; background: rgba(255,255,255,0.035);
      border: 1px solid var(--hairline); color: var(--muted); font-size: 12.5px; font-weight: 700;
      cursor: pointer; transition: all 0.3s var(--ease-spring);
    }
    .sim-tab:hover { color: #fff; border-color: var(--hairline-bright); }
    .sim-tab.active { background: rgba(56,189,248,0.14); border-color: var(--accent); color: #fff; }
    .window-bar {
      display: flex; justify-content: space-between; align-items: center; padding-bottom: 16px;
      margin-bottom: 20px; border-bottom: 1px solid var(--hairline);
    }
    .win-dots { display: flex; gap: 7px; }
    .win-dots i { width: 10px; height: 10px; border-radius: 50%; display: inline-block; background: rgba(255,255,255,0.14); }
    .sim-grid { display: grid; grid-template-columns: 280px 1fr; gap: 20px; }
    .sim-list { display: flex; flex-direction: column; gap: 8px; border-right: 1px solid var(--hairline); padding-right: 18px; }
    .sim-row {
      padding: 11px 12px; border-radius: 12px; background: rgba(255,255,255,0.02);
      border: 1px solid var(--hairline); font-size: 12px;
    }
    .sim-row.sel { background: rgba(56,189,248,0.09); border-color: rgba(56,189,248,0.35); }
    .badge-crit { display: inline-block; font-size: 10px; font-weight: 800; padding: 2px 7px; border-radius: 5px; background: rgba(239,68,68,0.16); color: #fca5a5; border: 1px solid rgba(239,68,68,0.38); }
    .badge-pass { display: inline-block; font-size: 10px; font-weight: 800; padding: 2px 7px; border-radius: 5px; background: rgba(16,185,129,0.15); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.35); }
    .badge-ai { display: inline-block; font-size: 10px; font-weight: 800; padding: 2px 7px; border-radius: 5px; background: rgba(168,85,247,0.16); color: #e9d5ff; border: 1px solid rgba(168,85,247,0.38); }

    /* Asymmetrical Bento Grid */
    .bento { display: grid; grid-template-columns: repeat(12, 1fr); gap: 18px; }
    .b-7 { grid-column: span 7; }
    .b-5 { grid-column: span 5; }
    .bento-card { height: 100%; display: flex; flex-direction: column; justify-content: space-between; gap: 18px; }
    .bento-icon {
      width: 40px; height: 40px; border-radius: 12px; display: inline-flex; align-items: center; justify-content: center;
      background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.28); color: var(--accent);
    }
    .bento-card h3 { font-size: 19px; font-weight: 800; letter-spacing: -0.02em; color: #fff; margin-bottom: 8px; }
    .bento-card p { font-size: 13.8px; color: var(--muted); line-height: 1.6; }

    /* Comparison & Plans */
    .comp-table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
    .comp-table th, .comp-table td { padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--hairline); }
    .comp-table th { font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }
    .comp-hl { color: #6ee7b7; font-weight: 700; }
    .plans-grid { display: grid; grid-template-columns: 1fr 1.12fr; gap: 22px; align-items: stretch; }
    .plan-list { list-style: none; display: flex; flex-direction: column; gap: 10px; margin: 20px 0 26px; font-size: 13.5px; color: #cbd5e1; }
    .plan-list li { display: flex; align-items: center; gap: 9px; }

    /* Scroll Reveal Interpolation */
    .reveal { opacity: 0; transform: translateY(22px); transition: opacity 0.75s var(--ease-spring), transform 0.75s var(--ease-spring); }
    .reveal.in { opacity: 1; transform: translateY(0); }

    /* Footer */
    .site-foot {
      padding: 36px 0 48px; border-top: 1px solid var(--hairline); font-size: 12.5px; color: var(--dim);
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px;
    }
    .site-foot a { color: var(--muted); text-decoration: none; }
    .site-foot a:hover { color: #fff; }

    @media (max-width: 980px) {
      .nav-links { display: none; }
      .hero-sec { padding: 36px 0 56px; }
      .hero-grid, .sim-grid, .plans-grid { grid-template-columns: 1fr; }
      .hero-title { font-size: 33px; }
      .metrics-bar { grid-template-columns: repeat(2, 1fr); }
      .b-7, .b-5 { grid-column: span 12; }
      .sim-list { border-right: none; border-bottom: 1px solid var(--hairline); padding-right: 0; padding-bottom: 14px; }
    }
  </style>
</head>
<body>
  <!-- Fluid Island Navigation -->
  <header class="nav-wrap">
    <nav class="nav-island">
      <a href="#topo" class="brand">
        <span class="brand-icon">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
        </span>
        <span>__BRAND_NAME__</span>
      </a>
      <div class="nav-links">
        <a href="#simulador">Simulador Ao Vivo</a>
        <a href="#arquitetura">Arquitetura</a>
        <a href="#comparativo">Comparativo</a>
        <a href="#planos">Implantação</a>
        <a href="/privacidade">LGPD</a>
      </div>
      <div class="nav-right">
        <span class="status-pill"><i class="pulse-dot"></i> OPERACIONAL</span>
        <a href="#acesso" onclick="document.getElementById('email').focus()" class="pill-btn pill-ghost pill-sm">
          <span>Acessar Caixa</span>
          <span class="icon-orb">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 17L17 7"/><path d="M7 7h10v10"/></svg>
          </span>
        </a>
      </div>
    </nav>
  </header>

  <div class="container" id="topo">
    <!-- HERO + EXECUTIVE LOGIN VAULT -->
    <section class="hero-sec">
      <div class="hero-grid">
        <div>
          <div class="eyebrow mono">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>
            DEFESA ATIVA DE E-MAIL • SOBERANIA DE DADOS
          </div>
          <h1 class="hero-title">
            O e-mail corporativo que <span class="grad">bloqueia fraudes</span> antes do clique.
          </h1>
          <p class="hero-lead">
            Substitua webmails vulneráveis e mensalidades caras por usuário. Gerencie múltiplos domínios e caixas compartilhadas com Escudo Anti-Phishing/BEC, Decodificador DMARC visual e Co-Piloto de IA no seu próprio servidor.
          </p>
          <div class="cta-row">
            <a href="#simulador" class="pill-btn pill-primary">
              <span>Testar Simulador Interativo</span>
              <span class="icon-orb">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></svg>
              </span>
            </a>
            <a href="#planos" class="pill-btn pill-ghost">
              <span>Implantar na Minha Empresa</span>
              <span class="icon-orb">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 17L17 7"/><path d="M7 7h10v10"/></svg>
              </span>
            </a>
          </div>
          <div class="metrics-bar">
            <div>
              <div class="metric-val mono">100/100</div>
              <div class="metric-lbl">Detecção Anti-BEC</div>
            </div>
            <div>
              <div class="metric-val mono">&lt; 40ms</div>
              <div class="metric-lbl">Triagem &amp; Busca</div>
            </div>
            <div>
              <div class="metric-val mono">Ilimitadas</div>
              <div class="metric-lbl">Contas &amp; Caixas</div>
            </div>
            <div>
              <div class="metric-val mono">Zero</div>
              <div class="metric-lbl">Rastreadores Externos</div>
            </div>
          </div>
        </div>

        <!-- Double-Bezel Login Vault -->
        <div class="bezel-outer" id="acesso">
          <form class="bezel-core" onsubmit="doLogin(event)">
            <div class="vault-head">
              <div>
                <div class="vault-title">Acesso Corporativo</div>
                <div class="vault-sub">Entre na sua caixa __BRAND_NAME__</div>
              </div>
              <span class="enc-tag mono">TLS 1.3 • SCRYPT</span>
            </div>

            <label class="field-lbl" for="email">E-mail corporativo</label>
            <div class="inp-shell">
              <span class="inp-icon">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
              </span>
              <input type="email" id="email" required autocomplete="username" placeholder="voce@suaempresa.com">
            </div>

            <label class="field-lbl" for="password">Senha de acesso</label>
            <div class="inp-shell">
              <span class="inp-icon">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
              </span>
              <input type="password" id="password" required autocomplete="current-password" placeholder="••••••••••••">
              <button type="button" class="eye-btn" onclick="togglePass()" title="Mostrar/ocultar senha">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>
              </button>
            </div>

            <button type="submit" class="login-submit" id="loginBtn">
              <span>Entrar na Caixa</span>
              <span class="icon-orb">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
              </span>
            </button>

            <div id="errBox" class="err"></div>

            <div class="vault-promo">
              <span style="color:#cbd5e1;">Quer o <b>__BRAND_NAME__</b> no domínio da sua empresa?</span>
              <a href="#planos" style="color:var(--accent);font-weight:700;text-decoration:none;white-space:nowrap;">Ver Planos →</a>
            </div>

            <div class="vault-foot">
              <a href="/privacidade">Política de Privacidade (LGPD)</a>
              <span>DPO: <a href="mailto:dpo@sentineldns.net">dpo@sentineldns.net</a></span>
            </div>
          </form>
        </div>
      </div>
    </section>

    <!-- INTERACTIVE LIVE PRODUCT SIMULATOR -->
    <section class="sec reveal" id="simulador">
      <div class="sec-head">
        <div class="eyebrow mono">INSPEÇÃO INTERATIVA</div>
        <h2 class="sec-title">Veja por dentro como o __BRAND_NAME__ opera.</h2>
        <p class="sec-sub">Clique nos módulos abaixo para simular a defesa contra boletos/domínios falsos, a leitura automática de relatórios DMARC e o Co-Piloto de IA.</p>
      </div>

      <div class="sim-tabs">
        <button type="button" class="sim-tab active" onclick="setSimTab('bec', this)">01 / Escudo Anti-Phishing &amp; BEC</button>
        <button type="button" class="sim-tab" onclick="setSimTab('dmarc', this)">02 / Decodificador DMARC Visual</button>
        <button type="button" class="sim-tab" onclick="setSimTab('ai', this)">03 / Co-Piloto IA &amp; API Transacional</button>
      </div>

      <div class="bezel-outer">
        <div class="bezel-core" style="padding:22px;">
          <div class="window-bar">
            <div class="win-dots"><i></i><i></i><i></i></div>
            <div class="mono" style="font-size:11.5px;color:var(--muted);">mail.sentineldns.net — Sandbox Isolado &amp; Análise Heurística</div>
            <span class="badge-pass mono">SANDBOX ATIVO</span>
          </div>
          <div id="simViewport"></div>
        </div>
      </div>
    </section>

    <!-- ASYMMETRICAL BENTO ARCHITECTURE -->
    <section class="sec reveal" id="arquitetura">
      <div class="sec-head">
        <div class="eyebrow mono">ENGENHARIA EXECUTIVA</div>
        <h2 class="sec-title">Desenhado para velocidade, clareza e controle.</h2>
        <p class="sec-sub">Tudo o que equipes de tecnologia, atendimento, jurídico e diretoria precisam — sem plugins externos ou licenças por caixa.</p>
      </div>

      <div class="bento">
        <div class="bezel-outer b-7">
          <div class="bezel-core bento-card">
            <div>
              <div class="bento-icon" style="margin-bottom:16px;">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
              </div>
              <h3>Caixas Compartilhadas &amp; Equipes Ilimitadas</h3>
              <p>Gerencie <code>contato@</code>, <code>financeiro@</code>, <code>suporte@</code> e <code>privacidade@</code> de vários domínios em uma única tela, delegando permissões para cada membro sem pagar por assento adicional.</p>
            </div>
            <div class="mono" style="font-size:11.5px;color:#6ee7b7;">✓ Multi-domínio nativo • ✓ Assinaturas HTML por caixa • ✓ Agenda inteligente</div>
          </div>
        </div>

        <div class="bezel-outer b-5">
          <div class="bezel-core bento-card">
            <div>
              <div class="bento-icon" style="margin-bottom:16px;">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
              </div>
              <h3>Diagnóstico DNS ao Vivo</h3>
              <p>Valide registros MX, SPF, DKIM e DMARC de todos os seus domínios em 1 clique via DNS-over-HTTPS integrado ao painel.</p>
            </div>
            <div class="mono" style="font-size:11.5px;color:var(--accent);">Score 100/100 • Cloudflare DoH</div>
          </div>
        </div>

        <div class="bezel-outer b-5">
          <div class="bezel-core bento-card">
            <div>
              <div class="bento-icon" style="margin-bottom:16px;">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
              </div>
              <h3>Regras Automáticas &amp; Snooze</h3>
              <p>Adie e-mails para retornarem no topo da Entrada no momento certo e crie regras automáticas para etiquetar e arquivar relatórios.</p>
            </div>
            <div class="mono" style="font-size:11.5px;color:#e9d5ff;">Inbox Zero automatizado</div>
          </div>
        </div>

        <div class="bezel-outer b-7">
          <div class="bezel-core bento-card">
            <div>
              <div class="bento-icon" style="margin-bottom:16px;">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/></svg>
              </div>
              <h3>Fluxo Superhuman (`Ctrl+K`) + App PWA Instalável</h3>
              <p>Navegue por toda a caixa sem tocar no mouse com paleta de comandos Spotlight, atalhos rápidos (`c`, `j/k`, `r`, `e`), tema de leitura Claro/Escuro e instalação nativa no Desktop, Android e iOS.</p>
            </div>
            <div class="mono" style="font-size:11.5px;color:var(--muted);">⌘K Command Palette • Notificações Push Nativas</div>
          </div>
        </div>
      </div>
    </section>

    <!-- COMPARISON TABLE -->
    <section class="sec reveal" id="comparativo">
      <div class="sec-head">
        <div class="eyebrow mono">COMPARATIVO DE MERCADO</div>
        <h2 class="sec-title">Mais proteção por uma fração do custo.</h2>
      </div>
      <div class="bezel-outer">
        <div class="bezel-core" style="padding:12px 22px;overflow-x:auto;">
          <table class="comp-table">
            <thead>
              <tr>
                <th>Recurso</th>
                <th>Webmail Comum (cPanel)</th>
                <th>SaaS por Usuário (US$ 6–12/mês)</th>
                <th style="color:var(--accent);">__BRAND_NAME__</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Custo por nova caixa / colaborador</td>
                <td>Limitado pela hospedagem</td>
                <td>Cobra por cada conta criada</td>
                <td class="comp-hl">R$ 0 por conta adicional (Ilimitado)</td>
              </tr>
              <tr>
                <td>Escudo Anti-Phishing &amp; Domínio Sósia (BEC)</td>
                <td>Ausente</td>
                <td>Apenas nos planos Enterprise caros</td>
                <td class="comp-hl">Nativo em tempo real (Score 0–100)</td>
              </tr>
              <tr>
                <td>Decodificador Visual de Relatórios DMARC</td>
                <td>Apenas arquivo ZIP bruto</td>
                <td>Exige ferramenta externa paga</td>
                <td class="comp-hl">Tabela SPF/DKIM integrada na leitura</td>
              </tr>
              <tr>
                <td>Co-Piloto de IA (Resumo &amp; Resposta)</td>
                <td>Ausente</td>
                <td>Add-on pago por usuário</td>
                <td class="comp-hl">Integrado com motores gratuitos (Multi-LLM)</td>
              </tr>
              <tr>
                <td>API REST Transacional (`/api/v1/send`)</td>
                <td>Apenas SMTP legado</td>
                <td>Separado</td>
                <td class="comp-hl">Inclusa com chaves Bearer SHA-256</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- COMMERCIAL PLANS / DEPLOYMENT -->
    <section class="sec reveal" id="planos">
      <div class="sec-head">
        <div class="eyebrow mono">LICENCIAMENTO &amp; IMPLANTAÇÃO</div>
        <h2 class="sec-title">Escolha como levar para o seu domínio.</h2>
        <p class="sec-sub">Código aberto auditável para equipes técnicas ou implantação corporativa completa chave-na-mão com sua marca.</p>
      </div>

      <div class="plans-grid">
        <div class="bezel-outer">
          <div class="bezel-core" style="height:100%;display:flex;flex-direction:column;justify-content:space-between;">
            <div>
              <div class="mono" style="font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:0.12em;margin-bottom:8px;">OPEN-SOURCE MIT</div>
              <h3 style="font-size:24px;font-weight:800;margin-bottom:6px;">Self-Hosted Community</h3>
              <p style="font-size:13.5px;color:var(--muted);">Ideal para desenvolvedores e times DevOps que desejam hospedar por conta própria.</p>
              <ul class="plan-list">
                <li>✓ Código-fonte completo sob licença MIT</li>
                <li>✓ Banco SQLite WAL ultraleve (zero dependências pesadas)</li>
                <li>✓ Compatível com Cloudflare Email Routing &amp; Resend</li>
                <li>✓ Escudo Anti-Phishing, Leitor DMARC e Co-Piloto IA</li>
              </ul>
            </div>
            <a href="https://github.com/devairfernandes/SentinelMail" target="_blank" rel="noopener" class="pill-btn pill-ghost" style="width:100%;">
              <span>Acessar Repositório Oficial</span>
              <span class="icon-orb">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 17L17 7"/><path d="M7 7h10v10"/></svg>
              </span>
            </a>
          </div>
        </div>

        <div class="bezel-outer" style="border-color:rgba(56,189,248,0.38);background:rgba(56,189,248,0.05);">
          <div class="bezel-core" style="height:100%;display:flex;flex-direction:column;justify-content:space-between;">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <span class="mono" style="font-size:11px;color:var(--accent);text-transform:uppercase;letter-spacing:0.12em;font-weight:700;">CORPORATIVO &amp; WHITE-LABEL</span>
                <span class="badge-pass">RECOMENDADO</span>
              </div>
              <h3 style="font-size:24px;font-weight:800;margin-bottom:6px;">Implantação Gerenciada</h3>
              <p style="font-size:13.5px;color:var(--muted);">Entregamos o webmail rodando no domínio da sua empresa com entregabilidade e segurança nota A.</p>
              <ul class="plan-list">
                <li>✓ Personalização completa com Nome, Logo e Cores da sua marca</li>
                <li>✓ Blindagem DNS completa (SPF, DKIM, DMARC, TLS, CSP e LGPD)</li>
                <li>✓ Domínios, caixas compartilhadas e membros da equipe ilimitados</li>
                <li>✓ Integração pronta de envio transacional para seu ERP / Site</li>
                <li>✓ Migração assistida + suporte técnico direto</li>
              </ul>
            </div>
            <a href="mailto:contato@sentineldns.net?subject=Implantacao%20Corporativa%20SentinelMail" class="pill-btn pill-primary" style="width:100%;">
              <span>Solicitar Implantação Corporativa</span>
              <span class="icon-orb">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M7 17L17 7"/><path d="M7 7h10v10"/></svg>
              </span>
            </a>
          </div>
        </div>
      </div>
    </section>

    <footer class="site-foot">
      <div>© 2026 <strong>__BRAND_NAME__</strong> • Segurança de E-mail &amp; Soberania Digital</div>
      <div style="display:flex;gap:18px;flex-wrap:wrap;">
        <a href="/privacidade">Política de Privacidade (LGPD)</a>
        <a href="mailto:dpo@sentineldns.net">DPO: dpo@sentineldns.net</a>
        <a href="/.well-known/security.txt">RFC 9116 security.txt</a>
      </div>
    </footer>
  </div>

  <!-- Cookie Consent Island -->
  <div id="cookieBanner" style="display:none;position:fixed;bottom:18px;left:18px;right:18px;max-width:580px;margin:auto;background:rgba(10,14,23,0.92);backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,0.15);border-radius:999px;padding:10px 12px 10px 20px;font-size:12px;color:#cbd5e1;box-shadow:0 20px 50px rgba(0,0,0,0.7);z-index:99;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
    <span>Utilizamos apenas cookie essencial <code>HttpOnly</code> de sessão. <a href="/privacidade" style="color:var(--accent);font-weight:700;">Privacidade (LGPD)</a></span>
    <button type="button" onclick="acceptCookies()" style="background:var(--accent);color:#041019;border:none;border-radius:999px;padding:7px 15px;font-size:12px;font-weight:800;cursor:pointer;">Aceitar Essenciais</button>
  </div>

  <script>
    if (!localStorage.getItem('sm_cookie_consent')) {
      document.getElementById('cookieBanner').style.display = 'flex';
    }
    function acceptCookies() {
      localStorage.setItem('sm_cookie_consent', 'essential');
      document.getElementById('cookieBanner').style.display = 'none';
    }
    function togglePass() {
      const inp = document.getElementById('password');
      inp.type = inp.type === 'password' ? 'text' : 'password';
    }

    const SIM_VIEWS = {
      bec: `
        <div class="sim-grid">
          <div class="sim-list">
            <div class="sim-row sel">
              <div style="display:flex;justify-content:space-between;margin-bottom:4px;"><strong style="color:#fff;">Financeiro Portal</strong><span class="badge-crit">SCORE 100</span></div>
              <div style="color:#fca5a5;font-weight:600;">Remessa &amp; Boleto Vencido</div>
              <div style="color:var(--dim);font-size:11px;margin-top:2px;">noreply@suaempresa.services</div>
            </div>
            <div class="sim-row">
              <div style="display:flex;justify-content:space-between;margin-bottom:4px;"><strong style="color:#cbd5e1;">Google DMARC</strong><span class="badge-pass">DMARC</span></div>
              <div style="color:var(--muted);">Report domain: suaempresa.com</div>
            </div>
            <div class="sim-row">
              <div style="display:flex;justify-content:space-between;margin-bottom:4px;"><strong style="color:#cbd5e1;">Cliente Enterprise</strong><span class="badge-ai">IA</span></div>
              <div style="color:var(--muted);">Renovação contratual 2027</div>
            </div>
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;">
            <div style="padding:14px 16px;border-radius:14px;background:rgba(239,68,68,0.1);border:1px solid rgba(239,68,68,0.38);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
              <div>
                <div style="color:#fecaca;font-weight:800;font-size:13.5px;margin-bottom:5px;">Alerta Crítico Anti-Phishing / BEC (Score 100/100)</div>
                <div style="color:#fca5a5;font-size:12px;line-height:1.55;">
                  • Domínio externo (<code>suaempresa.services</code>) tentando imitar sua marca oficial.<br>
                  • Endereço <code>Reply-To</code> diverge do remetente envelope.<br>
                  • Assunto típico de fraude financeira (remessa / fatura urgente).
                </div>
              </div>
              <span style="padding:8px 14px;border-radius:999px;background:rgba(239,68,68,0.22);border:1px solid rgba(239,68,68,0.5);color:#fff;font-size:12px;font-weight:700;">Bloquear Remetente + Spam</span>
            </div>
            <div style="padding:16px;border-radius:14px;background:#060911;border:1px solid var(--hairline);color:var(--muted);font-size:13px;line-height:1.6;">
              Scripts externos, pixels rastreadores e formulários maliciosos permanecem bloqueados dentro do <code>&lt;iframe sandbox=""&gt;</code> isolado enquanto sua equipe bloqueia o golpista em 1 clique.
            </div>
          </div>
        </div>
      `,
      dmarc: `
        <div style="padding:16px;border-radius:14px;background:rgba(16,185,129,0.06);border:1px solid rgba(16,185,129,0.28);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px;">
            <div>
              <strong style="color:#6ee7b7;font-size:14px;">Relatório DMARC Decodificado Automaticamente • Google / Outlook</strong>
              <div style="font-size:12px;color:var(--muted);margin-top:2px;">Anexo <code>google.com!suaempresa.com.xml.gz</code> convertido em tabela executiva</div>
            </div>
            <span class="badge-pass" style="font-size:12px;padding:5px 11px;">100% AUTENTICADO (SPF + DKIM)</span>
          </div>
          <table class="comp-table" style="font-size:12.5px;">
            <thead><tr><th>IP de Envio</th><th>Volume</th><th>DKIM</th><th>SPF</th><th>Disposição</th></tr></thead>
            <tbody>
              <tr><td class="mono">23.249.215.55</td><td>142</td><td class="comp-hl">PASS</td><td class="comp-hl">PASS</td><td>none (entregue)</td></tr>
              <tr><td class="mono">23.249.215.52</td><td>89</td><td class="comp-hl">PASS</td><td class="comp-hl">PASS</td><td>none (entregue)</td></tr>
            </tbody>
          </table>
        </div>
      `,
      ai: `
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
          <div style="padding:16px;border-radius:14px;background:rgba(168,85,247,0.08);border:1px solid rgba(168,85,247,0.3);">
            <div style="display:flex;justify-content:space-between;margin-bottom:8px;font-size:11.5px;color:#d8b4fe;">
              <strong>Resumo Executivo Co-Piloto IA</strong><span class="mono">Llama-3.3-70B</span>
            </div>
            <div style="font-size:12.8px;color:#f3e8ff;line-height:1.6;">
              • Cliente aprovou o escopo comercial de 45 licenças.<br>
              • Solicita envio do contrato assinado até quinta-feira.<br>
              • <b>Ação sugerida:</b> Gerar resposta cordial confirmando o cronograma.
            </div>
          </div>
          <div style="padding:16px;border-radius:14px;background:#060911;border:1px solid var(--hairline);overflow-x:auto;">
            <div class="mono" style="font-size:11px;color:var(--accent);margin-bottom:6px;">POST /api/v1/send • API Transacional Inclusa</div>
            <pre class="mono" style="font-size:11.5px;color:#cbd5e1;line-height:1.55;">curl -X POST https://mail.suaempresa.com/api/v1/send \\
  -H "Authorization: Bearer ep_live_token" \\
  -d '{"to":"cliente@empresa.com","subject":"Pedido #904","html":"&lt;p&gt;Confirmado!&lt;/p&gt;"}'</pre>
          </div>
        </div>
      `
    };

    function setSimTab(key, btn) {
      document.querySelectorAll('.sim-tab').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      document.getElementById('simViewport').innerHTML = SIM_VIEWS[key] || SIM_VIEWS.bec;
    }
    setSimTab('bec');

    const io = new IntersectionObserver((entries) => {
      entries.forEach(ent => { if (ent.isIntersecting) { ent.target.classList.add('in'); io.unobserve(ent.target); } });
    }, {threshold: 0.12});
    document.querySelectorAll('.reveal').forEach(el => io.observe(el));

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
  <meta name="theme-color" content="#060910">
  <link rel="manifest" href="/manifest.json">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <title>__BRAND_NAME__ • Workspace</title>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      color-scheme: dark;
      --bg: #060910;
      --sidebar: #080c15;
      --list: #0a0f1b;
      --surface: #0f1626;
      --surface-elev: #131c30;
      --border: rgba(255, 255, 255, 0.07);
      --border-strong: rgba(255, 255, 255, 0.13);
      --accent: __BRAND_COLOR__;
      --emerald: #10b981;
      --amber: #f59e0b;
      --danger: #ef4444;
      --violet: #a855f7;
      --text: #f1f5f9;
      --head-text: #ffffff;
      --muted: #94a3b8;
      --dim: #64748b;
      --sb-w: 264px;
      --list-w: 390px;
      --ease: cubic-bezier(0.32, 0.72, 0, 1);
      --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    }
    html[data-theme="light"] {
      color-scheme: light;
      --bg: #f4f7fb;
      --sidebar: #eef2f8;
      --list: #ffffff;
      --surface: #ffffff;
      --surface-elev: #f8fafc;
      --border: rgba(15, 23, 42, 0.085);
      --border-strong: rgba(15, 23, 42, 0.16);
      --text: #0f172a;
      --head-text: #0f172a;
      --muted: #475569;
      --dim: #64748b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }
    html, body { height: 100%; background: var(--bg); color: var(--text); overflow: hidden; -webkit-font-smoothing: antialiased; }
    .mono { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; }

    /* Ultra-Slim Dark Scrollbars (eliminates bright Windows scrollbar) */
    * { scrollbar-width: thin; scrollbar-color: rgba(255,255,255,0.12) transparent; }
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.11); border-radius: 999px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.22); }

    /* Custom Dark Checkboxes */
    .chk {
      appearance: none; -webkit-appearance: none; width: 15px; height: 15px; border-radius: 4.5px;
      background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.2);
      cursor: pointer; position: relative; display: inline-flex; align-items: center; justify-content: center;
      flex-shrink: 0; transition: all 0.15s var(--ease);
    }
    .chk:hover { border-color: var(--accent); }
    .chk:checked { background: var(--accent); border-color: var(--accent); }
    .chk:checked::after {
      content: ""; width: 8px; height: 4.5px; border-left: 2px solid #041019; border-bottom: 2px solid #041019;
      transform: rotate(-45deg) translateY(-0.5px);
    }

    /* App Shell */
    .shell { display: grid; grid-template-columns: var(--sb-w) var(--list-w) 1fr; height: 100vh; width: 100vw; transition: grid-template-columns 0.18s var(--ease-out); }
    .shell.resizing { transition: none; user-select: none; }
    .shell.sb-collapsed { --sb-w: 64px; }
    .shell.sb-collapsed .brand-title #brandTitleText,
    .shell.sb-collapsed #cmdTopBtn,
    .shell.sb-collapsed #mailboxQuickSelect,
    .shell.sb-collapsed #syncBtn,
    .shell.sb-collapsed #notifBtn,
    .shell.sb-collapsed .compose-lbl,
    .shell.sb-collapsed .section-lbl,
    .shell.sb-collapsed .nav-txt,
    .shell.sb-collapsed .nav-item > span:last-child:not(.nav-item-left),
    .shell.sb-collapsed .sb-extra-sec,
    .shell.sb-collapsed #userInfoBox,
    .shell.sb-collapsed .sb-foot-extra { display: none !important; }
    .shell.sb-collapsed .sb-top { padding: 12px 8px; align-items: center; }
    .shell.sb-collapsed .brand-bar { flex-direction: column; gap: 6px; }
    .shell.sb-collapsed .sb-compose-grid { display: flex !important; width: 100%; justify-content: center; }
    .shell.sb-collapsed .sb-compose-grid .btn-primary { width: 42px; height: 38px; padding: 0; }
    .shell.sb-collapsed .nav-item { justify-content: center; padding: 9px 0; }
    .shell.sb-collapsed .nav-item-left { gap: 0; justify-content: center; }
    .shell.sb-collapsed .sb-foot { flex-direction: column; padding: 8px 6px; gap: 6px; }

    /* 3-Zone Sidebar (Pinned Top + Scrollable Middle + Pinned Bottom) */
    .sidebar {
      background: var(--sidebar); border-right: 1px solid var(--border);
      display: flex; flex-direction: column; height: 100vh; z-index: 40;
    }
    .sb-top { padding: 14px 13px 11px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 10px; }
    .sb-scroll { flex: 1; overflow-y: auto; padding: 12px 10px; display: flex; flex-direction: column; gap: 15px; }
    .sb-foot { padding: 10px 12px; border-top: 1px solid var(--border); background: rgba(5,8,15,0.6); display: flex; align-items: center; gap: 6px; }

    .brand-bar { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .brand-title { font-size: 14.5px; font-weight: 800; letter-spacing: -0.02em; display: flex; align-items: center; gap: 9px; color: #fff; }
    .brand-mark {
      width: 28px; height: 28px; border-radius: 8px; display: inline-flex; align-items: center; justify-content: center;
      background: linear-gradient(145deg, rgba(56,189,248,0.2), rgba(16,185,129,0.08));
      border: 1px solid rgba(56,189,248,0.35); color: var(--accent); flex-shrink: 0;
    }
    .kbd-hint {
      font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--muted);
      background: rgba(255,255,255,0.045); border: 1px solid var(--border); border-radius: 5px; padding: 2px 6px;
    }

    /* Active Mailbox Switcher Select */
    .mbox-switcher {
      width: 100%; background: rgba(255,255,255,0.03); border: 1px solid var(--border-strong);
      color: #e2e8f0; border-radius: 9px; padding: 7px 10px; font-size: 12px; font-weight: 600;
      outline: none; cursor: pointer; transition: border-color 0.15s;
    }
    .mbox-switcher:hover, .mbox-switcher:focus { border-color: var(--accent); }

    /* Buttons */
    .btn {
      border: 1px solid transparent; border-radius: 8.5px; padding: 7.5px 12px; font-size: 12.5px; font-weight: 600;
      cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 6.5px;
      text-decoration: none; color: var(--text);
      transition: background-color 0.15s var(--ease-out), border-color 0.15s var(--ease-out), color 0.15s var(--ease-out), transform 0.12s var(--ease-out), opacity 0.15s var(--ease-out);
      white-space: nowrap;
    }
    .btn:active:not(:disabled) { transform: scale(0.97); }
    .btn svg { width: 14.5px; height: 14.5px; flex-shrink: 0; }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary {
      background: var(--accent); color: #041019; font-weight: 700;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.35), 0 6px 18px rgba(56,189,248,0.18);
    }
    .btn-primary:hover { opacity: 0.93; transform: translateY(-0.5px); }
    .btn-ghost { background: rgba(255,255,255,0.03); border-color: var(--border); color: #cbd5e1; padding: 6.5px 10px; font-size: 12px; }
    .btn-ghost:hover { background: rgba(255,255,255,0.07); border-color: var(--border-strong); color: #fff; }
    .btn-icon { padding: 7.5px 9px; }
    .btn-ai { background: rgba(168,85,247,0.11); border-color: rgba(168,85,247,0.32); color: #e9d5ff; padding: 6.5px 10px; font-size: 12px; }
    .btn-ai:hover { background: rgba(168,85,247,0.2); }
    .btn-danger { background: rgba(239,68,68,0.11); border-color: rgba(239,68,68,0.32); color: #fca5a5; padding: 6.5px 10px; font-size: 12px; }
    .btn-danger:hover { background: rgba(239,68,68,0.2); }

    /* Navigation Items */
    .section-lbl {
      font-size: 10px; text-transform: uppercase; color: var(--dim); font-weight: 700;
      letter-spacing: 0.08em; padding: 0 8px; margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center;
    }
    .nav-item {
      width: 100%; text-align: left; background: transparent; border: 1px solid transparent; color: var(--muted);
      padding: 6.5px 9px; border-radius: 8px; cursor: pointer; font-size: 12.5px; font-weight: 500;
      display: flex; justify-content: space-between; align-items: center; gap: 8px; transition: all 0.14s var(--ease);
    }
    .nav-item-left { display: inline-flex; align-items: center; gap: 8.5px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .nav-item svg { width: 15px; height: 15px; opacity: 0.78; flex-shrink: 0; }
    .nav-item:hover { background: rgba(255,255,255,0.038); color: #e2e8f0; }
    .nav-item.active {
      background: rgba(56,189,248,0.11); border-color: rgba(56,189,248,0.25); color: #fff; font-weight: 600;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);
    }
    .nav-item.active svg { color: var(--accent); opacity: 1; }
    .badge { background: var(--accent); color: #041019; font-size: 10.5px; font-weight: 800; padding: 1px 6.5px; border-radius: 999px; }
    .badge-muted { background: rgba(255,255,255,0.065); color: var(--muted); font-size: 10.5px; font-weight: 600; padding: 1px 6px; border-radius: 999px; }
    .lbl-dot { width: 7.5px; height: 7.5px; border-radius: 50%; display: inline-block; flex-shrink: 0; box-shadow: 0 0 8px currentColor; }

    /* List Pane */
    .list-pane {
      background: var(--list); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-width: 0; height: 100vh;
    }
    .list-top { padding: 12px 13px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 9px; background: rgba(8,12,21,0.55); }
    .search-row { display: flex; gap: 6px; align-items: center; }
    .mobile-menu-btn { display: none; }
    .search-wrap {
      flex: 1; display: flex; align-items: center; background: #05080f; border: 1px solid var(--border);
      border-radius: 8.5px; padding: 0 10px; gap: 7px; transition: border-color 0.18s;
    }
    .search-wrap svg { width: 14px; height: 14px; color: var(--dim); flex-shrink: 0; }
    .search-wrap:focus-within { border-color: var(--accent); box-shadow: 0 0 0 2px rgba(56,189,248,0.12); }
    .search-wrap input {
      flex: 1; background: transparent; border: none; padding: 8px 0; color: #fff; font-size: 12.5px; outline: none; min-width: 0;
    }
    .list-subbar { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 12px; color: var(--muted); }
    .seg-pills { display: inline-flex; background: #05080f; border: 1px solid var(--border); border-radius: 7px; padding: 2px; gap: 2px; }
    .seg-pill {
      background: transparent; border: none; color: var(--dim); font-size: 11px; font-weight: 600;
      padding: 3px 8px; border-radius: 5px; cursor: pointer; transition: all 0.15s;
    }
    .seg-pill.active { background: rgba(255,255,255,0.09); color: #fff; }

    .bulk-bar {
      padding: 8px 12px; background: rgba(56,189,248,0.09); border-bottom: 1px solid rgba(56,189,248,0.25);
      display: none; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; font-size: 11.5px;
    }
    .bulk-bar.open { display: flex; }

    .email-list { flex: 1; overflow-y: auto; }
    .email-row {
      padding: 11.5px 13px; border-bottom: 1px solid var(--border); cursor: pointer;
      display: grid; grid-template-columns: 18px 34px 1fr; gap: 10px; align-items: flex-start;
      transition: background 0.12s; position: relative;
    }
    .email-row:hover { background: rgba(255,255,255,0.025); }
    .email-row.active { background: rgba(56,189,248,0.085); box-shadow: inset 2.5px 0 0 var(--accent); }
    .email-row.unread { background: rgba(255,255,255,0.016); }
    .email-row.unread .email-peer-name, .email-row.unread .email-subj-text { font-weight: 700; color: #fff; }
    .avatar {
      width: 34px; height: 34px; border-radius: 9px; font-size: 11.5px; font-weight: 700;
      display: flex; align-items: center; justify-content: center; color: #fff; flex-shrink: 0; user-select: none;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.22);
    }
    .email-main { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
    .email-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 12px; }
    .email-peer-name { color: #cbd5e1; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: flex; align-items: center; gap: 6px; }
    .unread-dot { width: 6.5px; height: 6.5px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 8px var(--accent); flex-shrink: 0; }
    .thread-pill { font-size: 10px; padding: 0 5px; border-radius: 4px; background: rgba(255,255,255,0.08); color: #cbd5e1; font-weight: 700; }
    .email-subj-row { display: flex; align-items: center; gap: 5px; min-width: 0; }
    .email-subj-text { font-size: 12.6px; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .email-snip { font-size: 11.5px; color: var(--dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .pill { font-size: 10px; font-weight: 700; padding: 1.5px 6px; border-radius: 4.5px; white-space: nowrap; flex-shrink: 0; }
    .pill-dmarc { background: rgba(16,185,129,0.13); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.28); }
    .pill-crit { background: rgba(239,68,68,0.15); color: #fca5a5; border: 1px solid rgba(239,68,68,0.35); }
    .pill-warn { background: rgba(245,158,11,0.14); color: #fcd34d; border: 1px solid rgba(245,158,11,0.32); }
    .star-btn { background: none; border: none; cursor: pointer; color: #475569; padding: 0 2px; display: inline-flex; align-items: center; }
    .star-btn svg { width: 13.5px; height: 13.5px; }
    .star-btn.on { color: #facc15; }
    .star-btn.on svg { fill: #facc15; }
    .row-hover-acts {
      display: none; align-items: center; gap: 3px; position: absolute; right: 10px; top: 8px;
      background: rgba(12, 18, 32, 0.94); border: 1px solid var(--border-strong);
      border-radius: 8px; padding: 2px 4px; box-shadow: 0 6px 18px rgba(0,0,0,0.45);
    }
    .email-row:hover .row-hover-acts { display: inline-flex; }
    .row-act-btn {
      background: transparent; border: none; color: var(--muted); cursor: pointer;
      width: 24px; height: 24px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center;
      transition: background 0.12s, color 0.12s;
    }
    .row-act-btn:hover { background: rgba(255,255,255,0.08); color: #fff; }
    .row-act-btn.danger:hover { background: rgba(239,68,68,0.16); color: #fca5a5; }
    .row-act-btn svg { width: 13px; height: 13px; }
    .more-wrap { position: relative; display: inline-flex; }
    .more-menu {
      position: absolute; top: calc(100% + 6px); left: 0; min-width: 210px; z-index: 60;
      background: #0c1220; border: 1px solid var(--border-strong); border-radius: 11px;
      padding: 6px; display: none; flex-direction: column; gap: 3px;
      box-shadow: 0 18px 42px rgba(0,0,0,0.68);
    }
    .more-menu.open { display: flex; }
    .more-item {
      width: 100%; text-align: left; background: transparent; border: none; color: var(--text);
      padding: 7px 10px; border-radius: 7px; font-size: 12px; font-weight: 500; cursor: pointer;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
    }
    .more-item:hover { background: rgba(255,255,255,0.06); }
    .more-item.danger { color: #fca5a5; }
    .compose-dock-bg {
      position: fixed; inset: 0; pointer-events: none; display: none;
      align-items: flex-end; justify-content: flex-end; padding: 0 22px; z-index: 1000;
    }
    .compose-dock-bg.open { display: flex; }
    .compose-dock-bg .modal {
      pointer-events: auto; width: 100%; max-width: 650px; border-radius: 14px 14px 0 0;
      border-bottom: none; max-height: 86vh; box-shadow: 0 -8px 48px rgba(0,0,0,0.72);
    }
    .compose-dock-bg.minimized .modal { max-height: none; overflow: hidden; padding: 11px 16px; width: 360px; }
    .compose-dock-bg.minimized .compose-body-hide { display: none !important; }

    /* Read / Workspace Right Pane */
    .read-pane {
      display: flex; flex-direction: column; min-width: 0; height: 100vh; overflow-y: auto;
      background:
        radial-gradient(ellipse 60% 45% at 75% 8%, rgba(56,189,248,0.06), transparent 65%),
        var(--bg);
    }

    /* Executive Command Overview (Replaces empty black void) */
    .overview-wrap { max-width: 840px; width: 100%; margin: auto; padding: 36px 32px; display: flex; flex-direction: column; gap: 22px; }
    .ov-bezel {
      padding: 5px; border-radius: 20px; background: rgba(255,255,255,0.022); border: 1px solid var(--border);
    }
    .ov-core {
      border-radius: 15px; background: #0a0f1b; border: 1px solid rgba(255,255,255,0.055);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.09); padding: 20px 22px;
    }
    .ov-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
    .ov-stat-card {
      padding: 15px 16px; border-radius: 14px; background: #0a0f1b; border: 1px solid var(--border);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.07); display: flex; flex-direction: column; gap: 5px;
    }
    .ov-stat-val { font-size: 22px; font-weight: 800; color: #fff; letter-spacing: -0.02em; }
    .ov-stat-lbl { font-size: 11.5px; color: var(--muted); font-weight: 600; }
    .ov-actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; }
    .ov-act {
      text-align: left; padding: 15px 16px; border-radius: 13px; background: rgba(15,22,38,0.65);
      border: 1px solid var(--border); cursor: pointer; color: var(--text);
      display: flex; flex-direction: column; gap: 7px; transition: all 0.2s var(--ease);
    }
    .ov-act:hover { background: rgba(56,189,248,0.08); border-color: rgba(56,189,248,0.32); transform: translateY(-1.5px); }
    .ov-act-icon {
      width: 32px; height: 32px; border-radius: 8.5px; display: inline-flex; align-items: center; justify-content: center;
      background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); color: var(--accent);
    }
    .ov-act-icon svg { width: 16px; height: 16px; }
    .ov-act strong { font-size: 13px; color: #f8fafc; }
    .ov-act span { font-size: 11.5px; color: var(--dim); line-height: 1.4; }

    /* Reading View */
    .read-head {
      padding: 16px 24px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 12px; background: rgba(10,15,27,0.85);
    }
    .read-actions { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
    .sec-banner {
      margin: 12px 22px 0; padding: 13px 16px; border-radius: 12px; font-size: 12.5px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }
    .sec-banner.critical { background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.38); color: #fecaca; }
    .sec-banner.warning { background: rgba(245,158,11,0.09); border: 1px solid rgba(245,158,11,0.35); color: #fde68a; }
    .dmarc-card {
      margin: 12px 22px 0; padding: 15px 18px; border-radius: 12px; background: rgba(16,185,129,0.055);
      border: 1px solid rgba(16,185,129,0.26); font-size: 12.5px;
    }
    .dmarc-table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 12px; }
    .dmarc-table th, .dmarc-table td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }
    .dmarc-table th { color: var(--muted); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.05em; }
    .ai-card {
      margin: 12px 22px 0; padding: 14px 17px; border-radius: 12px; background: rgba(168,85,247,0.085);
      border: 1px solid rgba(168,85,247,0.3); font-size: 12.8px; line-height: 1.58; color: #f3e8ff;
    }
    .att-bar { padding: 12px 22px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 10px; background: rgba(10,15,27,0.45); }
    .att-bar-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 11.5px; color: var(--muted); }
    .att-grid { display: flex; gap: 10px; flex-wrap: wrap; }
    .att-card {
      display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 11px;
      background: #0a101d; border: 1px solid var(--border-strong); max-width: 280px; min-width: 205px;
      transition: border-color 0.16s, background 0.16s;
    }
    .att-card:hover { border-color: rgba(56,189,248,0.42); background: #0e1627; }
    .att-card.danger { border-color: rgba(239,68,68,0.48); background: rgba(239,68,68,0.08); }
    .att-thumb {
      width: 40px; height: 40px; border-radius: 7.5px; object-fit: cover; flex-shrink: 0;
      border: 1px solid var(--border); background: #05080f; cursor: pointer;
    }
    .att-ext {
      width: 40px; height: 40px; border-radius: 7.5px; flex-shrink: 0; display: flex; align-items: center; justify-content: center;
      font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 800; letter-spacing: 0.03em; cursor: pointer;
    }
    .att-ext.pdf { background: rgba(239,68,68,0.16); color: #fca5a5; border: 1px solid rgba(239,68,68,0.35); }
    .att-ext.zip { background: rgba(245,158,11,0.16); color: #fcd34d; border: 1px solid rgba(245,158,11,0.35); }
    .att-ext.doc { background: rgba(16,185,129,0.16); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.35); }
    .att-ext.gen { background: rgba(56,189,248,0.14); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.3); }
    .att-ext.risk { background: rgba(239,68,68,0.25); color: #fecaca; border: 1px solid rgba(239,68,68,0.6); }
    .att-info { min-width: 0; flex: 1; }
    .att-name { font-size: 12px; font-weight: 600; color: #f1f5f9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .att-meta { font-size: 10.5px; color: var(--dim); margin-top: 2px; display: flex; align-items: center; gap: 6px; }
    .att-actions { display: flex; gap: 4px; flex-shrink: 0; }
    .att-chip {
      font-size: 12px; padding: 5px 11px; border-radius: 8px; background: rgba(56,189,248,0.085);
      border: 1px solid rgba(56,189,248,0.24); color: #e0f2fe; text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
    }
    .compose-dropzone.drop-active {
      border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(56,189,248,0.22);
    }
    .thread-bar { margin: 10px 22px 0; display: flex; gap: 6px; flex-wrap: wrap; align-items: center; font-size: 11.5px; color: var(--muted); }
    .read-body { flex: 1; padding: 14px 22px 20px; display: flex; flex-direction: column; min-height: 380px; }
    .read-frame { width: 100%; flex: 1; border: 1px solid var(--border-strong); border-radius: 12px; background: #ffffff; min-height: 410px; }

    /* Modals & Spotlight */
    .modal-bg {
      position: fixed; inset: 0; background: rgba(3,5,10,0.78); backdrop-filter: blur(8px);
      display: none; align-items: center; justify-content: center; padding: 14px; z-index: 1000;
    }
    .modal-bg.open { display: flex; }
    .modal {
      width: 100%; max-width: 740px; background: #0c1220; border: 1px solid var(--border-strong);
      border-radius: 16px; padding: 22px; display: flex; flex-direction: column; gap: 12px; max-height: 92vh; overflow-y: auto;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 28px 80px rgba(0,0,0,0.72);
    }
    .modal input:not([type="checkbox"]):not([type="color"]), .modal select, .modal textarea, .dark-sel {
      width: 100%; background: #05080f; border: 1px solid var(--border-strong); border-radius: 8.5px;
      padding: 8.5px 11px; color: #fff; font-size: 12.8px; outline: none; transition: border-color 0.15s;
    }
    .dark-sel { width: auto; padding: 5.5px 9px; font-size: 12px; color: #cbd5e1; }
    .modal input:focus, .modal select:focus, .modal textarea:focus, .dark-sel:focus { border-color: var(--accent); }
    .rich-editor {
      min-height: 195px; max-height: 320px; overflow-y: auto; background: #05080f;
      border: 1px solid var(--border-strong); border-radius: 9px; padding: 13px; color: #f8fafc; font-size: 13.5px; line-height: 1.58; outline: none;
    }
    .rich-editor:focus { border-color: var(--accent); }
    .tabs { display: flex; gap: 4px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 10px; }
    .tab-btn {
      background: transparent; border: 1px solid transparent; color: var(--muted);
      padding: 6px 10.5px; border-radius: 7.5px; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.15s;
    }
    .tab-btn:hover { color: #fff; background: rgba(255,255,255,0.04); }
    .tab-btn.active { background: rgba(56,189,248,0.13); border-color: rgba(56,189,248,0.3); color: #fff; }
    .card-row {
      padding: 11px 13px; border-radius: 10px; background: #070b14; border: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; font-size: 12.5px;
    }
    .cmd-item {
      padding: 9px 12px; border-radius: 8px; cursor: pointer; display: flex; justify-content: space-between; align-items: center;
      font-size: 13px; color: #e2e8f0; border: 1px solid transparent;
    }
    .cmd-item:hover, .cmd-item.selected { background: rgba(56,189,248,0.12); border-color: rgba(56,189,248,0.28); }
    .toast {
      position: fixed; right: 18px; bottom: 18px; background: #0f172a; border: 1px solid rgba(56,189,248,0.38);
      color: #fff; padding: 10px 16px; border-radius: 10px; font-size: 12.5px; font-weight: 600;
      box-shadow: 0 16px 40px rgba(0,0,0,0.65); z-index: 2500; display: none;
    }
    .mobile-back-btn { display: none; }
    .drawer-backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.65); z-index: 35; }

    /* Top Slim Loading Bar */
    .top-progress {
      position: fixed; top: 0; left: 0; height: 2px; width: 0%; z-index: 3000;
      background: linear-gradient(90deg, var(--accent), var(--emerald));
      opacity: 0; pointer-events: none; transition: width 0.22s linear, opacity 0.18s ease;
    }
    .top-progress.active { opacity: 1; width: 72%; }
    .top-progress.done { opacity: 0; width: 100%; }

    /* Resizable List Pane Handle */
    .list-pane { position: relative; }
    .pane-resizer {
      position: absolute; top: 0; right: -3px; bottom: 0; width: 6px; cursor: col-resize; z-index: 25;
      background: transparent; transition: background-color 0.15s ease;
    }
    .pane-resizer:hover, .pane-resizer.dragging { background: rgba(56, 189, 248, 0.45); }

    /* Quick Filter Chips & Search Highlight */
    .filter-chips {
      display: flex; gap: 5px; overflow-x: auto; padding-bottom: 1px; scrollbar-width: none;
    }
    .filter-chips::-webkit-scrollbar { display: none; }
    .f-chip {
      background: rgba(255,255,255,0.03); border: 1px solid var(--border); color: var(--muted);
      border-radius: 999px; padding: 3px 9px; font-size: 11px; font-weight: 600; cursor: pointer;
      display: inline-flex; align-items: center; gap: 4.5px; white-space: nowrap;
      transition: background-color 0.14s var(--ease-out), border-color 0.14s var(--ease-out), color 0.14s var(--ease-out), transform 0.1s var(--ease-out);
    }
    .f-chip:hover { border-color: var(--border-strong); color: var(--text); }
    .f-chip:active { transform: scale(0.96); }
    .f-chip.active { background: rgba(56,189,248,0.14); border-color: rgba(56,189,248,0.42); color: var(--accent); }
    mark.hl {
      background: rgba(250, 204, 21, 0.24); color: inherit; border-radius: 3px; padding: 0 2px; font-weight: 700;
    }

    /* Compact Density Mode */
    body.compact-list .email-row { padding: 7px 12px; grid-template-columns: 16px 26px 1fr; gap: 8px; align-items: center; }
    body.compact-list .avatar { width: 26px; height: 26px; border-radius: 7px; font-size: 10px; }
    body.compact-list .email-snip { display: none; }
    body.compact-list .email-main { gap: 1px; }

    /* Modern Card-Style Reading Header & Thread Accordion */
    .sender-card {
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
      padding: 10px 13px; border-radius: 12px; background: rgba(255,255,255,0.025); border: 1px solid var(--border);
    }
    .sender-card-left { display: flex; align-items: center; gap: 11px; min-width: 0; }
    .sender-av-lg {
      width: 40px; height: 40px; border-radius: 11px; font-size: 13.5px; font-weight: 800;
      display: flex; align-items: center; justify-content: center; color: #fff; flex-shrink: 0;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.25);
    }
    .addr-chip {
      display: inline-flex; align-items: center; gap: 4px; padding: 1.5px 7px; border-radius: 6px;
      background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: var(--muted);
      font-family: 'JetBrains Mono', monospace; font-size: 11px; cursor: pointer;
      transition: border-color 0.14s ease, color 0.14s ease;
    }
    .addr-chip:hover { border-color: var(--accent); color: var(--text); }
    .thread-acc { margin: 10px 22px 0; display: flex; flex-direction: column; gap: 6px; }
    .thread-item {
      border: 1px solid var(--border); border-radius: 10px; background: rgba(255,255,255,0.02); overflow: hidden;
    }
    .thread-item.current { border-color: rgba(56,189,248,0.35); background: rgba(56,189,248,0.05); }
    .thread-item-head {
      padding: 8px 12px; display: flex; justify-content: space-between; align-items: center; gap: 8px;
      cursor: pointer; font-size: 12px;
    }
    .thread-item-body {
      display: none; padding: 10px 12px; border-top: 1px solid var(--border);
      font-size: 12px; color: var(--muted); white-space: pre-wrap; line-height: 1.55;
    }
    .thread-item.expanded .thread-item-body { display: block; }

    /* Popover Smooth Entrance */
    .more-menu { transform-origin: top left; animation: popIn 0.14s var(--ease-out); }
    @keyframes popIn { from { opacity: 0; transform: scale(0.96); } to { opacity: 1; transform: scale(1); } }

    /* Light Mode Precision Overrides */
    html[data-theme="light"] .brand-title,
    html[data-theme="light"] .ov-stat-val,
    html[data-theme="light"] .ov-act strong,
    html[data-theme="light"] .email-row.unread .email-peer-name,
    html[data-theme="light"] .email-row.unread .email-subj-text,
    html[data-theme="light"] .att-name,
    html[data-theme="light"] h2,
    html[data-theme="light"] #folderTitleLbl { color: #0f172a !important; }
    html[data-theme="light"] .email-peer-name,
    html[data-theme="light"] .email-subj-text,
    html[data-theme="light"] .btn-ghost,
    html[data-theme="light"] .nav-item:hover,
    html[data-theme="light"] .nav-item.active,
    html[data-theme="light"] .mbox-switcher,
    html[data-theme="light"] .cmd-item { color: #1e293b !important; }
    html[data-theme="light"] .search-wrap,
    html[data-theme="light"] .seg-pills,
    html[data-theme="light"] .modal input:not([type="checkbox"]):not([type="color"]),
    html[data-theme="light"] .modal select,
    html[data-theme="light"] .modal textarea,
    html[data-theme="light"] .dark-sel { background: #f8fafc; color: #0f172a; border-color: rgba(15,23,42,0.16); }
    html[data-theme="light"] .search-wrap input { color: #0f172a; }
    html[data-theme="light"] .seg-pill.active { background: #ffffff; color: #0f172a; box-shadow: 0 1px 2px rgba(0,0,0,0.08); }
    html[data-theme="light"] .list-top,
    html[data-theme="light"] .read-head,
    html[data-theme="light"] .att-bar,
    html[data-theme="light"] .sb-foot { background: rgba(241, 245, 249, 0.88); }
    html[data-theme="light"] .ov-core,
    html[data-theme="light"] .ov-stat-card,
    html[data-theme="light"] .ov-act,
    html[data-theme="light"] .modal,
    html[data-theme="light"] .more-menu,
    html[data-theme="light"] .att-card,
    html[data-theme="light"] .card-row,
    html[data-theme="light"] .row-hover-acts,
    html[data-theme="light"] .sender-card { background: #ffffff; box-shadow: 0 2px 10px rgba(15,23,42,0.05); }
    html[data-theme="light"] .email-row:hover { background: rgba(15,23,42,0.03); }
    html[data-theme="light"] .email-row.unread { background: rgba(56,189,248,0.05); }
    html[data-theme="light"] .f-chip,
    html[data-theme="light"] .addr-chip,
    html[data-theme="light"] .btn-ghost { background: rgba(15,23,42,0.035); }
    html[data-theme="light"] .pill-dmarc { color: #047857; background: rgba(16,185,129,0.14); }
    html[data-theme="light"] .pill-warn { color: #b45309; background: rgba(245,158,11,0.15); }
    html[data-theme="light"] .pill-crit { color: #b91c1c; background: rgba(239,68,68,0.14); }
    html[data-theme="light"] .btn-ai { color: #6b21a8; background: rgba(168,85,247,0.12); }

    @media (max-width: 1060px) {
      .pane-resizer { display: none; }
      .shell { grid-template-columns: 1fr; }
      .sidebar {
        position: fixed; left: 0; top: 0; bottom: 0; width: 278px;
        transform: translateX(-100%); transition: transform 0.22s var(--ease);
      }
      .sidebar.open { transform: translateX(0); }
      .drawer-backdrop.open { display: block; }
      .mobile-menu-btn { display: inline-flex; }
      .read-pane { display: none; position: fixed; inset: 0; z-index: 30; }
      .read-pane.mobile-open { display: flex; }
      .mobile-back-btn { display: inline-flex; }
      .ov-stats { grid-template-columns: repeat(2, 1fr); }
      .ov-actions { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <div id="topProgress" class="top-progress"></div>
  <datalist id="contactsDatalist"></datalist>
  <div id="toastBox" class="toast"></div>
  <div id="drawerBackdrop" class="drawer-backdrop" onclick="toggleMobileDrawer(false)"></div>

  <div class="shell" id="appShell">
    <!-- 3-ZONE PRECISION SIDEBAR -->
    <aside class="sidebar" id="sidebarEl">
      <div class="sb-top">
        <div class="brand-bar">
          <div class="brand-title">
            <span class="brand-mark">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
            </span>
            <span id="brandTitleText">__BRAND_NAME__</span>
          </div>
          <div style="display:flex;gap:4px;align-items:center;">
            <button class="btn btn-ghost" id="cmdTopBtn" style="padding:4px 7px;font-size:11px;" onclick="openCommandPalette()" title="Paleta de Comandos (Ctrl+K)">⌘K</button>
            <button class="btn btn-ghost btn-icon" style="padding:5px 7px;" onclick="toggleSidebarCollapse()" title="Recolher / Expandir barra lateral ( [ )">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>
            </button>
          </div>
        </div>

        <!-- Quick Mailbox Switcher Dropdown -->
        <select id="mailboxQuickSelect" class="mbox-switcher" onchange="setMailbox(this.value)" title="Filtrar por Caixa de Correio">
          <option value="">Todas as Caixas</option>
        </select>

        <div class="sb-compose-grid" style="display:grid;grid-template-columns:1fr auto auto;gap:5px;">
          <button class="btn btn-primary" onclick="openCompose()" title="Escrever nova mensagem (c)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>
            <span class="compose-lbl">Escrever</span>
          </button>
          <button class="btn btn-ghost btn-icon" title="Sincronizar Recebidos (Resend)" onclick="syncInboundNow()" id="syncBtn">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>
          </button>
          <button class="btn btn-ghost btn-icon" title="Ativar Alertas Nativos" onclick="enableNotifications()" id="notifBtn">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>
          </button>
        </div>
      </div>

      <!-- Scrollable Navigation Core -->
      <div class="sb-scroll">
        <div>
          <div class="section-lbl"><span>Pastas</span></div>
          <button class="nav-item active" data-folder="inbox" title="Caixa de Entrada" onclick="setFolder('inbox', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg><span class="nav-txt">Caixa de Entrada</span></span>
            <span id="cnt-inbox"></span>
          </button>
          <button class="nav-item" data-folder="starred" title="Favoritos" onclick="setFolder('starred', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg><span class="nav-txt">Favoritos</span></span>
            <span id="cnt-starred"></span>
          </button>
          <button class="nav-item" data-folder="drafts" title="Rascunhos" onclick="setFolder('drafts', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg><span class="nav-txt">Rascunhos</span></span>
            <span id="cnt-drafts"></span>
          </button>
          <button class="nav-item" data-folder="snoozed" title="Adiados" onclick="setFolder('snoozed', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg><span class="nav-txt">Adiados</span></span>
            <span id="cnt-snoozed"></span>
          </button>
          <button class="nav-item" data-folder="sent" title="Caixa de Envio" onclick="setFolder('sent', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg><span class="nav-txt">Caixa de Envio</span></span>
            <span id="cnt-sent"></span>
          </button>
          <button class="nav-item" data-folder="archive" title="Arquivo" onclick="setFolder('archive', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/></svg><span class="nav-txt">Arquivo</span></span>
            <span id="cnt-archive"></span>
          </button>
          <button class="nav-item" data-folder="spam" title="Spam" onclick="setFolder('spam', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg><span class="nav-txt">Spam</span></span>
            <span id="cnt-spam"></span>
          </button>
          <button class="nav-item" data-folder="trash" title="Lixeira" onclick="setFolder('trash', this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg><span class="nav-txt">Lixeira</span></span>
            <span id="cnt-trash"></span>
          </button>
          <button class="nav-item" data-folder="contacts" title="Contatos" onclick="openContactsView(this)">
            <span class="nav-item-left"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg><span class="nav-txt">Contatos</span></span>
            <span id="cnt-contacts" class="badge-muted">0</span>
          </button>
        </div>

        <div class="sb-extra-sec">
          <div class="section-lbl">
            <span>Etiquetas</span>
            <button class="btn btn-ghost" style="padding:1px 6px;font-size:11px;" onclick="openAdminModal('labels')" title="Gerenciar etiquetas">+</button>
          </div>
          <div id="labelsNav"></div>
        </div>

        <div class="sb-extra-sec">
          <div class="section-lbl">
            <span>Caixas &amp; Domínios</span>
            <button class="btn btn-ghost" style="padding:2px 7px;font-size:10.5px;" onclick="openAdminModal('mailboxes')">Gerir</button>
          </div>
          <div id="mailboxesNav"></div>
          <div id="domainsNav" style="display:flex;flex-direction:column;gap:4px;margin-top:6px;padding:0 4px;"></div>
        </div>
      </div>

      <!-- Pinned User Footer -->
      <div class="sb-foot">
        <button class="btn btn-ghost" style="flex:1;justify-content:flex-start;overflow:hidden;padding:6px 9px;" onclick="openAdminModal('profile')" title="Meu Perfil & Senha">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/></svg>
          <span id="userInfoBox" style="overflow:hidden;text-overflow:ellipsis;">Perfil</span>
        </button>
        <button class="btn btn-ghost btn-icon" id="themeToggleBtn" title="Alternar Tema Claro / Escuro" onclick="toggleUiTheme()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
        </button>
        <button class="btn btn-ghost btn-icon sb-foot-extra" title="Configurações Gerais" onclick="openAdminModal('mailboxes')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
        </button>
        <button class="btn btn-ghost btn-icon sb-foot-extra" title="Atalhos (?)" onclick="openShortcutsModal()">?</button>
        <button class="btn btn-ghost btn-icon" title="Encerrar Sessão" onclick="logout()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
        </button>
      </div>
    </aside>

    <!-- EMAIL LIST PANE -->
    <section class="list-pane">
      <div class="pane-resizer" id="paneResizer" title="Arraste para redimensionar a lista"></div>
      <div class="list-top">
        <div class="search-row">
          <button class="btn btn-ghost btn-icon mobile-menu-btn" onclick="toggleMobileDrawer(true)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
          </button>
          <div class="search-wrap">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
            <input type="text" id="searchInput" placeholder="Buscar ( / ) ou from:, has:attachment, is:unread..." oninput="onSearchInput()">
            <button type="button" id="clearSearchBtn" style="display:none;background:none;border:none;color:var(--dim);cursor:pointer;font-size:12px;padding:0 2px;" onclick="clearSearchQuery()" title="Limpar busca">✕</button>
          </div>
          <button class="btn btn-ghost btn-icon" id="densityBtn" onclick="toggleListDensity()" title="Alternar densidade Confortável / Compacta">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/><line x1="3" y1="14" x2="21" y2="14"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
          </button>
          <button class="btn btn-ghost btn-icon" onclick="refreshAll()" title="Atualizar lista">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>
          </button>
        </div>

        <div class="filter-chips" id="quickFilterChips">
          <button type="button" class="f-chip" data-tok="has:attachment" onclick="toggleSearchToken('has:attachment')">
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>
            Com anexo
          </button>
          <button type="button" class="f-chip" data-tok="is:dmarc" onclick="toggleSearchToken('is:dmarc')">DMARC</button>
          <button type="button" class="f-chip" data-tok="is:risk" onclick="toggleSearchToken('is:risk')">Suspeitos</button>
          <button type="button" class="f-chip" data-tok="is:starred" onclick="toggleSearchToken('is:starred')">Favoritos</button>
          <button type="button" class="f-chip" data-tok="is:today" onclick="toggleSearchToken('is:today')">Hoje</button>
        </div>

        <div class="list-subbar">
          <label style="display:inline-flex;align-items:center;gap:8px;cursor:pointer;min-width:0;">
            <input type="checkbox" class="chk" id="selectAllChk" onchange="toggleSelectAll(this.checked)">
            <span id="folderTitleLbl" style="font-weight:700;color:#f1f5f9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">Caixa de Entrada</span>
          </label>
          <div style="display:flex;gap:6px;align-items:center;flex-shrink:0;">
            <input type="checkbox" id="unreadOnlyChk" style="display:none;">
            <div class="seg-pills">
              <button type="button" class="seg-pill active" id="segAllBtn" onclick="setUnreadFilter(false)">Todas</button>
              <button type="button" class="seg-pill" id="segUnreadBtn" onclick="setUnreadFilter(true)">Não lidas</button>
            </div>
            <button class="btn btn-ghost" style="padding:3px 8px;font-size:11px;" id="markAllReadBtn" onclick="markAllRead()" title="Marcar pasta como lida">✓ Ler</button>
            <button class="btn btn-danger" style="padding:3px 8px;font-size:11px;display:none;" id="emptyTrashBtn" onclick="emptyTrash()">Esvaziar</button>
          </div>
        </div>
      </div>

      <!-- Bulk Actions Bar -->
      <div class="bulk-bar" id="bulkBar">
        <strong id="bulkCountLbl" style="color:#e0f2fe;">0 selecionados</strong>
        <div style="display:flex;gap:4px;flex-wrap:wrap;">
          <button class="btn btn-ghost" style="padding:3px 8px;font-size:11px;" onclick="runBulk('read')">Lido</button>
          <button class="btn btn-ghost" style="padding:3px 8px;font-size:11px;" onclick="runBulk('archive')">Arquivar</button>
          <button class="btn btn-ghost" style="padding:3px 8px;font-size:11px;" onclick="runBulk('spam')">Spam</button>
          <button class="btn btn-danger" style="padding:3px 8px;font-size:11px;" onclick="runBulk('block_senders')">Bloquear</button>
          <button class="btn btn-danger" style="padding:3px 8px;font-size:11px;" onclick="runBulk('trash')">Excluir</button>
        </div>
      </div>

      <div class="email-list" id="emailList"></div>
    </section>

    <!-- READING / WORKSPACE OVERVIEW PANE -->
    <main class="read-pane" id="readPane"></main>
  </div>

  <!-- COMPOSE FLOATING DOCK -->
  <div class="compose-dock-bg" id="composeModal">
    <form class="modal compose-dropzone" id="composeForm" onsubmit="sendEmail(event)" ondragover="handleComposeDragOver(event)" ondragleave="handleComposeDragLeave(event)" ondrop="handleComposeDrop(event)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;cursor:pointer;" onclick="if(document.getElementById('composeModal').classList.contains('minimized'))toggleComposeMinimize()">
        <strong style="font-size:14.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" id="composeTitle">Nova Mensagem</strong>
        <div style="display:flex;gap:6px;align-items:center;" onclick="event.stopPropagation()">
          <select id="templatePicker" class="dark-sel compose-body-hide" onchange="applyQuickTemplate(this.value)">
            <option value="">Modelo Rápido...</option>
          </select>
          <button type="button" class="btn btn-ghost compose-body-hide" onclick="toggleCcBcc()">+ CC/CCO</button>
          <button type="button" class="btn btn-ghost btn-icon" id="composeMinBtn" onclick="toggleComposeMinimize()" title="Minimizar / Expandir">—</button>
          <button type="button" class="btn btn-ghost btn-icon" onclick="closeCompose()" title="Fechar">✕</button>
        </div>
      </div>
      <div class="compose-body-hide" style="display:flex;flex-direction:column;gap:11px;">
      <input type="hidden" id="composeDraftId" value="">
      <input type="hidden" id="composeInReplyTo" value="">

      <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
        <span style="font-size:12px;color:var(--muted);font-weight:600;">De:</span>
        <select id="sendFrom" onchange="applyMailboxSignatureIfFresh()"></select>
      </div>

      <div style="display:grid;grid-template-columns:64px 1fr;align-items:center;gap:8px;">
        <span style="font-size:12px;color:var(--muted);font-weight:600;">Para:</span>
        <input type="text" id="sendTo" list="contactsDatalist" placeholder="destinatario@exemplo.com (separe múltiplos por vírgula)" required>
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
        <button type="button" class="btn btn-ghost" onclick="insertLinkCmd()">Link</button>
        <button type="button" class="btn btn-ghost" onclick="appendSignatureManual()">Assinatura</button>
        <button type="button" class="btn btn-ai" onclick="polishDraftWithAI()" id="polishAiBtn">Revisar com IA</button>
        <label class="btn btn-ghost" style="cursor:pointer;margin-left:auto;">
          Anexar Arquivo
          <input type="file" id="composeFiles" multiple style="display:none;" onchange="handleFileSelect(event)">
        </label>
      </div>

      <div id="composeEditor" class="rich-editor" contenteditable="true" onpaste="handleComposePaste(event)"></div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <div id="composeAttList" style="display:flex;gap:6px;flex-wrap:wrap;flex:1;"></div>
        <span id="composeAttQuota" class="mono" style="font-size:11px;color:var(--dim);">Arraste arquivos ou cole prints (Ctrl+V)</span>
      </div>

      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <button type="button" class="btn btn-ghost" onclick="saveDraft()">Salvar Rascunho</button>
        <button type="submit" class="btn btn-primary" id="sendBtn">Enviar Mensagem</button>
      </div>
      </div>
    </form>
  </div>

  <!-- ATTACHMENT PREVIEW LIGHTBOX MODAL -->
  <div class="modal-bg" id="attPreviewModal" onclick="if(event.target===this)closeAttPreview()">
    <div class="modal" style="max-width:940px;height:86vh;">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
        <div style="min-width:0;">
          <strong id="attPreviewTitle" style="font-size:14.5px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">Visualizar Anexo</strong>
          <span id="attPreviewMeta" class="mono" style="font-size:11px;color:var(--dim);"></span>
        </div>
        <div style="display:flex;gap:6px;flex-shrink:0;">
          <a id="attPreviewDlBtn" class="btn btn-primary" href="#" download>Baixar Arquivo</a>
          <a id="attPreviewTabBtn" class="btn btn-ghost" href="#" target="_blank">Abrir Aba</a>
          <button type="button" class="btn btn-ghost btn-icon" onclick="closeAttPreview()">✕</button>
        </div>
      </div>
      <div id="attPreviewBody" style="flex:1;min-height:0;border-radius:10px;border:1px solid var(--border);background:#05080f;overflow:auto;display:flex;align-items:center;justify-content:center;"></div>
    </div>
  </div>

  <!-- COMMAND PALETTE (Ctrl+K) -->
  <div class="modal-bg" id="cmdModal" onclick="if(event.target===this)closeCommandPalette()">
    <div class="modal" style="max-width:520px;padding:14px;">
      <input type="text" id="cmdInput" placeholder="Digite um comando, pasta, caixa ou ação..." oninput="renderCommandItems()">
      <div id="cmdList" style="display:flex;flex-direction:column;gap:3px;max-height:320px;overflow-y:auto;"></div>
    </div>
  </div>

  <!-- SHORTCUTS MODAL -->
  <div class="modal-bg" id="shortcutsModal" onclick="if(event.target===this)this.classList.remove('open')">
    <div class="modal" style="max-width:440px;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>Atalhos de Teclado</strong>
        <button class="btn btn-ghost btn-icon" onclick="document.getElementById('shortcutsModal').classList.remove('open')">✕</button>
      </div>
      <div style="display:grid;grid-template-columns:1fr auto;gap:9px;font-size:12.5px;color:#cbd5e1;">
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
    <div class="modal" style="max-width:840px;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong style="font-size:15.5px;">Configurações &amp; Gestão Corporativa</strong>
        <button type="button" class="btn btn-ghost btn-icon" onclick="document.getElementById('adminModal').classList.remove('open')">✕</button>
      </div>

      <div class="tabs">
        <button class="tab-btn active" data-tab="mailboxes" onclick="switchAdminTab('mailboxes', this)">Caixas &amp; Assinaturas</button>
        <button class="tab-btn" data-tab="domains" onclick="switchAdminTab('domains', this)">Domínios &amp; DNS</button>
        <button class="tab-btn" data-tab="rules" onclick="switchAdminTab('rules', this)">Regras</button>
        <button class="tab-btn" data-tab="templates" onclick="switchAdminTab('templates', this)">Modelos Rápidos</button>
        <button class="tab-btn" data-tab="labels" onclick="switchAdminTab('labels', this)">Etiquetas</button>
        <button class="tab-btn" data-tab="team" onclick="switchAdminTab('team', this)">Equipe</button>
        <button class="tab-btn" data-tab="apikeys" onclick="switchAdminTab('apikeys', this)">API Keys</button>
        <button class="tab-btn" data-tab="branding" onclick="switchAdminTab('branding', this)">Marca</button>
        <button class="tab-btn" data-tab="profile" onclick="switchAdminTab('profile', this)">Perfil &amp; Senha</button>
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
    let folderStats = {};
    let selectedEmail = null;
    let selectedIds = new Set();
    let pendingAttachments = [];
    let lastInboxUnread = null;
    let darkReaderFrame = localStorage.getItem('sm_dark_frame') === '1';

    const AVATAR_COLORS = ['#0284c7', '#059669', '#7c3aed', '#d97706', '#dc2626', '#2563eb', '#0d9488', '#db2777'];
    const FOLDER_LABELS = {
      inbox: 'Caixa de Entrada',
      starred: 'Favoritos',
      drafts: 'Rascunhos',
      snoozed: 'Adiados',
      sent: 'Caixa de Envio',
      archive: 'Arquivo',
      spam: 'Spam',
      trash: 'Lixeira',
      contacts: 'Contatos'
    };

    const IC = {
      star: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`,
      clip: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>`,
      mail: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>`,
      pen: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>`,
      sync: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>`,
      shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>`,
      globe: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>`,
      key: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/></svg>`,
      sliders: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/></svg>`,
      send: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>`,
      spark: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/></svg>`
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

    function setUnreadFilter(onlyUnread) {
      document.getElementById('unreadOnlyChk').checked = onlyUnread;
      document.getElementById('segAllBtn').classList.toggle('active', !onlyUnread);
      document.getElementById('segUnreadBtn').classList.toggle('active', onlyUnread);
      loadEmails();
    }

    function toggleMobileDrawer(open) {
      document.getElementById('sidebarEl').classList.toggle('open', open);
      document.getElementById('drawerBackdrop').classList.toggle('open', open);
    }

    function closeMobileReadPane() {
      document.getElementById('readPane').classList.remove('mobile-open');
    }

    /* Executive Workspace Overview (Replaces empty dark void when no email is selected) */
    function renderWorkspaceOverview() {
      if (selectedEmail || currentFolder === 'contacts') return;
      const pane = document.getElementById('readPane');
      const inbTotal = folderStats.inbox?.total || 0;
      const inbUnread = folderStats.inbox?.unread || 0;
      const sentTotal = folderStats.sent?.total || 0;
      const spamTotal = folderStats.spam?.total || 0;
      const activeBoxObj = mailboxes.find(m => m.id === currentMailboxId);
      const scopeName = activeBoxObj ? activeBoxObj.address : `Todas as Caixas (${mailboxes.length})`;

      pane.innerHTML = `
        <div class="overview-wrap">
          <div class="ov-bezel">
            <div class="ov-core" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px;">
              <div>
                <div class="mono" style="font-size:10.5px;color:var(--accent);text-transform:uppercase;letter-spacing:0.12em;font-weight:700;margin-bottom:5px;">WORKSPACE OPERACIONAL • ${esc(scopeName)}</div>
                <h2 style="font-size:20px;font-weight:800;letter-spacing:-0.02em;color:#fff;">Bem-vindo, ${esc(currentUser?.name || 'Administrador')}</h2>
                <p style="font-size:12.8px;color:var(--muted);margin-top:3px;">Escudo Anti-Phishing/BEC, Decodificador DMARC e Co-Piloto de IA monitorando em tempo real.</p>
              </div>
              <div style="display:flex;gap:8px;align-items:center;">
                <span class="pill pill-dmarc" style="padding:5px 10px;font-size:11px;">● Sistemas Operacionais</span>
              </div>
            </div>
          </div>

          <div class="ov-stats">
            <div class="ov-stat-card">
              <span class="ov-stat-lbl">Caixa de Entrada</span>
              <span class="ov-stat-val mono">${inbTotal}</span>
              <span style="font-size:11px;color:${inbUnread ? 'var(--accent)' : 'var(--dim)'};">${inbUnread} não lida(s)</span>
            </div>
            <div class="ov-stat-card">
              <span class="ov-stat-lbl">Enviados</span>
              <span class="ov-stat-val mono">${sentTotal}</span>
              <span style="font-size:11px;color:var(--dim);">Saída &amp; API v1</span>
            </div>
            <div class="ov-stat-card">
              <span class="ov-stat-lbl">Domínios &amp; Caixas</span>
              <span class="ov-stat-val mono">${domains.length} / ${mailboxes.length}</span>
              <span style="font-size:11px;color:#34d399;">Roteamento ativo</span>
            </div>
            <div class="ov-stat-card">
              <span class="ov-stat-lbl">Contatos &amp; Spam</span>
              <span class="ov-stat-val mono">${contacts.length}</span>
              <span style="font-size:11px;color:var(--dim);">${spamTotal} retido(s) no Spam</span>
            </div>
          </div>

          <div>
            <div class="section-lbl" style="padding:0;margin-bottom:9px;"><span>Ações Rápidas</span></div>
            <div class="ov-actions">
              <button type="button" class="ov-act" onclick="openCompose()">
                <span class="ov-act-icon">${IC.pen}</span>
                <strong>Nova Mensagem</strong>
                <span>Escrever com assinatura, anexos e revisão por IA (atalho C).</span>
              </button>
              <button type="button" class="ov-act" onclick="syncInboundNow()">
                <span class="ov-act-icon">${IC.sync}</span>
                <strong>Sincronizar Entrada</strong>
                <span>Buscar imediatamente novos e-mails recebidos na Resend.</span>
              </button>
              <button type="button" class="ov-act" onclick="setFolder('sent', document.querySelector('[data-folder=sent]'))">
                <span class="ov-act-icon">${IC.send}</span>
                <strong>Caixa de Envio</strong>
                <span>Consultar histórico de mensagens enviadas e API transacional.</span>
              </button>
              <button type="button" class="ov-act" onclick="openAdminModal('domains')">
                <span class="ov-act-icon">${IC.globe}</span>
                <strong>Saúde DNS &amp; Domínios</strong>
                <span>Auditar MX, SPF, DKIM e DMARC dos seus domínios ao vivo.</span>
              </button>
              <button type="button" class="ov-act" onclick="openAdminModal('rules')">
                <span class="ov-act-icon">${IC.sliders}</span>
                <strong>Regras Automáticas</strong>
                <span>Automatizar triagem, etiquetas e arquivamento de relatórios.</span>
              </button>
              <button type="button" class="ov-act" onclick="openAdminModal('apikeys')">
                <span class="ov-act-icon">${IC.key}</span>
                <strong>Chaves de API (/v1/send)</strong>
                <span>Gerenciar tokens Bearer para seus sites e sistemas externos.</span>
              </button>
            </div>
          </div>

          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;padding-top:10px;border-top:1px solid var(--border);font-size:11.5px;color:var(--dim);">
            <span>Fluxo rápido por teclado:</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <span><kbd class="kbd-hint">Ctrl+K</kbd> Comandos</span>
              <span><kbd class="kbd-hint">C</kbd> Escrever</span>
              <span><kbd class="kbd-hint">J / K</kbd> Navegar</span>
              <span><kbd class="kbd-hint">R</kbd> Responder</span>
              <span><kbd class="kbd-hint">E</kbd> Arquivar</span>
              <span><kbd class="kbd-hint">/</kbd> Buscar</span>
            </div>
          </div>
        </div>
      `;
    }

    async function enableNotifications() {
      if (!('Notification' in window)) { toast('Navegador sem suporte a notificações.'); return; }
      const perm = await Notification.requestPermission();
      toast(perm === 'granted' ? 'Alertas nativos ativados!' : 'Permissão de notificação negada.');
    }

    let searchDebounceTimer = null;

    function startProgress() {
      const bar = document.getElementById('topProgress');
      if (!bar) return;
      bar.classList.remove('done');
      bar.classList.add('active');
    }

    function doneProgress() {
      const bar = document.getElementById('topProgress');
      if (!bar) return;
      bar.classList.remove('active');
      bar.classList.add('done');
      setTimeout(() => bar.classList.remove('done'), 220);
    }

    function applyUiTheme(theme) {
      const t = theme === 'light' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', t);
      localStorage.setItem('sm_ui_theme', t);
      const btn = document.getElementById('themeToggleBtn');
      if (btn) {
        btn.innerHTML = t === 'light'
          ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
          : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
      }
    }

    function toggleUiTheme() {
      const cur = document.documentElement.getAttribute('data-theme') || 'dark';
      const next = cur === 'light' ? 'dark' : 'light';
      applyUiTheme(next);
      toast(next === 'light' ? 'Tema Claro ativado.' : 'Tema Escuro ativado.');
    }

    function toggleSidebarCollapse() {
      const sh = document.getElementById('appShell');
      if (!sh) return;
      const collapsed = sh.classList.toggle('sb-collapsed');
      localStorage.setItem('sm_sb_collapsed', collapsed ? '1' : '0');
    }

    function toggleListDensity() {
      const compact = document.body.classList.toggle('compact-list');
      localStorage.setItem('sm_list_compact', compact ? '1' : '0');
      toast(compact ? 'Densidade Compacta ativada.' : 'Densidade Confortável ativada.');
    }

    function restoreUiPreferences() {
      applyUiTheme(localStorage.getItem('sm_ui_theme') || 'dark');
      if (localStorage.getItem('sm_sb_collapsed') === '1') {
        document.getElementById('appShell')?.classList.add('sb-collapsed');
      }
      if (localStorage.getItem('sm_list_compact') === '1') {
        document.body.classList.add('compact-list');
      }
      const savedW = parseInt(localStorage.getItem('sm_list_width') || '', 10);
      if (savedW >= 280 && savedW <= 640) {
        document.documentElement.style.setProperty('--list-w', savedW + 'px');
      }
    }

    function initPaneResizer() {
      const handle = document.getElementById('paneResizer');
      const shell = document.getElementById('appShell');
      if (!handle || !shell) return;
      let dragging = false;
      handle.addEventListener('mousedown', (ev) => {
        if (window.innerWidth <= 1060) return;
        dragging = true;
        handle.classList.add('dragging');
        shell.classList.add('resizing');
        ev.preventDefault();
      });
      window.addEventListener('mousemove', (ev) => {
        if (!dragging) return;
        const sbW = document.getElementById('sidebarEl')?.getBoundingClientRect().width || 264;
        const newW = Math.max(280, Math.min(640, Math.round(ev.clientX - sbW)));
        document.documentElement.style.setProperty('--list-w', newW + 'px');
      });
      window.addEventListener('mouseup', () => {
        if (!dragging) return;
        dragging = false;
        handle.classList.remove('dragging');
        shell.classList.remove('resizing');
        const curW = parseInt(getComputedStyle(document.documentElement).getPropertyValue('--list-w'), 10);
        if (curW >= 280 && curW <= 640) localStorage.setItem('sm_list_width', String(curW));
      });
    }

    function syncFilterChipsUi() {
      const inp = document.getElementById('searchInput');
      const val = (inp?.value || '').trim();
      const clr = document.getElementById('clearSearchBtn');
      if (clr) clr.style.display = val ? 'inline-block' : 'none';
      const low = val.toLowerCase();
      document.querySelectorAll('#quickFilterChips .f-chip').forEach(btn => {
        const tok = (btn.dataset.tok || '').toLowerCase();
        btn.classList.toggle('active', Boolean(tok && low.split(/\s+/).includes(tok)));
      });
    }

    function onSearchInput() {
      syncFilterChipsUi();
      clearTimeout(searchDebounceTimer);
      searchDebounceTimer = setTimeout(() => loadEmails(), 160);
    }

    function clearSearchQuery() {
      const inp = document.getElementById('searchInput');
      if (!inp) return;
      inp.value = '';
      syncFilterChipsUi();
      loadEmails();
    }

    function toggleSearchToken(token) {
      const inp = document.getElementById('searchInput');
      if (!inp) return;
      const parts = inp.value.trim().split(/\s+/).filter(Boolean);
      const idx = parts.findIndex(p => p.toLowerCase() === token.toLowerCase());
      if (idx >= 0) parts.splice(idx, 1);
      else parts.push(token);
      inp.value = parts.join(' ');
      syncFilterChipsUi();
      loadEmails();
    }

    function getHighlightTerms() {
      const raw = (document.getElementById('searchInput')?.value || '').trim();
      if (!raw) return [];
      const stripped = raw.replace(/\b(?:from|to|subject|has|is|after|before|date):(?:"[^"]+"|\S+)/gi, ' ').trim();
      return stripped.split(/\s+/).map(w => w.trim()).filter(w => w.length >= 2).slice(0, 5);
    }

    function hlMatch(text, terms) {
      const safe = esc(text);
      if (!terms || !terms.length || !safe) return safe;
      const escapedTerms = terms.map(t => esc(t).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).filter(Boolean);
      if (!escapedTerms.length) return safe;
      const rx = new RegExp(`(${escapedTerms.join('|')})`, 'gi');
      return safe.replace(rx, '<mark class="hl">$1</mark>');
    }

    function parseAddressList(raw) {
      if (!raw) return [];
      return String(raw).split(',').map(part => {
        const s = part.trim();
        if (!s) return null;
        const m = s.match(/^(.*?)<([^>]+)>$/);
        if (m) {
          const nm = m[1].trim().replace(/^["']|["']$/g, '');
          const em = m[2].trim();
          return { name: nm || em, email: em };
        }
        return { name: s, email: s };
      }).filter(Boolean);
    }

    function copyEmailAddr(addr) {
      if (!addr) return;
      navigator.clipboard?.writeText(addr).then(() => toast(`Copiado: ${addr}`)).catch(() => {});
    }

    function toggleThreadItem(itemEl) {
      if (itemEl) itemEl.classList.toggle('expanded');
    }

    async function init() {
      restoreUiPreferences();
      initPaneResizer();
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
      renderWorkspaceOverview();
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
      if (!selectedEmail) renderWorkspaceOverview();
      toast('Caixa atualizada.');
    }

    async function syncInboundNow() {
      const btn = document.getElementById('syncBtn');
      btn.disabled = true;
      try {
        const res = await fetch('/api/inbound/sync', {method: 'POST'});
        const data = await res.json().catch(() => ({}));
        await Promise.all([loadStats(), loadMailboxes(), loadEmails()]);
        if (!selectedEmail) renderWorkspaceOverview();
        if (res.ok) toast(data.imported > 0 ? `${data.imported} novo(s) e-mail(s) recebido(s)!` : 'Caixa de Entrada sincronizada.');
      } finally {
        btn.disabled = false;
      }
    }

    async function loadStats(isBackground = false) {
      const res = await fetch(`/api/stats?mailbox_id=${encodeURIComponent(currentMailboxId)}`);
      if (!res.ok) return;
      const data = await res.json();
      const f = data.folders || {};
      folderStats = f;

      const inbUnread = (f.inbox && f.inbox.unread) || 0;
      if (isBackground && lastInboxUnread !== null && inbUnread > lastInboxUnread) {
        toast('Novo e-mail recebido na Caixa de Entrada!');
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
          <span class="nav-item-left"><span class="lbl-dot" style="background:${esc(l.color)};color:${esc(l.color)};"></span>${esc(l.name)}</span>
        </button>
      `).join('');
    }

    async function loadTemplates() {
      const res = await fetch('/api/templates');
      if (!res.ok) return;
      templates = await res.json();
      const sel = document.getElementById('templatePicker');
      sel.innerHTML = '<option value="">Modelo Rápido...</option>' +
        templates.map(t => `<option value="${esc(t.id)}">${esc(t.title)}</option>`).join('');
    }

    async function loadDomains() {
      const res = await fetch('/api/domains');
      if (!res.ok) return;
      domains = await res.json();
      const el = document.getElementById('domainsNav');
      el.innerHTML = domains.length
        ? domains.map(d => `<div style="font-size:11px;color:#6ee7b7;padding:4px 8px;background:rgba(16,185,129,0.06);border:1px solid rgba(16,185,129,0.18);border-radius:6px;display:flex;justify-content:space-between;align-items:center;"><span class="mono">${esc(d.hostname)}</span><span style="font-size:9.5px;opacity:0.8;">ATIVO</span></div>`).join('')
        : '';
    }

    async function loadMailboxes() {
      const res = await fetch('/api/mailboxes');
      if (!res.ok) return;
      mailboxes = await res.json();

      // Top quick switcher dropdown
      const qSel = document.getElementById('mailboxQuickSelect');
      const totalUnread = mailboxes.reduce((acc, m) => acc + Number(m.unread_count || 0), 0);
      qSel.innerHTML = `<option value="">Todas as Caixas (${mailboxes.length})${totalUnread ? ' • ' + totalUnread : ''}</option>` +
        mailboxes.map(m => `<option value="${esc(m.id)}" ${m.id === currentMailboxId ? 'selected' : ''}>${esc(m.address)}${m.unread_count ? ' (' + m.unread_count + ')' : ''}</option>`).join('');
      qSel.value = currentMailboxId;

      // Compact sidebar mailbox list with domain color coding
      const domPalette = ['#38bdf8', '#10b981', '#a78bfa', '#f59e0b', '#ec4899'];
      const domColor = (addr) => {
        const d = (addr.split('@')[1] || addr).toLowerCase();
        let h = 0; for (let i = 0; i < d.length; i++) h = (h * 31 + d.charCodeAt(i)) >>> 0;
        return domPalette[h % domPalette.length];
      };
      const box = document.getElementById('mailboxesNav');
      const allBtn = `<button class="nav-item ${!currentMailboxId ? 'active' : ''}" onclick="setMailbox('')"><span class="nav-item-left">${IC.mail}Todas as Caixas</span>${totalUnread ? `<span class="badge">${totalUnread}</span>` : ''}</button>`;
      box.innerHTML = allBtn + mailboxes.map(m => {
        const dc = domColor(m.address || '');
        return `
        <button class="nav-item ${m.id === currentMailboxId ? 'active' : ''}" onclick="setMailbox('${esc(m.id)}')" title="${esc(m.display_name)} <${esc(m.address)}>">
          <span class="nav-item-left"><span class="lbl-dot" style="background:${dc};color:${dc};box-shadow:${m.unread_count ? '0 0 8px ' + dc : 'none'};opacity:${m.unread_count ? '1' : '0.65'};"></span>${esc(m.address)}</span>
          ${m.unread_count ? `<span class="badge">${m.unread_count}</span>` : ''}
        </button>`;
      }).join('');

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

    async function setMailbox(id) {
      currentMailboxId = id;
      selectedIds.clear();
      updateBulkBar();
      toggleMobileDrawer(false);
      await Promise.all([loadMailboxes(), loadStats()]);
      if (!selectedEmail) renderWorkspaceOverview();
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
      if (!selectedEmail) renderWorkspaceOverview();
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
      document.getElementById('folderTitleLbl').innerText = 'Etiqueta: ' + lblName;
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
        if (!selectedEmail) renderWorkspaceOverview();
        toast('Ação em lote aplicada.');
      }
    }

    async function loadEmails(preserveScroll = false) {
      if (currentFolder === 'contacts') return;
      startProgress();
      const rawQ = document.getElementById('searchInput').value.trim();
      const q = encodeURIComponent(rawQ);
      const unread = document.getElementById('unreadOnlyChk').checked ? '1' : '0';
      const url = `/api/emails?mailbox_id=${encodeURIComponent(currentMailboxId)}&folder=${encodeURIComponent(currentFolder)}&label=${encodeURIComponent(currentLabelId)}&q=${q}&unread=${unread}`;
      const res = await fetch(url);
      doneProgress();
      if (!res.ok) return;
      emails = await res.json();
      const hlTerms = getHighlightTerms();
      const list = document.getElementById('emailList');
      const prevScroll = list.scrollTop;

      if (!emails.length) {
        list.innerHTML = `
          <div style="padding:42px 22px;text-align:center;">
            <div style="width:42px;height:42px;border-radius:12px;margin:0 auto 12px;background:rgba(56,189,248,0.08);border:1px solid rgba(56,189,248,0.22);color:var(--accent);display:flex;align-items:center;justify-content:center;">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            </div>
            <div style="color:#e2e8f0;font-weight:700;font-size:13.5px;margin-bottom:4px;">Inbox Zero</div>
            <div style="color:var(--dim);font-size:12px;line-height:1.5;margin-bottom:14px;">Nenhuma mensagem pendente neste filtro.</div>
            <div style="display:flex;justify-content:center;gap:6px;">
              <button type="button" class="btn btn-ghost" onclick="syncInboundNow()">Sincronizar</button>
              <button type="button" class="btn btn-ghost" onclick="openCompose()">Escrever</button>
            </div>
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
        if (e.risk_level === 'dmarc') secBadge = '<span class="pill pill-dmarc">DMARC</span>';
        else if (e.risk_level === 'critical') secBadge = '<span class="pill pill-crit">Phishing</span>';
        else if (e.risk_level === 'warning') secBadge = '<span class="pill pill-warn">Suspeito</span>';

        const lblChips = rowLbls.map(lid => {
          const l = labelMap[lid];
          if (!l || (e.risk_level === 'dmarc' && lid === 'lbl_dmarc')) return '';
          return `<span class="pill" style="background:${esc(l.color)}1f;color:${esc(l.color)};border:1px solid ${esc(l.color)}4d;">${esc(l.name)}</span>`;
        }).join('');

        return `
          <div class="email-row ${e.is_read ? '' : 'unread'} ${selectedEmail && selectedEmail.id === e.id ? 'active' : ''}" onclick="handleEmailClick('${esc(e.id)}')">
            <div style="padding-top:9px;" onclick="event.stopPropagation()">
              <input type="checkbox" class="chk" ${selectedIds.has(e.id) ? 'checked' : ''} onchange="toggleSelectEmail(event, '${esc(e.id)}')">
            </div>
            <div class="avatar" style="background:${av.bg};">${esc(av.initials)}</div>
            <div class="email-main">
              <div class="email-top">
                <span class="email-peer-name">
                  ${!e.is_read ? '<span class="unread-dot"></span>' : ''}
                  ${hlMatch(peerDisplay, hlTerms)}
                  ${e.thread_count > 1 ? `<span class="thread-pill">${e.thread_count}</span>` : ''}
                </span>
                <span style="display:inline-flex;align-items:center;gap:6px;flex-shrink:0;">
                  ${hasAtt ? `<span title="Possui anexo" style="color:var(--muted);display:inline-flex;">${IC.clip}</span>` : ''}
                  <span style="color:var(--dim);font-size:11px;">${esc(fmtDate(e.received_at))}</span>
                  <button class="star-btn ${e.is_starred ? 'on' : ''}" onclick="toggleStar(event, '${esc(e.id)}', ${e.is_starred ? 0 : 1})" title="Favoritar">${IC.star}</button>
                </span>
              </div>
              <div class="email-subj-row">
                ${secBadge}
                ${lblChips}
                ${e.folder === 'drafts' ? '<span class="pill pill-warn">Rascunho</span>' : ''}
                <span class="email-subj-text">${hlMatch(e.subject || '(Sem assunto)', hlTerms)}</span>
              </div>
              <div class="email-snip">${hlMatch((e.body_text || '').slice(0, 95), hlTerms)}</div>
            </div>
            <div class="row-hover-acts" onclick="event.stopPropagation()">
              <button type="button" class="row-act-btn" title="${e.is_read ? 'Marcar como não lido' : 'Marcar como lido'}" onclick="quickRowAction(event, '${esc(e.id)}', {is_read: ${e.is_read ? 0 : 1}})">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
              </button>
              ${e.folder !== 'archive' ? `
                <button type="button" class="row-act-btn" title="Arquivar" onclick="quickRowAction(event, '${esc(e.id)}', {folder:'archive'})">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><line x1="10" y1="12" x2="14" y2="12"/></svg>
                </button>` : ''}
              <button type="button" class="row-act-btn danger" title="Mover para Lixeira" onclick="quickRowAction(event, '${esc(e.id)}', {folder:'trash'})">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>
              </button>
            </div>
          </div>
        `;
      }).join('');
      if (preserveScroll) list.scrollTop = prevScroll;
    }

    async function quickRowAction(ev, id, payload) {
      if (ev) ev.stopPropagation();
      const res = await fetch('/api/emails/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)
      });
      if (res.ok) {
        if (selectedEmail && selectedEmail.id === id && payload.folder) selectedEmail = null;
        await Promise.all([loadEmails(true), loadStats(), loadMailboxes()]);
        if (!selectedEmail) renderWorkspaceOverview();
      }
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

    let allowRemoteImagesForId = null;

    function hasRemoteImages(rawHtml) {
      if (!rawHtml) return false;
      return /<(?:img|source|video)[^>]+(?:src|srcset)=["']?https?:/i.test(rawHtml) || /url\(\s*["']?https?:/i.test(rawHtml);
    }

    function buildEmailIframeDoc(rawHtml, rawText, allowRemote = false) {
      const bodyContent = rawHtml || `<pre style="white-space:pre-wrap;font-family:sans-serif;">${esc(rawText || '')}</pre>`;
      const csp = allowRemote
        ? "default-src 'none'; style-src 'unsafe-inline'; img-src data: cid: https: http:; font-src data: https:;"
        : "default-src 'none'; style-src 'unsafe-inline'; img-src data: cid:; font-src data:;";
      const imgBlockCss = allowRemote
        ? `img{max-width:100%;height:auto;}`
        : `img{max-width:100%;height:auto;} img[src^="http" i],img[src^="//"]{display:none !important;}`;
      const themeCss = darkReaderFrame
        ? `body{background:#0b101c;color:#e2e8f0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:20px;line-height:1.62;word-break:break-word;} ${imgBlockCss} a{color:#38bdf8;} blockquote{border-left:3px solid #334155;margin:10px 0;padding-left:12px;color:#94a3b8;}`
        : `body{background:#ffffff;color:#0f172a;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:20px;line-height:1.62;word-break:break-word;} ${imgBlockCss} blockquote{border-left:3px solid #cbd5e1;margin:10px 0;padding-left:12px;color:#475569;}`;
      return `<!DOCTYPE html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${csp}"><style>${themeCss}</style></head><body>${bodyContent}</body></html>`;
    }

    function enableRemoteImagesForSelected() {
      if (!selectedEmail) return;
      allowRemoteImagesForId = selectedEmail.id;
      renderSelectedEmailPane();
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
      if (!selectedEmail) { renderWorkspaceOverview(); return; }
      const e = selectedEmail;
      let atts = [];
      let reasons = [];
      let curLbls = [];
      try { atts = JSON.parse(e.attachments_json || '[]'); } catch {}
      try { reasons = JSON.parse(e.risk_reasons_json || '[]'); } catch {}
      try { curLbls = JSON.parse(e.labels_json || '[]'); } catch {}

      let secBannerHtml = '';
      if (e.risk_level === 'critical' || e.risk_level === 'warning') {
        const cls = e.risk_level === 'critical' ? 'critical' : 'warning';
        const title = e.risk_level === 'critical' ? 'Alerta Crítico de Phishing / Falsificação' : 'Atenção: Sinais Suspeitos nesta Mensagem';
        secBannerHtml = `
          <div class="sec-banner ${cls}">
            <div>
              <strong>${title} (Score ${e.risk_score}/100)</strong>
              <ul style="margin:4px 0 0 18px;font-size:12px;">
                ${reasons.map(r => `<li>${esc(r)}</li>`).join('')}
              </ul>
            </div>
            <button class="btn btn-danger" onclick="blockSenderFromEmail('${esc(e.id)}')">Bloquear Remetente + Spam</button>
          </div>
        `;
      }

      let dmarcHtml = '';
      if (e.dmarc_report) {
        const dm = e.dmarc_report;
        dmarcHtml = `
          <div class="dmarc-card">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
              <div>
                <strong style="color:#6ee7b7;">Relatório DMARC Decodificado • ${esc(dm.org_name)}</strong>
                <div style="color:var(--muted);font-size:11.5px;margin-top:2px;">Domínio: <b>${esc(dm.domain)}</b> • Política DNS: <code>p=${esc(dm.policy)}</code> • Volume: <b>${dm.total_messages}</b> e-mail(s)</div>
              </div>
              <span class="pill pill-dmarc" style="font-size:11.5px;padding:4px 10px;">${dm.pass_rate}% Autenticado (SPF/DKIM)</span>
            </div>
            <table class="dmarc-table">
              <thead><tr><th>IP de Origem</th><th>Qtd</th><th>DKIM</th><th>SPF</th><th>Disposição</th></tr></thead>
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

      const attHtml = atts.length ? renderAttachmentsSection(e.id, atts) : '';

      const siblings = e.thread_messages || [];
      const threadHtml = siblings.length > 1 ? `
        <div class="thread-acc">
          <div style="font-size:11px;font-weight:700;color:var(--dim);text-transform:uppercase;letter-spacing:0.06em;">Histórico da Conversa (${siblings.length} mensagens)</div>
          ${siblings.map((s, idx) => {
            const sav = avatarInfo(s.sender || '');
            const isCur = s.id === e.id;
            return `
              <div class="thread-item ${isCur ? 'current' : ''}">
                <div class="thread-item-head" onclick="toggleThreadItem(this.parentElement)">
                  <div style="display:flex;align-items:center;gap:8px;min-width:0;">
                    <span class="mono" style="font-size:10.5px;color:var(--accent);font-weight:700;">#${idx + 1}</span>
                    <strong style="font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(sav.cleanName)}</strong>
                    <span class="pill" style="background:rgba(255,255,255,0.06);color:var(--muted);">${s.folder === 'sent' ? 'Enviado' : 'Entrada'}</span>
                  </div>
                  <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
                    <span class="mono" style="font-size:11px;color:var(--dim);">${esc(fmtDate(s.received_at))}</span>
                    ${!isCur ? `<button type="button" class="btn btn-ghost" style="padding:2px 7px;font-size:10.5px;" onclick="event.stopPropagation();openEmail('${esc(s.id)}')">Abrir</button>` : '<span class="pill pill-dmarc">Atual</span>'}
                  </div>
                </div>
                <div class="thread-item-body">${esc(s.snippet || '(Sem prévia de texto)')}</div>
              </div>
            `;
          }).join('')}
        </div>
      ` : '';

      const moveBackBtn = (e.folder !== 'inbox' && e.folder !== 'sent')
        ? `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'inbox'})">Mover p/ Entrada</button>` : '';
      const delBtn = (e.folder === 'trash')
        ? `<button class="btn btn-danger" onclick="deletePermanent('${esc(e.id)}')">Excluir Definitivo</button>`
        : `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'trash'})">Lixeira</button>`;

      const labelOptions = labels.map(l =>
        `<option value="${esc(l.id)}">${curLbls.includes(l.id) ? '✓ ' : '+ '}${esc(l.name)}</option>`
      ).join('');

      const sndAv = avatarInfo(e.sender || '(desconhecido)');
      const fromParsed = parseAddressList(e.sender)[0] || { name: sndAv.cleanName, email: e.sender || '' };
      const toChips = parseAddressList(e.recipient).map(a =>
        `<span class="addr-chip" title="Clique para copiar ${esc(a.email)}" onclick="copyEmailAddr('${esc(a.email)}')">${esc(a.email)}</span>`
      ).join(' ');
      const ccChips = e.cc ? parseAddressList(e.cc).map(a =>
        `<span class="addr-chip" title="Clique para copiar ${esc(a.email)}" onclick="copyEmailAddr('${esc(a.email)}')">${esc(a.email)}</span>`
      ).join(' ') : '';

      let statusPill = '<span class="pill pill-dmarc">Verificado</span>';
      if (e.risk_level === 'critical') statusPill = '<span class="pill pill-crit">Risco Alto</span>';
      else if (e.risk_level === 'warning') statusPill = '<span class="pill pill-warn">Suspeito</span>';
      else if (e.risk_level === 'dmarc') statusPill = '<span class="pill pill-dmarc">Relatório DMARC</span>';

      const pane = document.getElementById('readPane');
      pane.innerHTML = `
        <div class="read-head">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
            <div style="display:flex;align-items:center;gap:8px;min-width:0;">
              <button class="btn btn-ghost mobile-back-btn" onclick="closeMobileReadPane()">← Voltar</button>
              <h2 style="font-size:17.5px;font-weight:800;letter-spacing:-0.02em;line-height:1.3;color:var(--head-text);">${esc(e.subject || '(Sem assunto)')}</h2>
            </div>
            <div style="display:flex;align-items:center;gap:6px;flex-shrink:0;">
              <button class="btn btn-ghost" onclick="toggleReaderTheme()" title="Alternar fundo claro/escuro do e-mail">${darkReaderFrame ? 'Fundo Claro' : 'Fundo Escuro'}</button>
              <button class="btn btn-ghost btn-icon" onclick="selectedEmail=null;renderWorkspaceOverview();loadEmails(true);" title="Fechar leitura">✕</button>
            </div>
          </div>

          <div class="sender-card">
            <div class="sender-card-left">
              <div class="sender-av-lg" style="background:${sndAv.bg};">${esc(sndAv.initials)}</div>
              <div style="min-width:0;display:flex;flex-direction:column;gap:4px;">
                <div style="display:flex;align-items:center;gap:7px;flex-wrap:wrap;">
                  <strong style="font-size:13.5px;color:var(--head-text);">${esc(fromParsed.name)}</strong>
                  ${fromParsed.email ? `<span class="addr-chip" title="Clique para copiar ${esc(fromParsed.email)}" onclick="copyEmailAddr('${esc(fromParsed.email)}')">${esc(fromParsed.email)}</span>` : ''}
                  ${statusPill}
                </div>
                <div style="font-size:11.5px;color:var(--muted);display:flex;align-items:center;gap:5px;flex-wrap:wrap;">
                  <span>Para:</span> ${toChips || '—'}
                  ${ccChips ? `<span style="margin-left:4px;">• CC:</span> ${ccChips}` : ''}
                </div>
              </div>
            </div>
            <span class="mono" style="font-size:11px;color:var(--dim);white-space:nowrap;">${esc(fmtDate(e.received_at))}</span>
          </div>

          <div class="read-actions">
            <button class="btn btn-primary" onclick="replySelected(false)">Responder</button>
            <button class="btn btn-ai" onclick="aiSummarizeSelected()" id="aiSumBtn">${IC.spark} Resumir IA</button>
            <button class="btn btn-ai" onclick="aiDraftReplySelected()" id="aiRepBtn">${IC.spark} Responder c/ IA</button>
            ${e.folder !== 'archive' ? `<button class="btn btn-ghost" onclick="patchEmail('${esc(e.id)}', {folder:'archive'})">Arquivar</button>` : ''}
            ${moveBackBtn}
            ${delBtn}
            <div class="more-wrap">
              <button type="button" class="btn btn-ghost" onclick="toggleMoreMenu(event)">⋯ Mais</button>
              <div class="more-menu" id="readMoreMenu" onclick="event.stopPropagation()">
                <button type="button" class="more-item" onclick="closeMoreMenu();replySelected(true)">Responder a Todos</button>
                <button type="button" class="more-item" onclick="closeMoreMenu();forwardSelected()">Encaminhar</button>
                <button type="button" class="more-item" onclick="closeMoreMenu();markUnread('${esc(e.id)}')">Marcar como não lido</button>
                <div style="border-top:1px solid var(--border);margin:3px 0;"></div>
                <div style="padding:4px 8px;display:flex;flex-direction:column;gap:5px;">
                  <select class="dark-sel" style="width:100%;" onchange="closeMoreMenu();snoozeSelected(this.value);this.selectedIndex=0;">
                    <option value="">Adiar (Snooze)...</option>
                    <option value="in_3h">Daqui 3 horas</option>
                    <option value="tomorrow_9">Amanhã 09:00</option>
                    <option value="next_week">Próxima semana</option>
                  </select>
                  <select class="dark-sel" style="width:100%;" onchange="closeMoreMenu();toggleLabelOnSelected(this.value);this.selectedIndex=0;">
                    <option value="">Aplicar Etiqueta...</option>
                    ${labelOptions}
                  </select>
                </div>
                ${e.folder !== 'spam' ? `<div style="border-top:1px solid var(--border);margin:3px 0;"></div><button type="button" class="more-item danger" onclick="closeMoreMenu();blockSenderFromEmail('${esc(e.id)}')">Bloquear Remetente / Spam</button>` : ''}
              </div>
            </div>
          </div>
        </div>
        ${secBannerHtml}
        ${(hasRemoteImages(e.body_html) && allowRemoteImagesForId !== e.id) ? `
          <div style="margin:0 18px 10px;padding:9px 13px;border-radius:10px;background:rgba(56,189,248,0.08);border:1px solid rgba(56,189,248,0.24);display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:12px;">
            <span style="color:#cbd5e1;">Imagens externas bloqueadas por padrão para evitar rastreamento de abertura.</span>
            <button class="btn btn-ghost" style="padding:5px 10px;font-size:11.5px;" onclick="enableRemoteImagesForSelected()">Carregar imagens externas</button>
          </div>
        ` : ''}
        <div id="aiSummarySlot"></div>
        ${dmarcHtml}
        ${threadHtml}
        ${attHtml}
        <div class="read-body">
          <iframe class="read-frame" style="background:${darkReaderFrame ? '#0b101c' : '#ffffff'};" sandbox="" srcdoc="${esc(buildEmailIframeDoc(e.body_html, e.body_text, allowRemoteImagesForId === e.id))}"></iframe>
        </div>
      `;
    }

    async function snoozeSelected(preset) {
      if (!selectedEmail || !preset) return;
      const res = await fetch(`/api/emails/${encodeURIComponent(selectedEmail.id)}/snooze`, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({preset})
      });
      if (res.ok) {
        toast('E-mail adiado! Retornará à Entrada no horário escolhido.');
        selectedEmail = null;
        closeMobileReadPane();
        await Promise.all([loadEmails(), loadStats(), loadMailboxes()]);
        renderWorkspaceOverview();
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
        toast(`Remetente ${data.blocked_email} bloqueado e movido para Spam.`);
        selectedEmail = null;
        closeMobileReadPane();
        await Promise.all([loadEmails(), loadStats(), loadMailboxes(), loadContacts()]);
        renderWorkspaceOverview();
      }
    }

    // ================= CO-PILOTO DE IA =================
    async function aiSummarizeSelected() {
      if (!selectedEmail) return;
      const slot = document.getElementById('aiSummarySlot');
      slot.innerHTML = '<div class="ai-card">Analisando e resumindo mensagem com IA...</div>';
      const res = await fetch('/api/ai/assist', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({action: 'summarize', email_id: selectedEmail.id})
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) {
        slot.innerHTML = `<div class="ai-card" style="color:#fca5a5;">${esc(d.error || 'Erro na IA')}</div>`;
        return;
      }
      slot.innerHTML = `
        <div class="ai-card">
          <div style="display:flex;justify-content:space-between;margin-bottom:6px;font-size:11.5px;color:#d8b4fe;">
            <strong>Resumo Executivo IA</strong><span class="mono">${esc(d.provider)}</span>
          </div>
          <div style="white-space:pre-wrap;">${esc(d.result)}</div>
        </div>
      `;
    }

    async function aiDraftReplySelected() {
      if (!selectedEmail) return;
      const btn = document.getElementById('aiRepBtn');
      if (btn) { btn.disabled = true; btn.innerText = 'Gerando...'; }
      try {
        const res = await fetch('/api/ai/assist', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({action: 'reply', email_id: selectedEmail.id, tone: 'profissional e cordial'})
        });
        const d = await res.json().catch(() => ({}));
        if (!res.ok) { toast(d.error || 'Falha na IA'); return; }
        replySelected(false);
        const ed = document.getElementById('composeEditor');
        ed.innerHTML = `<p>${esc(d.result).replace(/\n/g, '<br>')}</p>` + ed.innerHTML;
        toast(`Resposta sugerida por ${d.provider}.`);
      } finally {
        if (btn) { btn.disabled = false; btn.innerHTML = `${IC.spark} Responder c/ IA`; }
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
          toast('Texto revisado pela IA.');
        } else toast(d.error || 'Erro na IA');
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
      toast('Modelo inserido.');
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
      await Promise.all([loadEmails(), loadMailboxes(), loadStats()]);
      renderWorkspaceOverview();
    }

    async function deletePermanent(id) {
      if (!confirm('Excluir esta mensagem permanentemente?')) return;
      await fetch('/api/emails/' + encodeURIComponent(id), {method: 'DELETE'});
      selectedEmail = null;
      closeMobileReadPane();
      await Promise.all([loadEmails(), loadStats()]);
      renderWorkspaceOverview();
      toast('Mensagem excluída.');
    }

    async function markAllRead() {
      await fetch('/api/emails/mark-all-read', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({folder: currentFolder, mailbox_id: currentMailboxId})
      });
      await Promise.all([loadEmails(), loadMailboxes(), loadStats()]);
      if (!selectedEmail) renderWorkspaceOverview();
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
      renderWorkspaceOverview();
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
      if (!m || !m.signature) { toast('Configure uma assinatura para esta caixa em Configurações.'); return; }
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
      document.getElementById('composeTitle').innerText = prefill.title || 'Nova Mensagem';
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

      const mod = document.getElementById('composeModal');
      mod.classList.remove('minimized');
      mod.classList.add('open');
      document.getElementById('composeMinBtn').innerText = '—';
    }

    function toggleMoreMenu(ev) {
      if (ev) ev.stopPropagation();
      const m = document.getElementById('readMoreMenu');
      if (m) m.classList.toggle('open');
    }

    function closeMoreMenu() {
      const m = document.getElementById('readMoreMenu');
      if (m) m.classList.remove('open');
    }
    document.addEventListener('click', () => closeMoreMenu());

    function toggleComposeMinimize() {
      const mod = document.getElementById('composeModal');
      const isMin = mod.classList.toggle('minimized');
      document.getElementById('composeMinBtn').innerText = isMin ? '▢' : '—';
    }

    function openDraftInCompose(draft) {
      openCompose({
        title: 'Editando Rascunho',
        draft_id: draft.id,
        mailbox_id: draft.mailbox_id,
        to: draft.recipient || '',
        cc: draft.cc || '',
        bcc: draft.bcc || '',
        subject: draft.subject === '(Rascunho sem assunto)' ? '' : (draft.subject || ''),
        html: draft.body_html || esc(draft.body_text || '').replace(/\n/g, '<br>')
      });
    }

    function closeCompose() {
      const mod = document.getElementById('composeModal');
      mod.classList.remove('open', 'minimized');
    }

    function replySelected(replyAll = false) {
      if (!selectedEmail) return;
      const replyTarget = selectedEmail.reply_to || selectedEmail.sender;
      const ccVal = (replyAll && selectedEmail.cc) ? selectedEmail.cc : '';
      const subj = /^re:/i.test(selectedEmail.subject || '') ? selectedEmail.subject : ('Re: ' + (selectedEmail.subject || ''));
      const quote = `<br><br><blockquote style="border-left:3px solid #64748b;padding-left:10px;color:#94a3b8;">Em ${esc(fmtDate(selectedEmail.received_at))}, ${esc(selectedEmail.sender)} escreveu:<br>${selectedEmail.body_html || esc(selectedEmail.body_text || '').replace(/\n/g, '<br>')}</blockquote>`;
      openCompose({
        title: replyAll ? 'Responder a Todos' : 'Responder',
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
      openCompose({title: 'Encaminhar Mensagem', mailbox_id: selectedEmail.mailbox_id, subject: subj, html: quote});
    }

    const DANGEROUS_ATT_RE = /\.(exe|bat|cmd|scr|vbs|js|jse|msi|ps1|lnk|iso|hta|html|htm|svg)$/i;
    const DOUBLE_EXT_RE = /\.(pdf|docx?|xlsx?|png|jpg|zip)\.(exe|bat|scr|js|vbs|cmd|ps1|lnk)$/i;

    function classifyAttachment(a) {
      const fn = String(a.filename || 'anexo');
      const ct = String(a.content_type || '').toLowerCase();
      const ext = (fn.includes('.') ? fn.split('.').pop() : '').toUpperCase().slice(0, 5) || 'FILE';
      const isDanger = DANGEROUS_ATT_RE.test(fn) || DOUBLE_EXT_RE.test(fn);
      const isImg = !isDanger && (ct.startsWith('image/') && !ct.includes('svg') || /\.(png|jpe?g|gif|webp)$/i.test(fn));
      const isPdf = !isDanger && (ct === 'application/pdf' || /\.pdf$/i.test(fn));
      const isText = !isDanger && (ct.startsWith('text/') || ct === 'application/json' || ct === 'application/xml' || /\.(txt|csv|json|xml|log|md)$/i.test(fn));
      const isZip = /\.(zip|gz|tar|rar|7z)$/i.test(fn) || ct.includes('zip') || ct.includes('gzip');
      const isDoc = /\.(docx?|xlsx?|pptx?|csv|odt)$/i.test(fn);
      let badgeCls = 'gen';
      if (isDanger) badgeCls = 'risk';
      else if (isPdf) badgeCls = 'pdf';
      else if (isZip) badgeCls = 'zip';
      else if (isDoc || isText) badgeCls = 'doc';
      return { ext, isDanger, isImg, isPdf, isText, canPreview: (isImg || isPdf || isText) && Boolean(a.id), badgeCls };
    }

    function renderAttachmentsSection(emailId, atts) {
      const totalBytes = atts.reduce((acc, x) => acc + Number(x.size || 0), 0);
      const zipBtn = atts.length >= 2
        ? `<a class="btn btn-ghost" style="padding:3.5px 9px;font-size:11px;" href="/api/emails/${encodeURIComponent(emailId)}/attachments.zip">Baixar tudo (.zip)</a>`
        : '';
      const cards = atts.map(a => {
        const info = classifyAttachment(a);
        const dlUrl = a.id ? `/api/attachments/${encodeURIComponent(a.id)}` : '#';
        const inlineUrl = a.id ? `/api/attachments/${encodeURIComponent(a.id)}?inline=1` : '#';
        const clickPrev = info.canPreview
          ? `onclick="openAttPreview('${esc(a.id)}','${esc(a.filename)}','${esc(a.content_type || '')}',${Number(a.size || 0)})"`
          : '';
        const visual = info.isImg && a.id
          ? `<img class="att-thumb" src="${inlineUrl}" alt="${esc(a.filename)}" ${clickPrev}>`
          : `<div class="att-ext ${info.badgeCls}" ${clickPrev}>${info.isDanger ? 'RISCO' : esc(info.ext)}</div>`;
        return `
          <div class="att-card ${info.isDanger ? 'danger' : ''}">
            ${visual}
            <div class="att-info">
              <div class="att-name" title="${esc(a.filename)}">${esc(a.filename)}</div>
              <div class="att-meta">
                <span>${fmtSize(a.size)}</span>
                ${info.isDanger ? '<span style="color:#fca5a5;font-weight:700;">Extensão arriscada</span>' : ''}
              </div>
            </div>
            <div class="att-actions">
              ${info.canPreview ? `<button type="button" class="btn btn-ghost" style="padding:4px 7px;font-size:11px;" ${clickPrev} title="Pré-visualizar">Ver</button>` : ''}
              ${a.id ? `<a class="btn btn-ghost" style="padding:4px 7px;font-size:11px;" href="${dlUrl}" download title="Baixar">↓</a>` : ''}
            </div>
          </div>
        `;
      }).join('');

      return `
        <div class="att-bar">
          <div class="att-bar-head">
            <span><strong>${atts.length} anexo(s)</strong> • ${fmtSize(totalBytes)}</span>
            ${zipBtn}
          </div>
          <div class="att-grid">${cards}</div>
        </div>
      `;
    }

    async function openAttPreview(attId, filename, ctype, size) {
      const info = classifyAttachment({id: attId, filename, content_type: ctype, size});
      const dlUrl = `/api/attachments/${encodeURIComponent(attId)}`;
      const inlineUrl = `${dlUrl}?inline=1`;
      document.getElementById('attPreviewTitle').innerText = filename;
      document.getElementById('attPreviewMeta').innerText = `${ctype || 'arquivo'} • ${fmtSize(size)}`;
      document.getElementById('attPreviewDlBtn').href = dlUrl;
      document.getElementById('attPreviewTabBtn').href = inlineUrl;

      const body = document.getElementById('attPreviewBody');
      if (info.isImg) {
        body.innerHTML = `<img src="${inlineUrl}" alt="${esc(filename)}" style="max-width:100%;max-height:100%;object-fit:contain;padding:12px;">`;
      } else if (info.isPdf) {
        body.innerHTML = `<iframe src="${inlineUrl}" style="width:100%;height:100%;border:none;background:#fff;"></iframe>`;
      } else if (info.isText) {
        body.innerHTML = '<div style="color:var(--muted);font-size:12.5px;">Carregando conteúdo...</div>';
        const r = await fetch(inlineUrl);
        const txt = await r.text();
        body.innerHTML = `<pre class="mono" style="width:100%;height:100%;padding:16px;color:#e2e8f0;white-space:pre-wrap;overflow:auto;align-self:flex-start;">${esc(txt.slice(0, 120000))}</pre>`;
      }
      document.getElementById('attPreviewModal').classList.add('open');
    }

    function closeAttPreview() {
      document.getElementById('attPreviewModal').classList.remove('open');
      document.getElementById('attPreviewBody').innerHTML = '';
    }

    function addFilesToCompose(fileList) {
      const maxTotal = 25 * 1024 * 1024;
      let curTotal = pendingAttachments.reduce((acc, a) => acc + Number(a.size || 0), 0);
      Array.from(fileList || []).forEach(file => {
        if (curTotal + file.size > maxTotal) {
          toast(`Limite de 25 MB excedido ao anexar ${file.name}.`);
          return;
        }
        curTotal += file.size;
        const reader = new FileReader();
        reader.onload = () => {
          const b64 = String(reader.result || '').split(',')[1] || '';
          pendingAttachments.push({filename: file.name, content_type: file.type || 'application/octet-stream', size: file.size, content_base64: b64});
          renderPendingAttachments();
        };
        reader.readAsDataURL(file);
      });
    }

    function handleFileSelect(ev) {
      addFilesToCompose(ev.target.files);
      ev.target.value = '';
    }

    function handleComposeDragOver(ev) {
      ev.preventDefault();
      document.getElementById('composeForm').classList.add('drop-active');
    }
    function handleComposeDragLeave(ev) {
      if (ev.currentTarget === ev.target) {
        document.getElementById('composeForm').classList.remove('drop-active');
      }
    }
    function handleComposeDrop(ev) {
      ev.preventDefault();
      document.getElementById('composeForm').classList.remove('drop-active');
      if (ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files.length) {
        addFilesToCompose(ev.dataTransfer.files);
        toast(`${ev.dataTransfer.files.length} arquivo(s) anexado(s).`);
      }
    }
    function handleComposePaste(ev) {
      const items = (ev.clipboardData && ev.clipboardData.items) || [];
      const pastedFiles = [];
      for (const it of items) {
        if (it.kind === 'file') {
          const f = it.getAsFile();
          if (f) {
            const renamed = new File([f], f.name || `captura-${Date.now()}.png`, {type: f.type || 'image/png'});
            pastedFiles.push(renamed);
          }
        }
      }
      if (pastedFiles.length) {
        ev.preventDefault();
        addFilesToCompose(pastedFiles);
        toast('Print / arquivo colado como anexo.');
      }
    }

    function renderPendingAttachments() {
      const totalBytes = pendingAttachments.reduce((acc, a) => acc + Number(a.size || 0), 0);
      const qEl = document.getElementById('composeAttQuota');
      if (qEl) {
        qEl.innerText = pendingAttachments.length
          ? `${pendingAttachments.length} anexo(s) • ${fmtSize(totalBytes)} / 25 MB`
          : 'Arraste arquivos ou cole prints (Ctrl+V)';
      }
      document.getElementById('composeAttList').innerHTML = pendingAttachments.map((a, idx) => `
        <span class="att-chip">
          ${IC.clip} ${esc(a.filename)} (${fmtSize(a.size)})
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
        toast('Rascunho salvo.');
        await Promise.all([loadStats(), loadEmails(true)]);
      } else toast(d.error || 'Erro ao salvar rascunho');
    }

    async function sendEmail(e) {
      e.preventDefault();
      const btn = document.getElementById('sendBtn');
      const ed = document.getElementById('composeEditor');
      btn.disabled = true;
      btn.innerText = 'Enviando...';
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
        if (!res.ok) { toast(data.error || 'Falha ao enviar'); return; }
        closeCompose();
        toast(data.detail || 'Mensagem enviada com sucesso!');
        await Promise.all([loadStats(), loadContacts(), loadEmails()]);
        if (!selectedEmail) renderWorkspaceOverview();
      } finally {
        btn.disabled = false;
        btn.innerText = 'Enviar Mensagem';
      }
    }

    // ================= CONTATOS =================
    async function openContactsView(el) {
      currentFolder = 'contacts';
      currentLabelId = '';
      selectedEmail = null;
      toggleMobileDrawer(false);
      document.querySelectorAll('[data-folder]').forEach(b => b.classList.remove('active'));
      if (el) el.classList.add('active');
      document.getElementById('folderTitleLbl').innerText = 'Agenda de Contatos';
      document.getElementById('emptyTrashBtn').style.display = 'none';
      document.getElementById('markAllReadBtn').style.display = 'none';
      await loadContacts();

      document.getElementById('emailList').innerHTML = contacts.length ? contacts.map(c => {
        const av = avatarInfo(c.display_name || c.email);
        return `
          <div class="email-row" style="grid-template-columns:34px 1fr;" onclick="openCompose({to: '${esc(c.email)}'})">
            <div class="avatar" style="background:${c.blocked ? '#dc2626' : av.bg};">${c.blocked ? '✕' : esc(av.initials)}</div>
            <div class="email-main">
              <div class="email-top">
                <span class="email-peer-name">${esc(c.display_name || c.email)}</span>
                <button class="btn btn-ghost" style="padding:2px 8px;font-size:11px;" onclick="event.stopPropagation();toggleBlockContact('${esc(c.id)}', ${c.blocked ? 0 : 1})">
                  ${c.blocked ? 'Desbloquear' : 'Bloquear'}
                </button>
              </div>
              <div class="email-snip">${esc(c.email)} • ${c.blocked ? 'Bloqueado (Spam)' : esc(c.source || 'contato')}</div>
            </div>
          </div>
        `;
      }).join('') : '<div style="padding:28px;text-align:center;color:var(--dim);">Nenhum contato salvo.</div>';

      document.getElementById('readPane').innerHTML = `
        <div class="overview-wrap" style="max-width:520px;">
          <div class="ov-bezel">
            <div class="ov-core">
              <h3 style="margin-bottom:6px;font-size:17px;">Adicionar Contato</h3>
              <p style="font-size:12.5px;color:var(--muted);margin-bottom:16px;">Clique em qualquer contato à esquerda para redigir uma mensagem, ou cadastre abaixo.</p>
              <form onsubmit="addContactManual(event)" style="display:grid;gap:10px;">
                <input type="text" id="newCntName" placeholder="Nome completo" style="padding:9px 12px;border-radius:8.5px;background:#05080f;border:1px solid var(--border-strong);color:#fff;outline:none;">
                <input type="email" id="newCntEmail" placeholder="email@dominio.com" required style="padding:9px 12px;border-radius:8.5px;background:#05080f;border:1px solid var(--border-strong);color:#fff;outline:none;">
                <button type="submit" class="btn btn-primary">Salvar Contato</button>
              </form>
            </div>
          </div>
        </div>
      `;
    }

    async function addContactManual(e) {
      e.preventDefault();
      const res = await fetch('/api/contacts', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({display_name: document.getElementById('newCntName').value, email: document.getElementById('newCntEmail').value})
      });
      if (res.ok) { toast('Contato salvo.'); openContactsView(); }
    }

    async function toggleBlockContact(id, blocked) {
      await fetch('/api/contacts/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({blocked})
      });
      toast(blocked ? 'Remetente bloqueado.' : 'Contato desbloqueado.');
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
        {label: 'Escrever novo e-mail', hint: 'C', run: () => openCompose()},
        {label: 'Sincronizar Caixa de Entrada (Resend)', hint: 'Sync', run: () => syncInboundNow()},
        {label: 'Ir para Caixa de Entrada', hint: 'Pasta', run: () => setFolder('inbox', document.querySelector('[data-folder="inbox"]'))},
        {label: 'Ir para Caixa de Envio', hint: 'Pasta', run: () => setFolder('sent', document.querySelector('[data-folder="sent"]'))},
        {label: 'Ir para Rascunhos', hint: 'Pasta', run: () => setFolder('drafts', document.querySelector('[data-folder="drafts"]'))},
        {label: 'Ir para Spam', hint: 'Pasta', run: () => setFolder('spam', document.querySelector('[data-folder="spam"]'))},
        {label: 'Abrir Agenda de Contatos', hint: 'Agenda', run: () => openContactsView(document.querySelector('[data-folder="contacts"]'))},
        {label: 'Alternar tema Claro/Escuro na leitura', hint: 'Visual', run: () => toggleReaderTheme()},
        {label: 'Configurações: Caixas & Assinaturas', hint: 'Admin', run: () => openAdminModal('mailboxes')},
        {label: 'Configurações: Saúde DNS & Domínios', hint: 'Admin', run: () => openAdminModal('domains')},
        {label: 'Configurações: Regras Automáticas', hint: 'Admin', run: () => openAdminModal('rules')},
        {label: 'Configurações: API Keys de Envio', hint: 'Admin', run: () => openAdminModal('apikeys')},
        {label: 'Alterar Minha Senha / Perfil', hint: 'Conta', run: () => openAdminModal('profile')},
      ];
      mailboxes.forEach(m => {
        base.push({label: `Filtrar caixa: ${m.address}`, hint: 'Caixa', run: () => setMailbox(m.id)});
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
      else if (ev.key === '[') { ev.preventDefault(); toggleSidebarCollapse(); }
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
            <button type="submit" class="btn btn-primary">Criar Caixa</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${mailboxes.map(m => `
              <div class="card-row" style="flex-direction:column;align-items:stretch;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                  <div><strong>${esc(m.display_name)}</strong> &lt;<span class="mono" style="color:var(--accent);">${esc(m.address)}</span>&gt;</div>
                  <button class="btn btn-ghost" onclick="saveMailboxSig('${esc(m.id)}')">Salvar Assinatura</button>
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
            <button type="submit" class="btn btn-primary">Adicionar Domínio</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${domains.map(d => `
              <div class="card-row">
                <span><strong>${esc(d.hostname)}</strong> <span style="color:#34d399;font-size:11px;">• ativo</span></span>
                <button class="btn btn-danger" onclick="deleteDomain('${esc(d.id)}')">Remover</button>
              </div>
            `).join('')}
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:4px;">
            <strong style="font-size:12.5px;">Saúde DNS &amp; Entregabilidade (MX / SPF / DKIM / DMARC)</strong>
            <button type="button" class="btn btn-primary" onclick="checkDnsHealthNow()" id="dnsChkBtn">Verificar DNS Agora</button>
          </div>
          <div id="dnsHealthResults" style="display:flex;flex-direction:column;gap:8px;"></div>
          <div class="card-row" style="flex-direction:column;align-items:flex-start;gap:6px;">
            <div>Resend Outbound: <b style="color:${pv.resend_outbound ? '#34d399' : '#f87171'}">${pv.resend_outbound ? 'Ativo' : 'Off'}</b> • Resend Inbound Svix: <b style="color:${pv.resend_webhook_secret ? '#34d399' : '#fbbf24'}">${pv.resend_webhook_secret ? 'Ativo' : 'Secret Padrão'}</b> • Relay Cloudflare: <b style="color:${pv.inbound_webhook_secret ? '#34d399' : '#f87171'}">${pv.inbound_webhook_secret ? 'Ativo' : 'Off'}</b> • IA Gratuita: <b style="color:${pv.ai_copilot ? '#c084fc' : '#94a3b8'}">${pv.ai_copilot ? 'Conectada' : 'Off'}</b></div>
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
                <option value="archive">Mover p/ Arquivo</option>
                <option value="spam">Mover p/ Spam</option>
                <option value="trash">Mover p/ Lixeira</option>
              </select>
              <select id="ruleLabel">
                <option value="">Sem etiqueta extra</option>
                ${labels.map(l => `<option value="${esc(l.id)}">${esc(l.name)}</option>`).join('')}
              </select>
              <label style="font-size:12px;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;">
                <input type="checkbox" class="chk" id="ruleMarkRead"> Marcar lido
              </label>
              <button type="submit" class="btn btn-primary">Criar Regra</button>
            </div>
          </form>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;color:var(--muted);">Regras rodam automaticamente ao receber novos e-mails.</span>
            <button type="button" class="btn btn-ghost" onclick="runRulesNow()">Aplicar na Entrada Agora</button>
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
            <button type="submit" class="btn btn-primary" style="justify-self:start;">Salvar Modelo Rápido</button>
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
            <input type="color" id="lblColor" value="#38bdf8" style="height:38px;padding:3px;background:#05080f;border:1px solid var(--border-strong);border-radius:8px;">
            <button type="submit" class="btn btn-primary">Criar Etiqueta</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${labels.map(l => `
              <div class="card-row">
                <span style="display:inline-flex;align-items:center;gap:8px;"><span class="lbl-dot" style="background:${esc(l.color)};color:${esc(l.color)};"></span><strong>${esc(l.name)}</strong></span>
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
            <button type="submit" class="btn btn-primary">Criar Conta</button>
          </form>
          <form onsubmit="shareMailboxForm(event)" style="display:grid;grid-template-columns:1fr 1fr auto;gap:8px;">
            <select id="shareMboxId">${mailboxes.map(m => `<option value="${esc(m.id)}">${esc(m.address)}</option>`).join('')}</select>
            <select id="shareUserId">${users.map(u => `<option value="${esc(u.id)}">${esc(u.name)} (${esc(u.email)})</option>`).join('')}</select>
            <button type="submit" class="btn btn-ghost">Compartilhar Caixa</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:6px;">
            ${users.map(u => `<div class="card-row"><span><strong>${esc(u.name)}</strong> (${esc(u.email)})</span><span class="badge-muted">${esc(u.role)}</span></div>`).join('')}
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
            <button type="submit" class="btn btn-primary">Gerar Chave</button>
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
            <button type="submit" class="btn btn-primary">Salvar Marca</button>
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
            <button type="submit" class="btn btn-primary">Atualizar Perfil / Senha</button>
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
              <strong>${esc(d.domain)}</strong>
              <span class="pill ${d.score === 100 ? 'pill-dmarc' : 'pill-warn'}">Saúde: ${d.score}/100</span>
            </div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;font-size:11.5px;">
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
      if (res.ok) { toast('Regra criada.'); renderAdminTab('rules'); }
    }

    async function deleteRule(id) {
      await fetch('/api/rules/' + encodeURIComponent(id), {method: 'DELETE'});
      renderAdminTab('rules');
    }

    async function runRulesNow() {
      const res = await fetch('/api/rules/run', {method: 'POST'});
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        toast(`Regras aplicadas em ${d.matched || 0} e-mail(s).`);
        await Promise.all([loadEmails(), loadStats(), loadMailboxes()]);
        if (!selectedEmail) renderWorkspaceOverview();
      }
    }

    async function createTemplateForm(e) {
      e.preventDefault();
      const htmlBody = '<p>' + esc(document.getElementById('tplBody').value).replace(/\n/g, '<br>') + '</p>';
      await fetch('/api/templates', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({title: document.getElementById('tplTitle').value, subject: document.getElementById('tplSubj').value, body_html: htmlBody})
      });
      toast('Modelo salvo.');
      renderAdminTab('templates');
    }
    async function deleteTemplate(id) { await fetch('/api/templates/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('templates'); }

    async function createLabelForm(e) {
      e.preventDefault();
      await fetch('/api/labels', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({name: document.getElementById('lblName').value, color: document.getElementById('lblColor').value})
      });
      toast('Etiqueta criada.');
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
        toast('Perfil atualizado com sucesso.');
      } else toast(d.error || 'Erro ao atualizar perfil');
    }

    async function saveMailboxSig(id) {
      const sig = document.getElementById('sig-' + id).value;
      const res = await fetch('/api/mailboxes/' + encodeURIComponent(id), {
        method: 'PATCH', headers: {'Content-Type':'application/json'}, body: JSON.stringify({signature: sig})
      });
      if (res.ok) { await loadMailboxes(); toast('Assinatura salva.'); }
    }
    async function createDomain(e) {
      e.preventDefault();
      const res = await fetch('/api/domains', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ hostname: document.getElementById('newDomHost').value })
      });
      if (res.ok) { toast('Domínio adicionado.'); renderAdminTab('domains'); loadDomains(); }
    }
    async function deleteDomain(id) { await fetch('/api/domains/' + encodeURIComponent(id), {method: 'DELETE'}); renderAdminTab('domains'); loadDomains(); }
    async function createMailbox(e) {
      e.preventDefault();
      const res = await fetch('/api/mailboxes', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ address: document.getElementById('newBoxAddr').value, display_name: document.getElementById('newBoxName').value, is_shared: true })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) { toast('Caixa criada.'); renderAdminTab('mailboxes'); loadDomains(); } else toast(d.error || 'Erro');
    }
    async function createUser(e) {
      e.preventDefault();
      const res = await fetch('/api/users', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ name: document.getElementById('newUserName').value, email: document.getElementById('newUserEmail').value, password: document.getElementById('newUserPass').value })
      });
      const d = await res.json().catch(() => ({}));
      if (res.ok) { toast('Usuário criado.'); renderAdminTab('team'); } else toast(d.error || 'Erro');
    }
    async function shareMailboxForm(e) {
      e.preventDefault();
      const mid = document.getElementById('shareMboxId').value;
      const uid = document.getElementById('shareUserId').value;
      const res = await fetch(`/api/mailboxes/${encodeURIComponent(mid)}/share`, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({user_id: uid})
      });
      if (res.ok) toast('Acesso liberado.');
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
        rev.innerHTML = `<div>Copie sua chave agora: <code class="mono" style="color:#34d399;user-select:all;">${esc(d.api_key)}</code></div>`;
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
        toast('Marca atualizada.');
      }
    }
    async function logout() { await fetch('/api/logout', {method:'POST'}); window.location.href = '/login'; }

    init();
  </script>
</body>
</html>"""


PRIVACY_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>__BRAND_NAME__ • Política de Privacidade &amp; LGPD</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
    body { background: #090d16; color: #e2e8f0; padding: 32px 20px; line-height: 1.65; }
    .wrap { max-width: 760px; margin: 0 auto; background: #0f1624; border: 1px solid rgba(255,255,255,0.09); border-radius: 16px; padding: 32px; }
    h1 { font-size: 22px; color: #fff; margin-bottom: 8px; }
    h2 { font-size: 15px; color: __BRAND_COLOR__; margin: 22px 0 8px; }
    p, li { font-size: 13.5px; color: #cbd5e1; margin-bottom: 8px; }
    ul { margin-left: 20px; }
    a { color: __BRAND_COLOR__; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Política de Privacidade e Proteção de Dados (LGPD)</h1>
    <p>Controlador: <strong>__BRAND_NAME__</strong> • Última atualização: 2026</p>
    <h2>1. Dados Tratados e Finalidade (LGPD Art. 9º)</h2>
    <p>Este sistema de webmail corporativo trata exclusivamente dados necessários para autenticação, envio, recebimento e segurança de mensagens eletrônicas corporativas (endereços de e-mail, cabeçalhos técnicos SPF/DKIM/DMARC, conteúdo das mensagens e registros de acesso).</p>
    <h2>2. Cookies e Sessão</h2>
    <p>Utilizamos exclusivamente o cookie estritamente necessário <code>sentinel_mail_session</code> (<code>HttpOnly</code>, <code>SameSite=Lax</code>) para manter sua sessão autenticada com segurança. Não utilizamos cookies de rastreamento ou publicidade de terceiros.</p>
    <h2>3. Encarregado pelo Tratamento de Dados — DPO (LGPD Art. 41)</h2>
    <p>Para exercer seus direitos de acesso, correção, portabilidade ou eliminação de dados pessoais, entre em contato diretamente com nosso Encarregado de Dados (DPO):</p>
    <ul>
      <li>E-mail do DPO: <a href="mailto:dpo@sentineldns.net">dpo@sentineldns.net</a></li>
      <li>Reporte de Segurança (RFC 9116): <a href="mailto:security@sentineldns.net">security@sentineldns.net</a></li>
    </ul>
    <p style="margin-top:20px;"><a href="/login">← Voltar ao Login</a></p>
  </div>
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


def render_privacy_html(brand_name: str | None = None, brand_color: str | None = None) -> str:
    b_name = html.escape(brand_name or os.getenv("BRAND_NAME", "Sentinel Mail"))
    b_color = html.escape(brand_color or os.getenv("BRAND_COLOR", "#38bdf8"))
    return PRIVACY_TEMPLATE.replace("__BRAND_NAME__", b_name).replace("__BRAND_COLOR__", b_color)
