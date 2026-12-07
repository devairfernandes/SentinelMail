# ✉️ SentinelMail

Webmail corporativo self-hosted, leve e completo em **Python (Starlette + SQLite)** com suporte a múltiplos domínios, caixas compartilhadas, **Escudo Anti-Phishing/BEC**, **Leitor Visual de Relatórios DMARC**, **Co-Piloto de IA Gratuita**, **Regras Automáticas**, **Adiar (Snooze)**, **Saúde DNS** e **PWA instalável**.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)

---

## ✨ Recursos Principais

- **📥 Entrada & 📤 Saída Completas:**
  - Recebimento via **Resend Inbound Webhook** (validação Svix `whsec_...`), **Cloudflare Email Routing Worker** (`HMAC-SHA256` v1/v2) e botão de sincronização manual.
  - Envio via **Resend API** ou **SMTP** com suporte a `CC`, `CCO`, `Reply-To`, múltiplos anexos e assinatura automática por caixa.
- **🛡️ Segurança & Entregabilidade:**
  - **Escudo Anti-Phishing/BEC:** detecta domínios sósias da sua marca, `Reply-To` divergente e iscas financeiras, com bloqueio de remetente em 1 clique.
  - **Leitor DMARC:** decodifica anexos `.xml`, `.zip` e `.gz` em tabela visual com `%` de autenticação **SPF/DKIM** e IPs de origem.
  - **Saúde DNS:** verificação ao vivo de **MX, SPF, DKIM e DMARC** via DNS-over-HTTPS.
- **⚡ Produtividade & IA:**
  - **Co-Piloto Multi-LLM (Grátis):** resumir e-mails, gerar resposta pronta e revisar rascunhos usando Groq, OpenRouter (`:free`), Gemini ou NVIDIA NIM.
  - **Pastas & Organização:** Entrada, Favoritos, Rascunhos, Adiados (*Snooze*), Caixa de Envio, Arquivo, Spam, Lixeira, Etiquetas coloridas e Modelos Rápidos.
  - **UX Moderna:** Paleta de comandos (`Ctrl + K`), atalhos de teclado (`c`, `j`/`k`, `r`, `e`, `#`), ações em lote e **PWA instalável** para Desktop e Mobile.
- **🔌 API Transacional (`POST /api/v1/send`):**
  - Autenticação via `Authorization: Bearer <API_KEY>` (SHA-256) para integrar sistemas externos.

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

Acesse `http://localhost:3457` (ou configure um proxy reverso Nginx/Cloudflare Tunnel).

---

## 🧪 Testes

```bash
python -m unittest discover -s tests -v
```

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE) para mais detalhes.
