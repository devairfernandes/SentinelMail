<div align="center">

<img src="./assets/hero-sentinelmail.svg" alt="SentinelMail — Self-Hosted Corporate Webmail" width="100%" />

<br/>

[![Release](https://img.shields.io/github/v/release/devairfernandes/SentinelMail?style=for-the-badge&color=10b981&label=Release)](https://github.com/devairfernandes/SentinelMail/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8?style=for-the-badge)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-10b981?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Starlette](https://img.shields.io/badge/Starlette-SQLite-818cf8?style=for-the-badge)](https://www.starlette.io/)

**Webmail corporativo self-hosted, leve e completo em Python (Starlette + SQLite) com suporte a múltiplos domínios, caixas compartilhadas, Escudo Anti-Phishing/BEC, Leitor Visual de DMARC, Saúde DNS, Co-Piloto de IA Gratuita e PWA instalável.**

</div>

---

## 📸 Interface & Recursos Visuais

### Workspace Dark Mode + Leitor Visual de DMARC & Chips FTS5
<img src="./assets/screen-workspace-dark.png" alt="SentinelMail Workspace Dark Mode e Leitor DMARC" width="100%" />

<details>
<summary><b>Ver mais telas: Modo Claro (Light Mode) e Portal de Login Corporativo</b></summary>
<br/>

#### Modo Claro (Light Mode) & Cabeçalho Card
<img src="./assets/screen-workspace-light.png" alt="SentinelMail Workspace Light Mode" width="100%" />

#### Portal de Login & Simulador Anti-Phishing
<img src="./assets/screen-login.png" alt="SentinelMail Portal de Login" width="100%" />

</details>

---

## 🧠 Arquitetura do Fluxo de E-mail

```mermaid
flowchart LR
    IN["📥 Resend Webhook / Cloudflare Email Routing"] --> DB["🗄️ SQLite + Anexos"]
    DB --> SHIELD["🛡️ Escudo Anti-Phishing / BEC & DMARC XML"]
    SHIELD --> UI["💻 Webmail PWA (Ctrl+K, Snooze, Threads)"]
    UI --> AI["🤖 Co-Piloto Multi-LLM (Groq / OpenRouter / Gemini)"]
    UI --> OUT["📤 Resend API / SMTP Outbound"]
    API["🔌 POST /api/v1/send (Bearer SHA-256)"] --> OUT
```

---

## ✨ Recursos Principais

- **📥 Entrada & 📤 Saída Completas:**
  - Recebimento via **Resend Inbound Webhook** (validação Svix `whsec_...`), **Cloudflare Email Routing Worker** (`HMAC-SHA256` v1/v2) e sincronização manual.
  - Envio via **Resend API** ou **SMTP** com suporte a `CC`, `CCO`, `Reply-To`, múltiplos anexos e assinatura automática por caixa.
- **🛡️ Segurança & Entregabilidade:**
  - **Escudo Anti-Phishing/BEC:** detecta domínios sósias da sua marca, `Reply-To` divergente e iscas financeiras, com bloqueio de remetente em 1 clique.
  - **Leitor Visual DMARC:** decodifica anexos `.xml`, `.zip` e `.gz` em tabela visual com `%` de autenticação **SPF/DKIM** e IPs de origem.
  - **Saúde DNS:** verificação ao vivo de **MX, SPF, DKIM e DMARC** via DNS-over-HTTPS.
- **⚡ Produtividade & IA:**
  - **Co-Piloto Multi-LLM (Grátis):** resumir e-mails, gerar resposta pronta e revisar rascunhos usando Groq, OpenRouter (`:free`), Gemini ou NVIDIA NIM.
  - **Pastas & Organização:** Entrada, Favoritos, Rascunhos, Adiados (*Snooze*), Caixa de Envio, Arquivo, Spam, Lixeira, Etiquetas coloridas e Modelos Rápidos.
  - **UX Moderna:** Paleta de comandos (`Ctrl + K`), atalhos de teclado (`c`, `j`/`k`, `r`, `e`, `#`), ações em lote e **PWA instalável** para Desktop e Mobile.
- **🔌 API Transacional (`POST /api/v1/send`):**
  - Autenticação via `Authorization: Bearer <API_KEY>` (`SHA-256`) para integrar sistemas externos.

---

## 🚀 Instalação Rápida

```bash
git clone https://github.com/devairfernandes/SentinelMail.git
cd SentinelMail

python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows:
# .\venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
# Edite o .env com suas chaves e credenciais iniciais

python app.py
```

Acesse `http://localhost:3457` (ou exponha via proxy reverso Nginx / Cloudflare Tunnel).

---

## 🧪 Testes

```bash
python -m unittest discover -s tests -v
```

---

## 📁 Estrutura do Projeto

```text
SentinelMail/
├── app.py                      # Servidor Starlette, rotas Webmail, Webhooks & API v1
├── db.py                       # Camada SQLite, caixas, threads, regras, etiquetas e API keys
├── mail_transport.py           # Envio/recebimento via Resend, SMTP & Cloudflare Routing
├── security_ai.py              # Escudo Anti-Phishing/BEC, parser DMARC XML, DNS Health & IA
├── ui.py                       # Interface Webmail PWA completa + atalhos + paleta Ctrl+K
├── tests/test_sentinel_mail.py # Suíte de testes automatizados
└── .github/workflows/ci.yml    # CI GitHub Actions (py_compile + unittest)
```

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](./LICENSE) para mais detalhes.

---

## Apoie o projeto ☕

Se o **SentinelMail** te ajudou ou economizou tempo, considere apoiar a evolução contínua do projeto via **PIX**:

<p align="left">
  <img src="./assets/pix-qr.png" alt="QR Code PIX — contato@sentineldns.net" width="210" />
</p>

- **Chave PIX (e-mail):** `contato@sentineldns.net`
- **Favorecido:** Devair Fernandes

**PIX Copia e Cola:**

```text
00020126660014br.gov.bcb.pix0123contato@sentineldns.net0217Apoio Open Source5204000053039865802BR5916DEVAIR FERNANDES6006BRASIL62070503***6304E6AC
```
