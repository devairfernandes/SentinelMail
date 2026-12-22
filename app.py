"""Servidor Starlette/Uvicorn do SentinelMail v3.0 (Webmail Pro/Team, Escudo Anti-Phishing, DMARC, IA e PWA)."""

from __future__ import annotations

import base64
import email.utils
import hashlib
import hmac
import io
import json
import os
import re
import uuid
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import uvicorn
from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.gzip import GZipMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import Route

import db
import mail_transport
import security_ai
import ui

load_dotenv(Path(__file__).resolve().parent / ".env")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        resp = await call_next(request)
        resp.headers["X-Frame-Options"] = "SAMEORIGIN"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        resp.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data: https: blob:; "
            "connect-src 'self'; "
            "frame-src 'self' blob: data:; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )
        return resp


def _current_user(request: Request, conn) -> dict | None:
    tok = request.cookies.get("sentinel_mail_session", "")
    uid = db.verify_session(tok)
    if not uid:
        return None
    row = conn.execute("SELECT id, email, name, role, created_at FROM users WHERE id = ?", (uid,)).fetchone()
    return dict(row) if row else None


def _bearer_token(request: Request) -> str:
    auth_hdr = (request.headers.get("authorization") or "").strip()
    if auth_hdr.lower().startswith("bearer "):
        return auth_hdr[7:].strip()
    return ""


async def home_page(request: Request):
    with db.get_conn() as conn:
        if not _current_user(request, conn):
            return RedirectResponse("/login", status_code=302)
        branding = db.get_branding(conn)
    return HTMLResponse(ui.render_app_html(brand_name=branding["brand_name"], brand_color=branding["brand_color"]))


async def login_page(request: Request):
    with db.get_conn() as conn:
        branding = db.get_branding(conn)
    return HTMLResponse(ui.render_login_html(brand_name=branding["brand_name"], brand_color=branding["brand_color"]))


async def health_route(request: Request):
    return JSONResponse({"status": "online", "service": "SentinelMail", "version": "3.1.0"})


async def privacy_page(request: Request):
    with db.get_conn() as conn:
        branding = db.get_branding(conn)
    return HTMLResponse(ui.render_privacy_html(brand_name=branding["brand_name"], brand_color=branding["brand_color"]))


async def security_txt_route(request: Request):
    body = (
        "Contact: mailto:security@sentineldns.net\n"
        "Contact: mailto:dpo@sentineldns.net\n"
        "Expires: 2027-12-31T23:59:59.000Z\n"
        "Preferred-Languages: pt-BR, en\n"
        "Canonical: https://mail.sentineldns.net/.well-known/security.txt\n"
    )
    return Response(content=body, media_type="text/plain; charset=utf-8")


async def manifest_route(request: Request):
    with db.get_conn() as conn:
        branding = db.get_branding(conn)
    return JSONResponse(
        {
            "name": branding["brand_name"],
            "short_name": branding["brand_name"][:18],
            "description": "Webmail corporativo seguro com Escudo Anti-Phishing e IA integrada",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#090d16",
            "theme_color": "#090d16",
            "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"}],
        }
    )


async def icon_svg_route(request: Request):
    with db.get_conn() as conn:
        color = db.get_branding(conn)["brand_color"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
      <rect width="128" height="128" rx="28" fill="#090d16"/>
      <rect x="8" y="8" width="112" height="112" rx="22" fill="none" stroke="{color}" stroke-opacity="0.35" stroke-width="3"/>
      <path d="M26 40h76a6 6 0 0 1 6 6v40a6 6 0 0 1-6 6H26a6 6 0 0 1-6-6V46a6 6 0 0 1 6-6z" fill="#111827" stroke="{color}" stroke-width="5"/>
      <path d="M22 44l42 29 42-29" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""
    return Response(content=svg, media_type="image/svg+xml")


async def sw_js_route(request: Request):
    js = """self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.openWindow('/'));
});
"""
    return Response(content=js, media_type="application/javascript")


async def api_login(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "JSON inválido"}, status_code=400)

    email_addr = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    with db.get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE lower(email) = ?", (email_addr,)).fetchone()
        if not row or not db.verify_password(password, row["password_hash"]):
            return JSONResponse({"error": "E-mail ou senha inválidos."}, status_code=401)
        token = db.sign_session(row["id"])

    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto", "").lower() == "https"
    resp = JSONResponse({"success": True})
    resp.set_cookie(
        "sentinel_mail_session",
        token,
        path="/",
        max_age=30 * 86400,
        httponly=True,
        samesite="lax",
        secure=is_https,
    )
    return resp


async def api_logout(request: Request):
    resp = JSONResponse({"success": True})
    resp.delete_cookie("sentinel_mail_session", path="/")
    return resp


async def api_me(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        return JSONResponse({**user, "branding": db.get_branding(conn)})


async def api_profile(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        new_name = (body.get("name") or "").strip()
        if new_name:
            conn.execute("UPDATE users SET name = ? WHERE id = ?", (new_name[:80], user["id"]))
        new_pass = body.get("new_password") or ""
        if new_pass:
            cur_pass = body.get("current_password") or ""
            full_row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
            if not full_row or not db.verify_password(cur_pass, full_row["password_hash"]):
                return JSONResponse({"error": "Senha atual incorreta."}, status_code=400)
            if len(new_pass) < 6:
                return JSONResponse({"error": "A nova senha deve ter no mínimo 6 caracteres."}, status_code=400)
            conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (db.hash_password(new_pass), user["id"]))
        conn.commit()
        return JSONResponse({"success": True})


async def api_stats(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        woken = db.wake_due_snoozed_emails(conn)
        mailbox_id = (request.query_params.get("mailbox_id") or "").strip()
        return JSONResponse(
            {
                "folders": db.get_folder_counts(conn, user, mailbox_id=mailbox_id),
                "branding": db.get_branding(conn),
                "woken": woken,
            }
        )


async def api_labels(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            rows = conn.execute("SELECT * FROM labels ORDER BY created_at ASC").fetchall()
            return JSONResponse([dict(r) for r in rows])
        body = await request.json()
        name = (body.get("name") or "").strip()
        color = (body.get("color") or "#38bdf8").strip()
        if not name:
            return JSONResponse({"error": "Nome obrigatório."}, status_code=400)
        lid = f"lbl_{uuid.uuid4().hex[:12]}"
        conn.execute("INSERT OR IGNORE INTO labels (id, name, color) VALUES (?, ?, ?)", (lid, name[:32], color[:16]))
        conn.commit()
        return JSONResponse({"success": True, "id": lid})


async def api_label_delete(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        conn.execute("DELETE FROM labels WHERE id = ?", (request.path_params["label_id"],))
        conn.commit()
        return JSONResponse({"success": True})


async def api_templates(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            rows = conn.execute("SELECT * FROM templates ORDER BY created_at ASC").fetchall()
            return JSONResponse([dict(r) for r in rows])
        body = await request.json()
        title = (body.get("title") or "").strip()
        subject = (body.get("subject") or "").strip()
        body_html = body.get("body_html") or ""
        if not title:
            return JSONResponse({"error": "Título obrigatório."}, status_code=400)
        tid = f"tpl_{uuid.uuid4().hex[:12]}"
        conn.execute(
            "INSERT INTO templates (id, title, subject, body_html) VALUES (?, ?, ?, ?)",
            (tid, title[:60], subject[:120], body_html),
        )
        conn.commit()
        return JSONResponse({"success": True, "id": tid})


async def api_template_delete(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        conn.execute("DELETE FROM templates WHERE id = ?", (request.path_params["template_id"],))
        conn.commit()
        return JSONResponse({"success": True})


async def api_domains(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            rows = conn.execute("SELECT * FROM domains ORDER BY created_at ASC").fetchall()
            return JSONResponse([dict(r) for r in rows])
        if user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        body = await request.json()
        hostname = (body.get("hostname") or "").strip().lower()
        if "." not in hostname or " " in hostname:
            return JSONResponse({"error": "Domínio inválido."}, status_code=400)
        did = f"dom_{uuid.uuid4().hex[:16]}"
        conn.execute(
            "INSERT OR IGNORE INTO domains (id, hostname, status, routing_status) VALUES (?, ?, 'active', 'manual')",
            (did, hostname),
        )
        conn.commit()
        return JSONResponse({"success": True, "hostname": hostname})


async def api_domain_delete(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        conn.execute("DELETE FROM domains WHERE id = ?", (request.path_params["domain_id"],))
        conn.commit()
        return JSONResponse({"success": True})


async def api_domains_health(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        doms = [r["hostname"] for r in conn.execute("SELECT hostname FROM domains ORDER BY created_at ASC").fetchall()]
    results = [security_ai.check_domain_dns_health(d) for d in doms]
    return JSONResponse(results)


async def api_rules(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            rows = conn.execute("SELECT * FROM rules ORDER BY created_at DESC").fetchall()
            return JSONResponse([dict(r) for r in rows])
        body = await request.json()
        name = (body.get("name") or "").strip() or "Regra Automática"
        field = (body.get("field") or "subject").strip().lower()
        operator = (body.get("operator") or "contains").strip().lower()
        pattern = (body.get("pattern") or "").strip()
        action_folder = (body.get("action_folder") or "").strip().lower()
        action_label_id = (body.get("action_label_id") or "").strip()
        mark_read = 1 if body.get("mark_read") else 0
        if not pattern:
            return JSONResponse({"error": "Texto/padrão obrigatório."}, status_code=400)
        rid = f"rul_{uuid.uuid4().hex[:12]}"
        conn.execute(
            """
            INSERT INTO rules (id, name, field, operator, pattern, action_folder, action_label_id, mark_read, enabled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (rid, name[:80], field, operator, pattern[:160], action_folder, action_label_id, mark_read),
        )
        conn.commit()
        return JSONResponse({"success": True, "id": rid})


async def api_rule_delete(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        conn.execute("DELETE FROM rules WHERE id = ?", (request.path_params["rule_id"],))
        conn.commit()
        return JSONResponse({"success": True})


async def api_rules_run(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        allowed_ids = [m["id"] for m in db.list_accessible_mailboxes(conn, user)]
        if not allowed_ids:
            return JSONResponse({"success": True, "matched": 0})
        ph = ",".join("?" for _ in allowed_ids)
        rows = conn.execute(
            f"SELECT id, sender, recipient, subject, body_text FROM emails WHERE folder = 'inbox' AND mailbox_id IN ({ph})",
            allowed_ids,
        ).fetchall()
        matched = 0
        for r in rows:
            if db.apply_rules_to_email(conn, r["id"], r["sender"], r["recipient"], r["subject"], r["body_text"]):
                matched += 1
        conn.commit()
        return JSONResponse({"success": True, "matched": matched})


async def api_email_snooze(request: Request):
    email_id = request.path_params["email_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        row = conn.execute("SELECT mailbox_id FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row or not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
            return JSONResponse({"error": "Not found"}, status_code=404)
        body = await request.json()
        preset = (body.get("preset") or "").strip()
        until = (body.get("until") or "").strip()
        now_dt = datetime.now(timezone.utc)
        if preset == "in_3h":
            until = (now_dt + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
        elif preset == "tomorrow_9":
            tm = (now_dt + timedelta(days=1)).replace(hour=13, minute=0, second=0, microsecond=0)
            until = tm.strftime("%Y-%m-%d %H:%M:%S")
        elif preset == "next_week":
            nw = (now_dt + timedelta(days=7)).replace(hour=13, minute=0, second=0, microsecond=0)
            until = nw.strftime("%Y-%m-%d %H:%M:%S")
        if not until:
            return JSONResponse({"error": "Informe preset ou until."}, status_code=400)
        conn.execute(
            "UPDATE emails SET folder = 'snoozed', snooze_until = ? WHERE id = ?",
            (until, email_id),
        )
        conn.commit()
        return JSONResponse({"success": True, "snooze_until": until})


async def api_mailboxes(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            return JSONResponse(db.list_accessible_mailboxes(conn, user))

        if user["role"] != "admin":
            return JSONResponse({"error": "Apenas administradores podem criar caixas."}, status_code=403)
        body = await request.json()
        addr = (body.get("address") or "").strip().lower()
        name = (body.get("display_name") or addr.split("@")[0]).strip()
        signature = (body.get("signature") or "").strip()
        is_shared = 1 if body.get("is_shared", True) else 0
        if "@" not in addr:
            return JSONResponse({"error": "Endereço inválido."}, status_code=400)
        mid = f"mbx_{uuid.uuid4().hex[:20]}"
        try:
            conn.execute(
                "INSERT INTO mailboxes (id, address, display_name, signature, is_shared, owner_id) VALUES (?, ?, ?, ?, ?, ?)",
                (mid, addr, name, signature, is_shared, user["id"]),
            )
        except Exception:
            return JSONResponse({"error": "Esta caixa já existe."}, status_code=409)
        conn.execute("INSERT OR IGNORE INTO mailbox_members (mailbox_id, user_id, can_send) VALUES (?, ?, 1)", (mid, user["id"]))
        dom = addr.split("@", 1)[1]
        conn.execute(
            "INSERT OR IGNORE INTO domains (id, hostname, status, routing_status) VALUES (?, ?, 'active', 'manual')",
            (f"dom_{uuid.uuid4().hex[:16]}", dom),
        )
        conn.commit()
        return JSONResponse({"success": True, "id": mid, "address": addr})


async def api_mailbox_detail(request: Request):
    mailbox_id = request.path_params["mailbox_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or not db.user_can_access_mailbox(conn, user, mailbox_id):
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        if request.method == "PATCH":
            body = await request.json()
            if "display_name" in body:
                conn.execute("UPDATE mailboxes SET display_name = ? WHERE id = ?", (str(body["display_name"]).strip(), mailbox_id))
            if "signature" in body:
                conn.execute("UPDATE mailboxes SET signature = ? WHERE id = ?", (str(body["signature"]), mailbox_id))
            if "is_shared" in body and user["role"] == "admin":
                conn.execute("UPDATE mailboxes SET is_shared = ? WHERE id = ?", (1 if body["is_shared"] else 0, mailbox_id))
            conn.commit()
            return JSONResponse({"success": True})
        if request.method == "DELETE":
            if user["role"] != "admin":
                return JSONResponse({"error": "Forbidden"}, status_code=403)
            conn.execute("DELETE FROM mailboxes WHERE id = ?", (mailbox_id,))
            conn.commit()
            return JSONResponse({"success": True})


async def api_share_mailbox(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        mailbox_id = request.path_params["mailbox_id"]
        body = await request.json()
        target_user_id = (body.get("user_id") or "").strip()
        target_email = (body.get("email") or "").strip().lower()
        if not target_user_id and target_email:
            urow = conn.execute("SELECT id FROM users WHERE lower(email) = ?", (target_email,)).fetchone()
            if not urow:
                return JSONResponse({"error": "Usuário não encontrado."}, status_code=404)
            target_user_id = urow["id"]
        if not target_user_id:
            return JSONResponse({"error": "Informe user_id ou email."}, status_code=400)
        conn.execute("UPDATE mailboxes SET is_shared = 1 WHERE id = ?", (mailbox_id,))
        conn.execute(
            "INSERT OR IGNORE INTO mailbox_members (mailbox_id, user_id, can_send) VALUES (?, ?, 1)",
            (mailbox_id, target_user_id),
        )
        conn.commit()
        return JSONResponse({"success": True})


async def api_users(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        if request.method == "GET":
            rows = conn.execute("SELECT id, email, name, role, created_at FROM users ORDER BY created_at ASC").fetchall()
            return JSONResponse([dict(r) for r in rows])
        body = await request.json()
        email_addr = (body.get("email") or "").strip().lower()
        name = (body.get("name") or email_addr).strip()
        password = body.get("password") or ""
        role = body.get("role", "member")
        if role not in ("admin", "member") or "@" not in email_addr or len(password) < 6:
            return JSONResponse({"error": "Dados inválidos (senha mín. 6 caracteres)."}, status_code=400)
        uid = str(uuid.uuid4())
        try:
            conn.execute(
                "INSERT INTO users (id, email, name, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                (uid, email_addr, name, db.hash_password(password), role),
            )
        except Exception:
            return JSONResponse({"error": "E-mail já cadastrado."}, status_code=409)
        conn.commit()
        return JSONResponse({"success": True, "id": uid, "email": email_addr})


async def api_contacts(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "GET":
            q = (request.query_params.get("q") or "").strip().lower()
            if q:
                like = f"%{q}%"
                rows = conn.execute(
                    "SELECT * FROM contacts WHERE lower(email) LIKE ? OR lower(display_name) LIKE ? ORDER BY last_seen_at DESC LIMIT 250",
                    (like, like),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM contacts ORDER BY last_seen_at DESC LIMIT 250").fetchall()
            return JSONResponse([dict(r) for r in rows])

        body = await request.json()
        addr = (body.get("email") or "").strip().lower()
        name = (body.get("display_name") or "").strip()
        if "@" not in addr:
            return JSONResponse({"error": "E-mail inválido."}, status_code=400)
        cid = f"cnt_{uuid.uuid4().hex[:16]}"
        conn.execute(
            """
            INSERT INTO contacts (id, email, display_name, source, last_seen_at)
            VALUES (?, ?, ?, 'manual', ?)
            ON CONFLICT(email) DO UPDATE SET display_name = excluded.display_name, last_seen_at = excluded.last_seen_at
            """,
            (cid, addr, name, db.now_utc_str()),
        )
        conn.commit()
        return JSONResponse({"success": True, "email": addr})


async def api_contact_detail(request: Request):
    cid = request.path_params["contact_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        if request.method == "PATCH":
            body = await request.json()
            if "blocked" in body:
                conn.execute("UPDATE contacts SET blocked = ? WHERE id = ?", (1 if body["blocked"] else 0, cid))
            if "display_name" in body:
                conn.execute("UPDATE contacts SET display_name = ? WHERE id = ?", (str(body["display_name"]).strip(), cid))
            conn.commit()
            return JSONResponse({"success": True})
        if request.method == "DELETE":
            conn.execute("DELETE FROM contacts WHERE id = ?", (cid,))
            conn.commit()
            return JSONResponse({"success": True})


async def api_keys_route(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        if request.method == "GET":
            rows = conn.execute(
                """
                SELECT k.id, k.name, k.prefix, k.mailbox_id, k.scopes, k.created_at, k.last_used_at, m.address AS mailbox_address
                FROM api_keys k
                LEFT JOIN mailboxes m ON m.id = k.mailbox_id
                ORDER BY k.created_at DESC
                """
            ).fetchall()
            return JSONResponse([dict(r) for r in rows])

        body = await request.json()
        name = (body.get("name") or "Chave Transacional").strip()
        mailbox_id = (body.get("mailbox_id") or "").strip() or None
        raw_key, meta = db.create_api_key(conn, name=name, mailbox_id=mailbox_id)
        return JSONResponse({"success": True, "api_key": raw_key, "key": meta})


async def api_key_delete(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        conn.execute("DELETE FROM api_keys WHERE id = ?", (request.path_params["key_id"],))
        conn.commit()
        return JSONResponse({"success": True})


async def api_settings(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user or user["role"] != "admin":
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        if request.method == "GET":
            base_url = f"{request.headers.get('x-forwarded-proto', request.url.scheme)}://{request.headers.get('host', request.url.netloc)}"
            has_ai = any(os.getenv(k, "").strip() for k in ("GROQ_API_KEY", "OPENROUTER_API_KEY", "GEMINI_API_KEY", "NVIDIA_API_KEY"))
            return JSONResponse(
                {
                    **db.get_branding(conn),
                    "endpoints": {
                        "cloudflare_inbound": f"{base_url}/api/inbound",
                        "resend_inbound": f"{base_url}/api/inbound/resend",
                        "transactional_send": f"{base_url}/api/v1/send",
                    },
                    "providers": {
                        "resend_outbound": bool(os.getenv("RESEND_API_KEY", "").strip()),
                        "resend_webhook_secret": bool(os.getenv("RESEND_WEBHOOK_SECRET", "").strip()),
                        "inbound_webhook_secret": bool(os.getenv("INBOUND_WEBHOOK_SECRET", "").strip()),
                        "smtp_outbound": bool(os.getenv("SMTP_URL", "").strip()),
                        "ai_copilot": has_ai,
                    },
                    "resend_pool": mail_transport.get_resend_pool_status(),
                }
            )
        body = await request.json()
        db.set_branding(
            conn,
            brand_name=str(body.get("brand_name") or ""),
            brand_color=str(body.get("brand_color") or ""),
        )
        return JSONResponse({"success": True, **db.get_branding(conn)})


async def api_emails(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        db.wake_due_snoozed_emails(conn)
        mailbox_id = (request.query_params.get("mailbox_id") or "").strip()
        folder = (request.query_params.get("folder") or "inbox").strip().lower()
        label_id = (request.query_params.get("label") or "").strip()
        q = (request.query_params.get("q") or "").strip()
        unread_only = request.query_params.get("unread") == "1"

        if mailbox_id and not db.user_can_access_mailbox(conn, user, mailbox_id):
            return JSONResponse({"error": "Forbidden"}, status_code=403)

        allowed_ids = (
            [mailbox_id]
            if mailbox_id
            else [m["id"] for m in db.list_accessible_mailboxes(conn, user)]
        )
        if not allowed_ids:
            return JSONResponse([])
        ph = ",".join("?" for _ in allowed_ids)

        params: list[Any] = []
        if label_id:
            where_clause = f"WHERE e.folder != 'trash' AND e.labels_json LIKE ? AND e.mailbox_id IN ({ph})"
            params.extend([f'%"{label_id}"%', *allowed_ids])
        elif folder == "starred":
            where_clause = f"WHERE e.is_starred = 1 AND e.folder != 'trash' AND e.mailbox_id IN ({ph})"
            params.extend(allowed_ids)
        else:
            if folder not in db.VALID_FOLDERS:
                folder = "inbox"
            where_clause = f"WHERE e.folder = ? AND e.mailbox_id IN ({ph})"
            params.extend([folder, *allowed_ids])

        if unread_only:
            where_clause += " AND e.is_read = 0"

        if q:
            q_sql, q_params = db.build_search_filter_sql(conn, q)
            where_clause += q_sql
            params.extend(q_params)

        sql = f"""
            SELECT e.id, e.mailbox_id, e.folder, e.sender, e.recipient, e.cc, e.subject,
                   e.thread_key, substr(e.body_text, 1, 160) AS body_text, e.attachments_json,
                   e.labels_json, e.risk_score, e.risk_level, e.ai_category, e.is_read, e.is_starred, e.received_at,
                   (SELECT COUNT(*) FROM emails t WHERE t.thread_key = e.thread_key AND t.thread_key != '' AND t.mailbox_id = e.mailbox_id AND t.folder != 'trash') AS thread_count
            FROM emails e
            {where_clause}
            ORDER BY e.received_at DESC
            LIMIT 180
        """
        rows = conn.execute(sql, params).fetchall()
        return JSONResponse([dict(r) for r in rows])


async def api_email_detail(request: Request):
    email_id = request.path_params["email_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row:
            return JSONResponse({"error": "Not found"}, status_code=404)
        if not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
            return JSONResponse({"error": "Forbidden"}, status_code=403)

        if request.method == "GET":
            d = dict(row)
            # Decodifica relatório DMARC se houver anexo XML/ZIP/GZ
            att_rows = conn.execute("SELECT filename, data FROM attachments WHERE email_id = ?", (email_id,)).fetchall()
            dmarc_report = None
            for ar in att_rows:
                parsed_dm = security_ai.parse_dmarc_xml_bytes(bytes(ar["data"]), ar["filename"] or "")
                if parsed_dm:
                    dmarc_report = parsed_dm
                    break
            d["dmarc_report"] = dmarc_report

            # Carrega histórico da conversa (thread)
            tkey = d.get("thread_key") or ""
            if tkey:
                t_rows = conn.execute(
                    """
                    SELECT id, folder, sender, recipient, subject, substr(body_text, 1, 1800) AS snippet, received_at
                    FROM emails
                    WHERE mailbox_id = ? AND thread_key = ? AND folder != 'trash'
                    ORDER BY received_at ASC
                    """,
                    (d["mailbox_id"], tkey),
                ).fetchall()
                d["thread_messages"] = [dict(x) for x in t_rows]
            else:
                d["thread_messages"] = []
            return JSONResponse(d)

        if request.method == "PATCH":
            body = await request.json()
            if "is_read" in body:
                conn.execute("UPDATE emails SET is_read = ? WHERE id = ?", (1 if body["is_read"] else 0, email_id))
            if "is_starred" in body:
                conn.execute("UPDATE emails SET is_starred = ? WHERE id = ?", (1 if body["is_starred"] else 0, email_id))
            if body.get("folder") in db.VALID_FOLDERS:
                new_folder = body["folder"]
                old_folder = row["folder"]
                conn.execute("UPDATE emails SET folder = ? WHERE id = ?", (new_folder, email_id))
                if old_folder != new_folder and new_folder in ("spam", "inbox"):
                    import shield_ai

                    sample = f"{row['subject']}\n{row['sender']}\n{(row['body_text'] or '')[:2000]}"
                    if new_folder == "spam":
                        shield_ai.bayes_shield.train(conn, sample, "spam")
                    elif old_folder == "spam" and new_folder == "inbox":
                        shield_ai.bayes_shield.train(conn, sample, "ham")
            if "labels" in body and isinstance(body["labels"], list):
                clean_lbls = [str(x) for x in body["labels"] if x]
                conn.execute("UPDATE emails SET labels_json = ? WHERE id = ?", (json.dumps(clean_lbls), email_id))
            conn.commit()
            return JSONResponse({"success": True})

        if request.method == "DELETE":
            db.record_deleted_email(conn, resend_id=row["resend_id"], message_id=row["message_id"])
            conn.execute("DELETE FROM emails WHERE id = ?", (email_id,))
            conn.commit()
            return JSONResponse({"success": True})


async def api_block_sender_from_email(request: Request):
    """Bloqueia o remetente em 1 clique e move todas as mensagens dele na Entrada para Spam."""
    email_id = request.path_params["email_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row or not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
            return JSONResponse({"error": "Not found"}, status_code=404)

        _, clean_sender = db.extract_email_address(row["sender"])
        if not clean_sender:
            return JSONResponse({"error": "Remetente inválido."}, status_code=400)

        db.upsert_contact(conn, row["sender"], source="blocked", blocked=1)
        import shield_ai

        sample = f"{row['subject']}\n{row['sender']}\n{(row['body_text'] or '')[:2000]}"
        shield_ai.bayes_shield.train(conn, sample, "spam")
        allowed_ids = [m["id"] for m in db.list_accessible_mailboxes(conn, user)]
        ph = ",".join("?" for _ in allowed_ids)
        cur = conn.execute(
            f"UPDATE emails SET folder = 'spam' WHERE folder = 'inbox' AND lower(sender) LIKE ? AND mailbox_id IN ({ph})",
            [f"%{clean_sender}%", *allowed_ids],
        )
        conn.commit()
        return JSONResponse({"success": True, "blocked_email": clean_sender, "moved_to_spam": cur.rowcount})


async def api_emails_bulk(request: Request):
    """Ações em massa sobre múltiplos e-mails selecionados (checkboxes)."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        ids = [str(x) for x in (body.get("ids") or []) if x]
        action = (body.get("action") or "").strip().lower()
        if not ids or not action:
            return JSONResponse({"error": "Informe ids e action."}, status_code=400)

        allowed_mboxes = {m["id"] for m in db.list_accessible_mailboxes(conn, user)}
        ph_ids = ",".join("?" for _ in ids)
        rows = conn.execute(f"SELECT id, mailbox_id, sender, labels_json, resend_id, message_id FROM emails WHERE id IN ({ph_ids})", ids).fetchall()
        valid_rows = [r for r in rows if r["mailbox_id"] in allowed_mboxes]
        valid_ids = [r["id"] for r in valid_rows]
        if not valid_ids:
            return JSONResponse({"success": True, "affected": 0})

        ph = ",".join("?" for _ in valid_ids)
        if action == "read":
            conn.execute(f"UPDATE emails SET is_read = 1 WHERE id IN ({ph})", valid_ids)
        elif action == "unread":
            conn.execute(f"UPDATE emails SET is_read = 0 WHERE id IN ({ph})", valid_ids)
        elif action == "star":
            conn.execute(f"UPDATE emails SET is_starred = 1 WHERE id IN ({ph})", valid_ids)
        elif action == "unstar":
            conn.execute(f"UPDATE emails SET is_starred = 0 WHERE id IN ({ph})", valid_ids)
        elif action in db.VALID_FOLDERS:
            conn.execute(f"UPDATE emails SET folder = ? WHERE id IN ({ph})", [action, *valid_ids])
        elif action == "delete":
            for r in valid_rows:
                db.record_deleted_email(conn, resend_id=r["resend_id"], message_id=r["message_id"])
            conn.execute(f"DELETE FROM emails WHERE id IN ({ph})", valid_ids)
        elif action == "label":
            lbl_id = str(body.get("label_id") or "").strip()
            if lbl_id:
                for r in valid_rows:
                    cur_lbls = json.loads(r["labels_json"] or "[]")
                    if lbl_id not in cur_lbls:
                        cur_lbls.append(lbl_id)
                    conn.execute("UPDATE emails SET labels_json = ? WHERE id = ?", (json.dumps(cur_lbls), r["id"]))
        elif action == "block_senders":
            for r in valid_rows:
                db.upsert_contact(conn, r["sender"], source="blocked", blocked=1)
            conn.execute(f"UPDATE emails SET folder = 'spam' WHERE id IN ({ph})", valid_ids)
        else:
            return JSONResponse({"error": "Ação inválida."}, status_code=400)

        conn.commit()
        return JSONResponse({"success": True, "affected": len(valid_ids)})


async def api_shield_status(request: Request):
    """Telemetria do Sentinel Shield Local (Bayes + Scanner Estático + ONNX INT8)."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        import shield_ai

        return JSONResponse(shield_ai.get_shield_status(conn))


async def api_shield_feedback(request: Request):
    """Treina continuamente o classificador local de Spam/Ham no SQLite."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        email_id = str(body.get("email_id") or "").strip()
        label = str(body.get("label") or "").strip().lower()
        if label not in ("spam", "ham"):
            return JSONResponse({"error": "label deve ser 'spam' ou 'ham'."}, status_code=400)
        row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row or not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
            return JSONResponse({"error": "Not found"}, status_code=404)
        import shield_ai

        sample = f"{row['subject']}\n{row['sender']}\n{(row['body_text'] or '')[:2200]}"
        trained_tokens = shield_ai.bayes_shield.train(conn, sample, label)
        if body.get("move"):
            target_folder = "spam" if label == "spam" else "inbox"
            conn.execute("UPDATE emails SET folder = ? WHERE id = ?", (target_folder, email_id))
        conn.commit()
        return JSONResponse({"success": True, "label": label, "trained_tokens": trained_tokens})


async def api_shield_hashes(request: Request):
    """Adiciona ou lista hashes SHA-256 bloqueados pelo scanner anti-malware local."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        import shield_ai

        if request.method == "GET":
            shield_ai.bayes_shield._ensure_tables(conn)
            rows = conn.execute(
                "SELECT sha256, reason, created_at FROM shield_blocked_hashes ORDER BY created_at DESC LIMIT 200"
            ).fetchall()
            return JSONResponse([dict(r) for r in rows])
        body = await request.json()
        ok = shield_ai.add_blocked_hash(conn, str(body.get("sha256") or ""), str(body.get("reason") or ""))
        if not ok:
            return JSONResponse({"error": "SHA-256 inválido (64 caracteres hexadecimais)."}, status_code=400)
        conn.commit()
        return JSONResponse({"success": True})


async def api_ai_assist(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        action = (body.get("action") or "summarize").strip().lower()
        tone = (body.get("tone") or "profissional").strip()
        draft_text = body.get("draft_text") or ""
        email_id = (body.get("email_id") or "").strip()

        subj, sender, body_txt = "", "", ""
        if email_id:
            row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
            if not row or not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
                return JSONResponse({"error": "E-mail não encontrado."}, status_code=404)
            subj = row["subject"] or ""
            sender = row["sender"] or ""
            body_txt = row["body_text"] or re.sub(r"<[^>]+>", " ", row["body_html"] or "")

    res = security_ai.ai_email_assist(
        action=action,
        subject=subj,
        sender=sender,
        body_text=body_txt,
        draft_text=draft_text,
        tone=tone,
    )
    if not res.get("ok"):
        return JSONResponse({"error": res.get("error") or "Falha na IA"}, status_code=502)
    return JSONResponse(res)


async def api_mark_all_read(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        folder = (body.get("folder") or "inbox").strip().lower()
        mailbox_id = (body.get("mailbox_id") or "").strip()
        allowed_ids = [mailbox_id] if (mailbox_id and db.user_can_access_mailbox(conn, user, mailbox_id)) else [m["id"] for m in db.list_accessible_mailboxes(conn, user)]
        if not allowed_ids:
            return JSONResponse({"success": True, "updated": 0})
        ph = ",".join("?" for _ in allowed_ids)
        cur = conn.execute(f"UPDATE emails SET is_read = 1 WHERE folder = ? AND mailbox_id IN ({ph})", [folder, *allowed_ids])
        conn.commit()
        return JSONResponse({"success": True, "updated": cur.rowcount})


async def api_empty_trash(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        mailbox_id = (body.get("mailbox_id") or "").strip()
        allowed_ids = [mailbox_id] if (mailbox_id and db.user_can_access_mailbox(conn, user, mailbox_id)) else [m["id"] for m in db.list_accessible_mailboxes(conn, user)]
        if not allowed_ids:
            return JSONResponse({"success": True, "deleted": 0})
        ph = ",".join("?" for _ in allowed_ids)
        trash_rows = conn.execute(
            f"SELECT resend_id, message_id FROM emails WHERE folder = 'trash' AND mailbox_id IN ({ph})",
            allowed_ids,
        ).fetchall()
        for tr in trash_rows:
            db.record_deleted_email(conn, resend_id=tr["resend_id"], message_id=tr["message_id"])
        cur = conn.execute(f"DELETE FROM emails WHERE folder = 'trash' AND mailbox_id IN ({ph})", allowed_ids)
        conn.commit()
        return JSONResponse({"success": True, "deleted": cur.rowcount})


SAFE_INLINE_TYPES = {
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/gif",
    "image/webp",
    "application/pdf",
    "text/plain",
    "text/csv",
    "application/json",
    "application/xml",
    "text/xml",
}


async def api_attachment_download(request: Request):
    att_id = request.path_params["att_id"]
    want_inline = request.query_params.get("inline") == "1"
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        row = conn.execute(
            """
            SELECT a.*, e.mailbox_id
            FROM attachments a
            JOIN emails e ON e.id = a.email_id
            WHERE a.id = ?
            """,
            (att_id,),
        ).fetchone()
        if not row:
            return JSONResponse({"error": "Anexo não encontrado."}, status_code=404)
        if not db.user_can_access_mailbox(conn, user, row["mailbox_id"]):
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        safe_name = re.sub(r'["\\\r\n]', "_", row["filename"] or "anexo")
        ctype = (row["content_type"] or "application/octet-stream").split(";")[0].strip().lower()
        disp = "inline" if (want_inline and ctype in SAFE_INLINE_TYPES) else "attachment"
        return Response(
            content=bytes(row["data"]),
            media_type=ctype,
            headers={"Content-Disposition": f'{disp}; filename="{safe_name}"'},
        )


async def api_email_attachments_zip(request: Request):
    email_id = request.path_params["email_id"]
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        erow = conn.execute("SELECT mailbox_id FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not erow:
            return JSONResponse({"error": "Not found"}, status_code=404)
        if not db.user_can_access_mailbox(conn, user, erow["mailbox_id"]):
            return JSONResponse({"error": "Forbidden"}, status_code=403)
        rows = conn.execute("SELECT filename, data FROM attachments WHERE email_id = ? ORDER BY created_at ASC", (email_id,)).fetchall()
        if not rows:
            return JSONResponse({"error": "Nenhum anexo encontrado."}, status_code=404)

    buf = io.BytesIO()
    used_names: dict[str, int] = {}
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for r in rows:
            base_name = re.sub(r'[\\/:*?"<>|\r\n]', "_", r["filename"] or "anexo")
            cnt = used_names.get(base_name, 0)
            used_names[base_name] = cnt + 1
            final_name = f"{cnt}_{base_name}" if cnt else base_name
            zf.writestr(final_name, bytes(r["data"]))
    return Response(
        content=buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="anexos-{email_id[:8]}.zip"'},
    )


async def api_drafts(request: Request):
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        body = await request.json()
        draft_id = (body.get("draft_id") or "").strip()
        mailbox_id = (body.get("mailbox_id") or "").strip()
        if not mailbox_id or not db.user_can_access_mailbox(conn, user, mailbox_id):
            return JSONResponse({"error": "Caixa sem permissão."}, status_code=403)
        mbox = conn.execute("SELECT * FROM mailboxes WHERE id = ?", (mailbox_id,)).fetchone()
        if not mbox:
            return JSONResponse({"error": "Caixa não encontrada."}, status_code=404)

        to_addr = (body.get("to") or "").strip()
        cc_addr = (body.get("cc") or "").strip()
        bcc_addr = (body.get("bcc") or "").strip()
        subject = (body.get("subject") or "(Rascunho sem assunto)").strip()
        tkey = security_ai.compute_thread_key(subject)
        body_text = body.get("body_text") or ""
        body_html = body.get("body_html") or ""
        now = db.now_utc_str()

        if draft_id:
            existing = conn.execute("SELECT id, mailbox_id FROM emails WHERE id = ? AND folder = 'drafts'", (draft_id,)).fetchone()
            if existing and db.user_can_access_mailbox(conn, user, existing["mailbox_id"]):
                conn.execute(
                    """
                    UPDATE emails
                    SET mailbox_id = ?, sender = ?, recipient = ?, cc = ?, bcc = ?,
                        subject = ?, thread_key = ?, body_text = ?, body_html = ?, received_at = ?
                    WHERE id = ?
                    """,
                    (mailbox_id, mbox["address"], to_addr, cc_addr, bcc_addr, subject, tkey, body_text, body_html, now, draft_id),
                )
                conn.commit()
                return JSONResponse({"success": True, "draft_id": draft_id})

        eid = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO emails (id, mailbox_id, folder, sender, recipient, cc, bcc, subject, thread_key, body_text, body_html, is_read, received_at)
            VALUES (?, ?, 'drafts', ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (eid, mailbox_id, mbox["address"], to_addr, cc_addr, bcc_addr, subject, tkey, body_text, body_html, now),
        )
        conn.commit()
        return JSONResponse({"success": True, "draft_id": eid})


async def api_send(request: Request):
    """Envia e-mail via sessão Webmail ou chave Bearer de API (/api/send e /api/v1/send)."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        api_key_row = None
        if not user:
            token = _bearer_token(request)
            api_key_row = db.verify_api_key(conn, token)
            if not api_key_row:
                return JSONResponse({"error": "Unauthorized"}, status_code=401)

        try:
            body = await request.json()
        except Exception:
            return JSONResponse({"error": "JSON inválido."}, status_code=400)

        mailbox_id = (body.get("mailbox_id") or body.get("mailboxId") or "").strip()
        if not mailbox_id and api_key_row and api_key_row.get("mailbox_id"):
            mailbox_id = api_key_row["mailbox_id"]

        from_param = (body.get("from") or "").strip()
        if not mailbox_id and from_param:
            _, clean_from = db.extract_email_address(from_param)
            if clean_from:
                mrow = conn.execute("SELECT id FROM mailboxes WHERE lower(address) = ?", (clean_from,)).fetchone()
                if mrow:
                    mailbox_id = mrow["id"]

        if not mailbox_id:
            first_mbox = conn.execute("SELECT id FROM mailboxes ORDER BY created_at ASC LIMIT 1").fetchone()
            if first_mbox:
                mailbox_id = first_mbox["id"]

        if user and (not mailbox_id or not db.user_can_access_mailbox(conn, user, mailbox_id)):
            return JSONResponse({"error": "Caixa sem permissão."}, status_code=403)
        if api_key_row and api_key_row.get("mailbox_id") and api_key_row["mailbox_id"] != mailbox_id:
            return JSONResponse({"error": "Esta API Key não tem permissão para a caixa informada."}, status_code=403)

        mbox = conn.execute("SELECT * FROM mailboxes WHERE id = ?", (mailbox_id,)).fetchone()
        if not mbox:
            return JSONResponse({"error": "Caixa não encontrada."}, status_code=404)

        if api_key_row:
            key_limit = int(os.getenv("API_SEND_RATE_LIMIT_PER_KEY", "60"))
            ok_key, _ = db.check_and_increment_send_rate(conn, f"key:{api_key_row['id']}", key_limit, 60)
            if not ok_key:
                return JSONResponse(
                    {"error": "Limite de envios por minuto excedido para esta API Key."},
                    status_code=429,
                    headers={"Retry-After": "60"},
                )
            sender_domain = mbox["address"].split("@")[-1].lower() if "@" in mbox["address"] else "default"
            dom_limit = int(os.getenv("API_SEND_RATE_LIMIT_PER_DOMAIN", "120"))
            ok_dom, _ = db.check_and_increment_send_rate(conn, f"dom:{sender_domain}", dom_limit, 60)
            if not ok_dom:
                return JSONResponse(
                    {"error": f"Limite de envios por minuto excedido para o domínio {sender_domain}."},
                    status_code=429,
                    headers={"Retry-After": "60"},
                )

        to_raw = body.get("to")
        to_str = ", ".join(to_raw) if isinstance(to_raw, list) else str(to_raw or "").strip()
        cc_raw = body.get("cc")
        cc_str = ", ".join(cc_raw) if isinstance(cc_raw, list) else str(cc_raw or "").strip()
        bcc_raw = body.get("bcc")
        bcc_str = ", ".join(bcc_raw) if isinstance(bcc_raw, list) else str(bcc_raw or "").strip()
        reply_to = str(body.get("reply_to") or body.get("replyTo") or "").strip()
        in_reply_to = str(body.get("in_reply_to") or body.get("inReplyTo") or "").strip()
        subject = str(body.get("subject") or "").strip() or "(Sem assunto)"
        tkey = security_ai.compute_thread_key(subject)
        body_html = str(body.get("body_html") or body.get("html") or "")
        body_text = str(body.get("body_text") or body.get("text") or "")
        draft_id = str(body.get("draft_id") or "").strip()

        if from_param and mbox["address"].lower() in from_param.lower():
            from_header = from_param
        elif mbox["display_name"] and mbox["display_name"].lower() != mbox["address"].lower():
            from_header = email.utils.formataddr((mbox["display_name"], mbox["address"]))
        else:
            from_header = mbox["address"]

        raw_atts = body.get("attachments") or []
        prepared_atts: list[dict[str, Any]] = []
        for a in raw_atts:
            fname = str(a.get("filename") or "anexo").strip() or "anexo"
            ctype = str(a.get("content_type") or a.get("contentType") or "application/octet-stream").strip()
            b64_val = a.get("content_base64") or a.get("content") or ""
            if b64_val:
                try:
                    data_bytes = base64.b64decode(b64_val)
                except Exception:
                    data_bytes = b""
                if data_bytes:
                    prepared_atts.append({"filename": fname, "content_type": ctype, "data": data_bytes})

        ok, msg = mail_transport.send_outbound_email(
            from_addr=from_header,
            to_addr=to_str,
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            cc=cc_str,
            bcc=bcc_str,
            reply_to=reply_to,
            in_reply_to=in_reply_to,
            attachments=prepared_atts,
        )
        if not ok:
            return JSONResponse({"error": msg}, status_code=502)

        if draft_id:
            conn.execute("DELETE FROM emails WHERE id = ? AND folder = 'drafts'", (draft_id,))

        eid = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO emails (
                id, mailbox_id, folder, sender, recipient, cc, bcc, reply_to, in_reply_to,
                subject, thread_key, body_text, body_html, is_read, received_at
            )
            VALUES (?, ?, 'sent', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                eid,
                mailbox_id,
                from_header,
                to_str,
                cc_str,
                bcc_str,
                reply_to,
                in_reply_to,
                subject,
                tkey,
                body_text,
                body_html,
                db.now_utc_str(),
            ),
        )
        if prepared_atts:
            db.save_attachments(conn, eid, prepared_atts)
        if to_str:
            db.upsert_contact(conn, to_str, source="outbound")
        if cc_str:
            db.upsert_contact(conn, cc_str, source="outbound")
        conn.commit()
        return JSONResponse({"success": True, "id": eid, "email_id": eid, "messageId": eid, "detail": msg})


async def api_inbound(request: Request):
    """Recebe e-mails do Worker Cloudflare Email Routing (HMAC v1/v2) ou Webhook direto."""
    secret = os.getenv("INBOUND_WEBHOOK_SECRET", "").strip()
    if not secret:
        return JSONResponse({"error": "INBOUND_WEBHOOK_SECRET não configurado."}, status_code=503)

    raw_bytes = await request.body()
    is_relay = bool(request.headers.get("x-mailflare-signature"))

    if is_relay:
        if not mail_transport.verify_mailflare_relay_signature(raw_bytes, request.headers, secret):
            return JSONResponse({"error": "Invalid relay signature"}, status_code=401)
        sig_hdr = (request.headers.get("x-mailflare-signature") or "").strip().lower()
        ts_hdr = (request.headers.get("x-mailflare-timestamp") or "").strip()
        replay_digest = hashlib.sha256(f"{ts_hdr}:{sig_hdr}:".encode("utf-8") + raw_bytes).hexdigest()
        with db.get_conn() as conn:
            if not db.register_webhook_event(conn, f"cf:{replay_digest}", ttl_seconds=600):
                return JSONResponse({"error": "Duplicate webhook event (replay rejected)"}, status_code=409)
        parsed = mail_transport.parse_raw_email_bytes(
            raw_bytes,
            fallback_sender=request.headers.get("x-mailflare-from", ""),
            fallback_recipient=request.headers.get("x-mailflare-to", ""),
        )
        envelope_to = (request.headers.get("x-mailflare-to") or "").strip()
        target_rcpt = envelope_to or parsed.get("recipient") or ""
        if not target_rcpt:
            return JSONResponse({"error": "Recipient obrigatório."}, status_code=400)
        with db.get_conn() as conn:
            eid = db.store_inbound_email(
                conn,
                sender=parsed["sender"] or request.headers.get("x-mailflare-from", ""),
                recipient=target_rcpt,
                subject=parsed["subject"],
                body_text=parsed["body_text"],
                body_html=parsed["body_html"],
                message_id=parsed.get("message_id"),
                cc=parsed.get("cc", ""),
                reply_to=parsed.get("reply_to", ""),
                in_reply_to=parsed.get("in_reply_to", ""),
                attachments=parsed.get("attachments"),
            )
        return JSONResponse({"action": "accept", "forwardTo": None, "forwardHeaders": {}, "email_id": eid})

    hdr_secret = (request.headers.get("x-webhook-secret") or "").strip()
    provided = hdr_secret or _bearer_token(request)
    if not provided or not hmac.compare_digest(provided, secret):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    ctype = (request.headers.get("content-type") or "").lower()
    if "application/json" in ctype:
        data = json.loads(raw_bytes.decode("utf-8", errors="replace") or "{}")
        raw_email = data.get("raw_email") or data.get("raw") or ""
        if raw_email:
            parsed = mail_transport.parse_raw_email(
                raw_email,
                fallback_sender=data.get("sender") or data.get("from") or "",
                fallback_recipient=data.get("recipient") or data.get("to") or "",
            )
        else:
            parsed = {
                "sender": data.get("sender") or data.get("from") or "",
                "recipient": data.get("recipient") or data.get("to") or "",
                "cc": data.get("cc") or "",
                "reply_to": data.get("reply_to") or "",
                "in_reply_to": data.get("in_reply_to") or "",
                "subject": data.get("subject") or "(Sem assunto)",
                "message_id": data.get("message_id"),
                "body_text": data.get("text") or data.get("body_text") or "",
                "body_html": data.get("html") or data.get("body_html") or "",
                "attachments": data.get("attachments") or [],
            }
    else:
        parsed = mail_transport.parse_raw_email_bytes(
            raw_bytes,
            fallback_sender=request.headers.get("x-mail-from", ""),
            fallback_recipient=request.headers.get("x-mail-to", ""),
        )

    if not parsed.get("recipient"):
        return JSONResponse({"error": "Recipient obrigatório."}, status_code=400)

    with db.get_conn() as conn:
        eid = db.store_inbound_email(
            conn,
            sender=parsed["sender"],
            recipient=parsed["recipient"],
            subject=parsed["subject"],
            body_text=parsed["body_text"],
            body_html=parsed["body_html"],
            message_id=parsed.get("message_id"),
            cc=parsed.get("cc", ""),
            reply_to=parsed.get("reply_to", ""),
            in_reply_to=parsed.get("in_reply_to", ""),
            attachments=parsed.get("attachments"),
        )
    return JSONResponse({"success": True, "email_id": eid, "action": "accept", "forwardTo": None, "forwardHeaders": {}})


def _norm_iso_ts(val: Any) -> str | None:
    if not val:
        return None
    s = str(val).strip()
    if "T" in s:
        s = s.replace("T", " ").split(".")[0].split("+")[0].rstrip("Z").strip()
    return s[:19] if len(s) >= 19 else None


def _ingest_resend_email_dict(conn, parsed: dict[str, Any]) -> list[str]:
    dom_rows = conn.execute("SELECT lower(hostname) AS h FROM domains").fetchall()
    our_domains = {r["h"] for r in dom_rows}
    candidates = parsed.get("recipients") or [parsed.get("recipient") or ""]
    matched_rcpts: list[str] = []
    for rcpt in candidates:
        _, addr = db.extract_email_address(rcpt)
        if addr and "@" in addr and (not our_domains or addr.split("@", 1)[1] in our_domains):
            if addr not in matched_rcpts:
                matched_rcpts.append(addr)
    if not matched_rcpts and candidates:
        _, fallback = db.extract_email_address(candidates[0])
        if fallback:
            matched_rcpts.append(fallback)

    orig_ts = _norm_iso_ts(parsed.get("created_at"))
    created_ids: list[str] = []
    for rcpt_addr in matched_rcpts:
        eid = db.store_inbound_email(
            conn,
            sender=parsed.get("sender") or "",
            recipient=rcpt_addr,
            subject=parsed.get("subject") or "(Sem assunto)",
            body_text=parsed.get("body_text") or "",
            body_html=parsed.get("body_html") or "",
            message_id=parsed.get("message_id"),
            resend_id=parsed.get("resend_id"),
            cc=parsed.get("cc") or "",
            reply_to=parsed.get("reply_to") or "",
            in_reply_to=parsed.get("in_reply_to") or "",
            attachments=parsed.get("attachments"),
            received_at=orig_ts,
        )
        created_ids.append(eid)
    return created_ids


async def api_inbound_resend(request: Request):
    """Recebe eventos `email.received` da Resend (assinatura Svix whsec_...)."""
    raw_body = await request.body()
    wh_secret = os.getenv("RESEND_WEBHOOK_SECRET", "").strip()
    inbound_secret = os.getenv("INBOUND_WEBHOOK_SECRET", "").strip()

    if wh_secret:
        if not mail_transport.verify_svix_signature(raw_body, request.headers, wh_secret):
            return JSONResponse({"error": "Invalid Svix signature"}, status_code=401)
        svix_id = (request.headers.get("svix-id") or "").strip() or hashlib.sha256(raw_body).hexdigest()
        with db.get_conn() as conn:
            if not db.register_webhook_event(conn, f"svix:{svix_id}", ttl_seconds=600):
                return JSONResponse({"error": "Duplicate Svix event (replay rejected)"}, status_code=409)
    elif inbound_secret:
        hdr = (request.headers.get("x-webhook-secret") or "").strip()
        if not hdr or not hmac.compare_digest(hdr, inbound_secret):
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
    else:
        return JSONResponse({"error": "RESEND_WEBHOOK_SECRET não configurado."}, status_code=503)

    event = json.loads(raw_body.decode("utf-8", errors="replace") or "{}")
    if event.get("type") != "email.received":
        return JSONResponse({"received": True, "ignored": True})

    data = event.get("data") or {}
    email_id = str(data.get("email_id") or data.get("id") or "").strip()
    if not email_id:
        return JSONResponse({"error": "email_id ausente no evento."}, status_code=400)

    if data.get("raw_email"):
        parsed = mail_transport.parse_raw_email(
            str(data["raw_email"]),
            fallback_sender=str(data.get("from") or ""),
            fallback_recipient=", ".join(data.get("to") or []) if isinstance(data.get("to"), list) else str(data.get("to") or ""),
        )
        parsed["resend_id"] = email_id
        parsed["recipients"] = data.get("to") if isinstance(data.get("to"), list) else [parsed["recipient"]]
    else:
        try:
            parsed = mail_transport.fetch_resend_received_email(email_id)
        except Exception as e:
            return JSONResponse({"error": f"Falha ao buscar e-mail recebido na Resend: {e}"}, status_code=502)

    with db.get_conn() as conn:
        ids = _ingest_resend_email_dict(conn, parsed)
    return JSONResponse({"received": True, "email_ids": ids})


async def api_inbound_sync(request: Request):
    """Sincroniza manualmente os últimos e-mails recebidos na API Receiving da Resend."""
    with db.get_conn() as conn:
        user = _current_user(request, conn)
        if not user:
            return JSONResponse({"error": "Unauthorized"}, status_code=401)

        items = mail_transport.list_resend_received_emails(limit=30)
        imported = 0
        for item in items:
            rid = str(item.get("id") or "").strip()
            mid_hdr = str(item.get("message_id") or "").strip() or None
            if not rid:
                continue
            if db.is_email_deleted(conn, resend_id=rid, message_id=mid_hdr):
                continue
            exists = conn.execute("SELECT 1 FROM emails WHERE resend_id = ? LIMIT 1", (rid,)).fetchone()
            if exists:
                continue
            if mid_hdr and conn.execute("SELECT 1 FROM emails WHERE message_id = ? LIMIT 1", (mid_hdr,)).fetchone():
                continue
            try:
                parsed = mail_transport.fetch_resend_received_email(rid)
                created = [x for x in _ingest_resend_email_dict(conn, parsed) if x]
                imported += len(created)
            except Exception:
                continue
        return JSONResponse({"success": True, "checked": len(items), "imported": imported})


def create_app() -> Starlette:
    db.init_db()
    routes = [
        Route("/", home_page, methods=["GET"]),
        Route("/login", login_page, methods=["GET"]),
        Route("/privacidade", privacy_page, methods=["GET"]),
        Route("/.well-known/security.txt", security_txt_route, methods=["GET"]),
        Route("/health", health_route, methods=["GET"]),
        Route("/manifest.json", manifest_route, methods=["GET"]),
        Route("/icon.svg", icon_svg_route, methods=["GET"]),
        Route("/sw.js", sw_js_route, methods=["GET"]),
        Route("/api/login", api_login, methods=["POST"]),
        Route("/api/logout", api_logout, methods=["POST"]),
        Route("/api/me", api_me, methods=["GET"]),
        Route("/api/profile", api_profile, methods=["PATCH"]),
        Route("/api/stats", api_stats, methods=["GET"]),
        Route("/api/labels", api_labels, methods=["GET", "POST"]),
        Route("/api/labels/{label_id}", api_label_delete, methods=["DELETE"]),
        Route("/api/templates", api_templates, methods=["GET", "POST"]),
        Route("/api/templates/{template_id}", api_template_delete, methods=["DELETE"]),
        Route("/api/domains", api_domains, methods=["GET", "POST"]),
        Route("/api/domains/health", api_domains_health, methods=["GET"]),
        Route("/api/domains/{domain_id}", api_domain_delete, methods=["DELETE"]),
        Route("/api/rules", api_rules, methods=["GET", "POST"]),
        Route("/api/rules/run", api_rules_run, methods=["POST"]),
        Route("/api/rules/{rule_id}", api_rule_delete, methods=["DELETE"]),
        Route("/api/mailboxes", api_mailboxes, methods=["GET", "POST"]),
        Route("/api/mailboxes/{mailbox_id}", api_mailbox_detail, methods=["PATCH", "DELETE"]),
        Route("/api/mailboxes/{mailbox_id}/share", api_share_mailbox, methods=["POST"]),
        Route("/api/users", api_users, methods=["GET", "POST"]),
        Route("/api/contacts", api_contacts, methods=["GET", "POST"]),
        Route("/api/contacts/{contact_id}", api_contact_detail, methods=["PATCH", "DELETE"]),
        Route("/api/api-keys", api_keys_route, methods=["GET", "POST"]),
        Route("/api/api-keys/{key_id}", api_key_delete, methods=["DELETE"]),
        Route("/api/settings", api_settings, methods=["GET", "POST"]),
        Route("/api/emails", api_emails, methods=["GET"]),
        Route("/api/emails/bulk", api_emails_bulk, methods=["POST"]),
        Route("/api/emails/mark-all-read", api_mark_all_read, methods=["POST"]),
        Route("/api/emails/{email_id}", api_email_detail, methods=["GET", "PATCH", "DELETE"]),
        Route("/api/emails/{email_id}/attachments.zip", api_email_attachments_zip, methods=["GET"]),
        Route("/api/emails/{email_id}/snooze", api_email_snooze, methods=["POST"]),
        Route("/api/emails/{email_id}/block-sender", api_block_sender_from_email, methods=["POST"]),
        Route("/api/ai/assist", api_ai_assist, methods=["POST"]),
        Route("/api/shield/status", api_shield_status, methods=["GET"]),
        Route("/api/shield/feedback", api_shield_feedback, methods=["POST"]),
        Route("/api/shield/hashes", api_shield_hashes, methods=["GET", "POST"]),
        Route("/api/trash/empty", api_empty_trash, methods=["POST"]),
        Route("/api/attachments/{att_id}", api_attachment_download, methods=["GET"]),
        Route("/api/drafts", api_drafts, methods=["POST"]),
        Route("/api/send", api_send, methods=["POST"]),
        Route("/api/v1/send", api_send, methods=["POST"]),
        Route("/api/inbound", api_inbound, methods=["POST"]),
        Route("/api/v1/inbound", api_inbound, methods=["POST"]),
        Route("/api/inbound/resend", api_inbound_resend, methods=["POST"]),
        Route("/api/v1/inbound/resend", api_inbound_resend, methods=["POST"]),
        Route("/api/inbound/sync", api_inbound_sync, methods=["POST"]),
    ]
    app = Starlette(routes=routes)
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(SecurityHeadersMiddleware)
    return app


app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "3457")))
