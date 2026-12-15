"""Parser RFC5322/MIME com anexos, verificação Cloudflare Relay/Svix e envio Resend/SMTP."""

from __future__ import annotations

import base64
import email
import email.utils
import hashlib
import hmac
import html as html_lib
import os
import smtplib
import time
from email import policy
from email.message import EmailMessage
from typing import Any, Mapping
from urllib.parse import urlparse

import httpx


def _split_addresses(val: str | list[str] | None) -> list[str]:
    if not val:
        return []
    if isinstance(val, list):
        items: list[str] = []
        for entry in val:
            items.extend(_split_addresses(str(entry)))
        return items
    parsed = email.utils.getaddresses([val])
    out: list[str] = []
    for name, addr in parsed:
        addr = (addr or "").strip()
        if not addr:
            continue
        out.append(email.utils.formataddr((name, addr)) if name else addr)
    return out


def parse_raw_email_bytes(
    raw_bytes: bytes,
    fallback_sender: str = "",
    fallback_recipient: str = "",
) -> dict[str, Any]:
    """Extrai cabeçalhos, texto, HTML, inline CIDs e anexos binários de um e-mail RFC5322."""
    msg = email.message_from_bytes(raw_bytes or b"", policy=policy.default)
    sender = str(msg.get("from") or fallback_sender or "").strip()
    recipient = str(msg.get("to") or fallback_recipient or "").strip()
    cc = str(msg.get("cc") or "").strip()
    reply_to = str(msg.get("reply-to") or "").strip()
    in_reply_to = str(msg.get("in-reply-to") or "").strip()
    subject = str(msg.get("subject") or "(Sem assunto)").strip()
    message_id = str(msg.get("message-id") or "").strip() or None

    body_html = ""
    body_text = ""
    attachments: list[dict[str, Any]] = []
    inline_cids: dict[str, str] = {}

    if msg.is_multipart():
        for part in msg.walk():
            if part.is_multipart():
                continue
            disp = str(part.get_content_disposition() or "").lower()
            ctype = str(part.get_content_type() or "application/octet-stream").lower()
            filename = part.get_filename()
            cid = str(part.get("content-id") or "").strip().strip("<>")

            if disp == "attachment" or filename or (cid and not ctype.startswith("text/")):
                payload = part.get_payload(decode=True) or b""
                if cid and ctype.startswith("image/") and len(payload) <= 2 * 1024 * 1024:
                    b64 = base64.b64encode(payload).decode("ascii")
                    inline_cids[cid] = f"data:{ctype};base64,{b64}"
                attachments.append(
                    {
                        "filename": filename or (f"inline-{cid}" if cid else "anexo"),
                        "content_type": ctype,
                        "size": len(payload),
                        "content_id": cid or None,
                        "data": payload,
                    }
                )
                continue

            try:
                content = str(part.get_content() or "")
            except Exception:
                raw_part = part.get_payload(decode=True) or b""
                content = raw_part.decode("utf-8", errors="replace")

            if ctype == "text/html" and not body_html:
                body_html = content
            elif ctype == "text/plain" and not body_text:
                body_text = content
    else:
        ctype = str(msg.get_content_type() or "text/plain").lower()
        disp = str(msg.get_content_disposition() or "").lower()
        filename = msg.get_filename()
        if disp == "attachment" or filename or not ctype.startswith("text/"):
            payload = msg.get_payload(decode=True) or b""
            ext = ".zip" if "zip" in ctype else (".gz" if "gzip" in ctype else ".bin")
            fname = filename or f"relatorio{ext}"
            attachments.append(
                {
                    "filename": fname,
                    "content_type": ctype,
                    "size": len(payload),
                    "content_id": None,
                    "data": payload,
                }
            )
            body_text = f"Arquivo anexo recebido: {fname}"
        else:
            try:
                content = str(msg.get_content() or "")
            except Exception:
                raw_part = msg.get_payload(decode=True) or b""
                content = raw_part.decode("utf-8", errors="replace")
            if ctype == "text/html":
                body_html = content
            else:
                body_text = content

    if body_html and inline_cids:
        for cid, data_uri in inline_cids.items():
            body_html = body_html.replace(f"cid:{cid}", data_uri)

    if not body_html and body_text:
        body_html = f"<pre style='white-space:pre-wrap;font-family:sans-serif;'>{html_lib.escape(body_text)}</pre>"

    return {
        "sender": sender,
        "recipient": recipient,
        "cc": cc,
        "reply_to": reply_to,
        "in_reply_to": in_reply_to,
        "subject": subject,
        "message_id": message_id,
        "body_text": body_text,
        "body_html": body_html,
        "attachments": attachments,
    }


def parse_raw_email(raw_email: str, fallback_sender: str = "", fallback_recipient: str = "") -> dict[str, Any]:
    return parse_raw_email_bytes(
        (raw_email or "").encode("utf-8", errors="replace"),
        fallback_sender=fallback_sender,
        fallback_recipient=fallback_recipient,
    )


def verify_mailflare_relay_signature(
    raw_bytes: bytes,
    headers: Mapping[str, str],
    secret: str,
    max_age_seconds: int = 300,
) -> bool:
    """Verifica assinatura HMAC-SHA256 v1 ou v2 do Worker Cloudflare Email Routing."""
    if not secret:
        return False
    lower_hdrs = {k.lower(): v for k, v in headers.items()}
    sig = (lower_hdrs.get("x-mailflare-signature") or "").strip().lower()
    if not sig:
        return False
    from_h = lower_hdrs.get("x-mailflare-from") or ""
    to_h = lower_hdrs.get("x-mailflare-to") or ""
    ts_h = (lower_hdrs.get("x-mailflare-timestamp") or "").strip()
    hdr_map = lower_hdrs.get("x-mailflare-headers") or "{}"

    if ts_h:
        try:
            ts_val = int(ts_h)
        except ValueError:
            return False
        if abs(int(time.time()) - ts_val) > max_age_seconds:
            return False
        prefix = f"v2\n{ts_h}\n{from_h}\n{to_h}\n{hdr_map}\n".encode("utf-8")
    else:
        prefix = f"{from_h}\n{to_h}\n".encode("utf-8")

    expected = hmac.new(secret.encode("utf-8"), prefix + raw_bytes, hashlib.sha256).hexdigest().lower()
    return hmac.compare_digest(expected, sig)


def verify_svix_signature(
    raw_body: bytes,
    headers: Mapping[str, str],
    webhook_secret: str,
    max_age_seconds: int = 300,
) -> bool:
    """Verifica assinatura Svix (whsec_...) usada pelos webhooks Inbound da Resend."""
    sec = (webhook_secret or "").strip()
    if not sec:
        return False
    if sec.startswith("whsec_"):
        sec = sec[6:]
    try:
        padded = sec + "=" * (-len(sec) % 4)
        key_bytes = base64.b64decode(padded)
    except Exception:
        return False

    lower_hdrs = {k.lower(): v for k, v in headers.items()}
    svix_id = (lower_hdrs.get("svix-id") or "").strip()
    svix_ts = (lower_hdrs.get("svix-timestamp") or "").strip()
    svix_sig = (lower_hdrs.get("svix-signature") or "").strip()
    if not svix_id or not svix_ts or not svix_sig:
        return False

    try:
        ts_int = int(svix_ts)
    except ValueError:
        return False
    if abs(int(time.time()) - ts_int) > max_age_seconds:
        return False

    signed_payload = f"{svix_id}.{svix_ts}.".encode("utf-8") + raw_body
    expected_b64 = base64.b64encode(hmac.new(key_bytes, signed_payload, hashlib.sha256).digest()).decode("ascii")

    for part in svix_sig.split(" "):
        part = part.strip()
        if part.startswith("v1,"):
            candidate = part[3:].strip()
            if hmac.compare_digest(candidate, expected_b64):
                return True
    return False


def fetch_resend_received_email(email_id: str, api_key: str | None = None) -> dict[str, Any]:
    """Busca e-mail recebido na API Receiving da Resend e baixa o RFC5322 bruto quando disponível."""
    key = (api_key or os.getenv("RESEND_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("RESEND_API_KEY não configurada.")

    with httpx.Client(timeout=20.0) as client:
        r = client.get(
            f"https://api.resend.com/emails/receiving/{email_id}",
            headers={"Authorization": f"Bearer {key}"},
        )
        r.raise_for_status()
        meta = r.json()

        raw_info = meta.get("raw") or {}
        download_url = raw_info.get("download_url") if isinstance(raw_info, dict) else None
        parsed: dict[str, Any]
        if download_url:
            raw_resp = client.get(download_url)
            raw_resp.raise_for_status()
            parsed = parse_raw_email_bytes(
                raw_resp.content,
                fallback_sender=str(meta.get("from") or ""),
                fallback_recipient=", ".join(meta.get("to") or []) if isinstance(meta.get("to"), list) else str(meta.get("to") or ""),
            )
        else:
            to_val = meta.get("to") or []
            cc_val = meta.get("cc") or []
            parsed = {
                "sender": str(meta.get("from") or ""),
                "recipient": ", ".join(to_val) if isinstance(to_val, list) else str(to_val),
                "cc": ", ".join(cc_val) if isinstance(cc_val, list) else str(cc_val),
                "reply_to": ", ".join(meta.get("reply_to") or []) if isinstance(meta.get("reply_to"), list) else str(meta.get("reply_to") or ""),
                "in_reply_to": "",
                "subject": str(meta.get("subject") or "(Sem assunto)"),
                "message_id": meta.get("message_id"),
                "body_text": str(meta.get("text") or ""),
                "body_html": str(meta.get("html") or ""),
                "attachments": [],
            }
            if not parsed["body_html"] and parsed["body_text"]:
                parsed["body_html"] = f"<pre style='white-space:pre-wrap;font-family:sans-serif;'>{html_lib.escape(parsed['body_text'])}</pre>"

        all_rcpts: list[str] = []
        for field in ("to", "cc", "bcc"):
            v = meta.get(field)
            if isinstance(v, list):
                all_rcpts.extend(str(x) for x in v if x)
            elif isinstance(v, str) and v.strip():
                all_rcpts.extend(_split_addresses(v))
        if not all_rcpts and parsed.get("recipient"):
            all_rcpts = _split_addresses(parsed["recipient"])

        parsed["resend_id"] = str(meta.get("id") or email_id)
        parsed["recipients"] = all_rcpts
        parsed["created_at"] = meta.get("created_at")
        return parsed


def list_resend_received_emails(limit: int = 25, api_key: str | None = None) -> list[dict[str, Any]]:
    """Lista os e-mails recebidos recentemente na API Receiving da Resend para sincronização sob demanda."""
    key = (api_key or os.getenv("RESEND_API_KEY") or "").strip()
    if not key:
        return []
    with httpx.Client(timeout=20.0) as client:
        r = client.get(
            f"https://api.resend.com/emails/receiving?limit={max(1, min(limit, 100))}",
            headers={"Authorization": f"Bearer {key}"},
        )
        if r.status_code >= 400:
            return []
        body = r.json()
        data = body.get("data") if isinstance(body, dict) else None
        return data if isinstance(data, list) else []


def get_resend_accounts() -> list[dict[str, Any]]:
    """Carrega pool de contas Resend a partir de RESEND_API_KEY e RESEND_API_KEY_2..5."""
    accounts: list[dict[str, Any]] = []
    k1 = os.getenv("RESEND_API_KEY", "").strip()
    if k1:
        d1 = [x.strip().lower() for x in os.getenv("RESEND_DOMAINS", "").split(",") if x.strip()]
        accounts.append({"name": "Resend #1", "api_key": k1, "domains": d1, "fallback_domain": d1[0] if d1 else ""})

    for idx in range(2, 10):
        kn = os.getenv(f"RESEND_API_KEY_{idx}", "").strip()
        if not kn:
            continue
        raw_doms = os.getenv(f"RESEND_DOMAIN_{idx}", "") or os.getenv(f"RESEND_DOMAINS_{idx}", "")
        dn = [x.strip().lower() for x in raw_doms.split(",") if x.strip()]
        accounts.append(
            {
                "name": f"Resend #{idx}",
                "api_key": kn,
                "domains": dn,
                "fallback_domain": dn[0] if dn else "",
            }
        )
    return accounts


def get_resend_pool_status() -> dict[str, Any]:
    accs = get_resend_accounts()
    return {
        "accounts_count": len(accs),
        "estimated_daily_limit": len(accs) * 100,
        "accounts": [
            {"name": a["name"], "domains": a["domains"], "prefix": a["api_key"][:8] + "..."}
            for a in accs
        ],
    }


def _rewrite_from_for_domain(from_addr: str, target_domain: str) -> tuple[str, str]:
    """Reescreve From para um domínio verificado na conta de failover mantendo Display Name e retornando o email original."""
    disp, addr = email.utils.parseaddr(from_addr or "")
    addr = (addr or "").strip().lower()
    local_part = addr.split("@", 1)[0] if "@" in addr else "noreply"
    new_addr = f"{local_part}@{target_domain}"
    new_from = email.utils.formataddr((disp or local_part, new_addr))
    return new_from, addr


def send_outbound_email(
    from_addr: str,
    to_addr: str | list[str],
    subject: str,
    body_html: str,
    body_text: str = "",
    cc: str | list[str] = "",
    bcc: str | list[str] = "",
    reply_to: str = "",
    in_reply_to: str = "",
    attachments: list[dict[str, Any]] | None = None,
) -> tuple[bool, str]:
    """Envia e-mail com pool multi-conta Resend (roteamento por domínio + failover automático em 429) ou SMTP."""
    accounts = get_resend_accounts()
    smtp_url = os.getenv("SMTP_URL", "").strip()

    to_list = _split_addresses(to_addr)
    cc_list = _split_addresses(cc)
    bcc_list = _split_addresses(bcc)
    if not to_list:
        return False, "Destinatário (Para) inválido ou vazio."

    norm_attachments: list[dict[str, Any]] = []
    for att in attachments or []:
        fname = str(att.get("filename") or "anexo").strip() or "anexo"
        ctype = str(att.get("content_type") or "application/octet-stream").strip()
        raw_bytes: bytes = b""
        if isinstance(att.get("data"), (bytes, bytearray)):
            raw_bytes = bytes(att["data"])
        elif att.get("content_base64"):
            try:
                raw_bytes = base64.b64decode(att["content_base64"])
            except Exception:
                raw_bytes = b""
        elif att.get("content"):
            try:
                raw_bytes = base64.b64decode(att["content"])
            except Exception:
                raw_bytes = str(att["content"]).encode("utf-8")
        if raw_bytes:
            norm_attachments.append({"filename": fname, "content_type": ctype, "data": raw_bytes})

    if accounts:
        _, orig_email = email.utils.parseaddr(from_addr or "")
        orig_dom = orig_email.split("@", 1)[1].lower() if "@" in orig_email else ""

        # Ordena pool: conta que possui exatamente orig_dom vai primeiro; demais entram como failover
        ordered: list[tuple[dict[str, Any], bool]] = []
        for acc in accounts:
            if orig_dom and orig_dom in acc["domains"]:
                ordered.append((acc, False))
        for acc in accounts:
            if not any(a[0]["name"] == acc["name"] for a in ordered):
                # Conta sem domains definidos (ex: conta principal default) tenta direto primeiro se for #1
                needs_rewrite = bool(acc["domains"] and orig_dom not in acc["domains"])
                ordered.append((acc, needs_rewrite))

        last_err = ""
        for idx, (acc, needs_rewrite) in enumerate(ordered):
            send_from = from_addr
            send_reply_to = reply_to
            if needs_rewrite and acc["fallback_domain"]:
                send_from, orig_clean = _rewrite_from_for_domain(from_addr, acc["fallback_domain"])
                if not send_reply_to and orig_clean:
                    send_reply_to = orig_clean

            payload: dict[str, Any] = {
                "from": send_from,
                "to": to_list,
                "subject": subject or "(Sem assunto)",
                "html": body_html or f"<pre>{html_lib.escape(body_text)}</pre>",
            }
            if body_text:
                payload["text"] = body_text
            if cc_list:
                payload["cc"] = cc_list
            if bcc_list:
                payload["bcc"] = bcc_list
            if send_reply_to:
                payload["reply_to"] = send_reply_to
            if in_reply_to:
                payload["headers"] = {"In-Reply-To": in_reply_to, "References": in_reply_to}
            if norm_attachments:
                payload["attachments"] = [
                    {
                        "filename": a["filename"],
                        "content": base64.b64encode(a["data"]).decode("ascii"),
                    }
                    for a in norm_attachments
                ]

            try:
                with httpx.Client(timeout=25.0) as client:
                    r = client.post(
                        "https://api.resend.com/emails",
                        headers={"Authorization": f"Bearer {acc['api_key']}", "Content-Type": "application/json"},
                        json=payload,
                    )
                if 200 <= r.status_code < 300:
                    rid = r.json().get("id", "ok")
                    via_note = f"failover {acc['name']}" if idx > 0 else acc["name"]
                    return True, f"Enviado via {via_note} ({rid})"
                last_err = f"{acc['name']} HTTP {r.status_code}: {r.text[:160]}"
                # Em 429 (cota diária), 403 ou 5xx, tenta próxima conta do pool
                if r.status_code in (429, 403, 500, 502, 503, 504):
                    continue
                if not smtp_url:
                    return False, last_err
            except Exception as e:
                last_err = f"Erro {acc['name']}: {e}"
                continue

        if not smtp_url:
            return False, last_err or "Falha em todas as contas Resend."

    if smtp_url:
        try:
            parsed = urlparse(smtp_url)
            host = parsed.hostname or ""
            port = parsed.port or (465 if parsed.scheme == "smtps" else 587)
            msg = EmailMessage()
            msg["From"] = from_addr
            msg["To"] = ", ".join(to_list)
            if cc_list:
                msg["Cc"] = ", ".join(cc_list)
            if reply_to:
                msg["Reply-To"] = reply_to
            if in_reply_to:
                msg["In-Reply-To"] = in_reply_to
                msg["References"] = in_reply_to
            msg["Subject"] = subject or "(Sem assunto)"
            msg.set_content(body_text or "Visualize em cliente compatível com HTML.")
            if body_html:
                msg.add_alternative(body_html, subtype="html")

            for a in norm_attachments:
                maintype, _, subtype = a["content_type"].partition("/")
                msg.add_attachment(
                    a["data"],
                    maintype=maintype or "application",
                    subtype=subtype or "octet-stream",
                    filename=a["filename"],
                )

            envelope_rcpts = [email.utils.parseaddr(x)[1] for x in (to_list + cc_list + bcc_list) if email.utils.parseaddr(x)[1]]
            if parsed.scheme == "smtps":
                with smtplib.SMTP_SSL(host, port, timeout=20) as srv:
                    if parsed.username and parsed.password:
                        srv.login(parsed.username, parsed.password)
                    srv.send_message(msg, to_addrs=envelope_rcpts or None)
            else:
                with smtplib.SMTP(host, port, timeout=20) as srv:
                    srv.starttls()
                    if parsed.username and parsed.password:
                        srv.login(parsed.username, parsed.password)
                    srv.send_message(msg, to_addrs=envelope_rcpts or None)
            return True, f"Enviado via SMTP ({host})"
        except Exception as e:
            return False, f"Erro SMTP: {e}"

    return False, "Nenhum provedor de saída configurado (defina RESEND_API_KEY ou SMTP_URL no .env)."
