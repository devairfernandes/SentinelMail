"""Camada de persistência SQLite v3.0: caixas compartilhadas, threads, etiquetas, modelos rápidos e escudo anti-phishing."""

from __future__ import annotations

import base64
import email.utils
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import security_ai

DEFAULT_DB_PATH = Path(os.getenv("DATA_DIR", Path(__file__).resolve().parent / "data")) / "sentinel_mail.sqlite"
VALID_FOLDERS = ("inbox", "sent", "drafts", "snoozed", "archive", "spam", "trash")

DEFAULT_LABELS = [
    ("lbl_urgente", "Urgente", "#ef4444"),
    ("lbl_clientes", "Clientes", "#10b981"),
    ("lbl_financeiro", "Financeiro", "#f59e0b"),
    ("lbl_dmarc", "DMARC & Segurança", "#38bdf8"),
    ("lbl_equipe", "Equipe / RH", "#a855f7"),
]

DEFAULT_TEMPLATES = [
    (
        "tpl_confirmacao",
        "Confirmação de Recebimento",
        "",
        "<p>Olá,</p><p>Confirmamos o recebimento da sua mensagem. Nossa equipe já está analisando e retornaremos em breve.</p><p>Atenciosamente,</p>",
    ),
    (
        "tpl_suporte",
        "Atendimento Técnico / Suporte",
        "",
        "<p>Olá,</p><p>Recebemos sua solicitação de suporte e já aplicamos a verificação necessária. Poderia confirmar se está tudo funcionando normalmente do seu lado?</p><p>À disposição,</p>",
    ),
    (
        "tpl_lgpd",
        "Resposta Padrão Privacidade / LGPD",
        "",
        "<p>Prezado(a),</p><p>Em atenção à sua solicitação referente à proteção de dados (Lei nº 13.709/2018 — LGPD), informamos que seu pedido foi registrado pelo nosso canal de Privacidade.</p><p>Atenciosamente,<br>Encarregado de Dados (DPO)</p>",
    ),
]


def now_utc_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _session_secret() -> bytes:
    raw = os.getenv("SESSION_SECRET", "").strip() or os.getenv("INBOUND_WEBHOOK_SECRET", "").strip()
    if not raw:
        raw = "sentinel-mail-dev-secret-change-me"
    return raw.encode("utf-8")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1, dklen=32)
    return f"scrypt${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt_b64, dk_b64 = stored.split("$", 2)
        if scheme != "scrypt":
            return False
        salt = base64.b64decode(salt_b64)
        expected = base64.b64decode(dk_b64)
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1, dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def sign_session(user_id: str, ttl_seconds: int = 30 * 86400) -> str:
    exp = int(time.time()) + ttl_seconds
    payload = f"{user_id}:{exp}"
    sig = hmac.new(_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}:{sig}"


def verify_session(token: str) -> str | None:
    try:
        user_id, exp_str, sig = (token or "").split(":", 2)
        if int(exp_str) < int(time.time()):
            return None
        expected = hmac.new(_session_secret(), f"{user_id}:{exp_str}".encode("utf-8"), hashlib.sha256).hexdigest()
        return user_id if hmac.compare_digest(sig, expected) else None
    except Exception:
        return None


def extract_email_address(raw: str) -> tuple[str, str]:
    name, addr = email.utils.parseaddr(raw or "")
    addr = (addr or "").strip().lower()
    if not addr and "@" in (raw or ""):
        addr = (raw or "").strip().lower()
    return (name or "").strip(), addr


@contextmanager
def get_conn(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    target = Path(db_path or os.getenv("SENTINEL_MAIL_DB", DEFAULT_DB_PATH))
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    try:
        yield conn
    finally:
        conn.close()


def save_attachments(conn: sqlite3.Connection, email_id: str, attachments: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    meta_list: list[dict[str, Any]] = []
    for item in attachments or []:
        filename = str(item.get("filename") or "anexo").strip() or "anexo"
        ctype = str(item.get("content_type") or "application/octet-stream").strip()
        cid = item.get("content_id")
        raw_data = item.get("data")
        if raw_data is None and item.get("content_base64"):
            try:
                raw_data = base64.b64decode(item["content_base64"])
            except Exception:
                raw_data = b""
        if isinstance(raw_data, str):
            raw_data = raw_data.encode("utf-8")
        if raw_data is not None:
            att_id = f"att_{uuid.uuid4().hex[:20]}"
            size = len(raw_data)
            conn.execute(
                """
                INSERT INTO attachments (id, email_id, filename, content_type, size, content_id, data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (att_id, email_id, filename, ctype, size, cid, sqlite3.Binary(raw_data)),
            )
            meta_list.append({"id": att_id, "filename": filename, "content_type": ctype, "size": size})
        else:
            meta_list.append(
                {
                    "id": item.get("id") or "",
                    "filename": filename,
                    "content_type": ctype,
                    "size": int(item.get("size") or 0),
                }
            )
    conn.execute(
        "UPDATE emails SET attachments_json = ? WHERE id = ?",
        (json.dumps(meta_list, ensure_ascii=False), email_id),
    )
    return meta_list


def _migrate_schema(conn: sqlite3.Connection) -> None:
    mbox_cols = {r[1] for r in conn.execute("PRAGMA table_info(mailboxes)").fetchall()}
    if "signature" not in mbox_cols:
        conn.execute("ALTER TABLE mailboxes ADD COLUMN signature TEXT NOT NULL DEFAULT ''")

    master = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='emails'").fetchone()
    email_ddl = (master[0] if master else "") or ""
    email_cols = {r[1] for r in conn.execute("PRAGMA table_info(emails)").fetchall()}
    needs_rebuild = ("'drafts'" not in email_ddl) or ("'spam'" not in email_ddl) or ("'snoozed'" not in email_ddl)

    if needs_rebuild and email_cols:
        conn.execute("PRAGMA foreign_keys = OFF;")
        conn.executescript(
            """
            CREATE TABLE emails_v3 (
                id TEXT PRIMARY KEY,
                mailbox_id TEXT NOT NULL REFERENCES mailboxes(id) ON DELETE CASCADE,
                folder TEXT NOT NULL DEFAULT 'inbox' CHECK(folder IN ('inbox', 'sent', 'drafts', 'snoozed', 'archive', 'spam', 'trash')),
                message_id TEXT,
                resend_id TEXT,
                sender TEXT NOT NULL DEFAULT '',
                recipient TEXT NOT NULL DEFAULT '',
                cc TEXT NOT NULL DEFAULT '',
                bcc TEXT NOT NULL DEFAULT '',
                reply_to TEXT NOT NULL DEFAULT '',
                in_reply_to TEXT NOT NULL DEFAULT '',
                subject TEXT NOT NULL DEFAULT '',
                thread_key TEXT NOT NULL DEFAULT '',
                body_text TEXT NOT NULL DEFAULT '',
                body_html TEXT NOT NULL DEFAULT '',
                attachments_json TEXT NOT NULL DEFAULT '[]',
                labels_json TEXT NOT NULL DEFAULT '[]',
                risk_score INTEGER NOT NULL DEFAULT 0,
                risk_level TEXT NOT NULL DEFAULT 'safe',
                risk_reasons_json TEXT NOT NULL DEFAULT '[]',
                snooze_until DATETIME,
                is_read INTEGER NOT NULL DEFAULT 0,
                is_starred INTEGER NOT NULL DEFAULT 0,
                received_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.execute(
            """
            INSERT INTO emails_v3 (
                id, mailbox_id, folder, message_id, sender, recipient, subject,
                body_text, body_html, attachments_json, is_read, is_starred, received_at
            )
            SELECT
                id, mailbox_id,
                CASE WHEN folder IN ('inbox', 'sent', 'drafts', 'snoozed', 'archive', 'spam', 'trash') THEN folder ELSE 'inbox' END,
                message_id, sender, recipient, subject, body_text, body_html, attachments_json, is_read, is_starred,
                CASE
                    WHEN typeof(received_at) = 'integer'
                      OR (typeof(received_at) = 'text' AND received_at GLOB '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]*')
                    THEN datetime(CAST(received_at AS INTEGER), 'unixepoch')
                    ELSE COALESCE(received_at, CURRENT_TIMESTAMP)
                END
            FROM emails
            """
        )
        conn.execute("DROP TABLE emails;")
        conn.execute("ALTER TABLE emails_v3 RENAME TO emails;")
        conn.execute("PRAGMA foreign_keys = ON;")
        email_cols = {r[1] for r in conn.execute("PRAGMA table_info(emails)").fetchall()}

    for col_name, col_def in [
        ("resend_id", "TEXT"),
        ("cc", "TEXT NOT NULL DEFAULT ''"),
        ("bcc", "TEXT NOT NULL DEFAULT ''"),
        ("reply_to", "TEXT NOT NULL DEFAULT ''"),
        ("in_reply_to", "TEXT NOT NULL DEFAULT ''"),
        ("thread_key", "TEXT NOT NULL DEFAULT ''"),
        ("labels_json", "TEXT NOT NULL DEFAULT '[]'"),
        ("risk_score", "INTEGER NOT NULL DEFAULT 0"),
        ("risk_level", "TEXT NOT NULL DEFAULT 'safe'"),
        ("risk_reasons_json", "TEXT NOT NULL DEFAULT '[]'"),
        ("ai_category", "TEXT NOT NULL DEFAULT 'legitimo'"),
        ("snooze_until", "DATETIME"),
    ]:
        if col_name not in email_cols:
            conn.execute(f"ALTER TABLE emails ADD COLUMN {col_name} {col_def}")

    conn.execute("CREATE INDEX IF NOT EXISTS idx_emails_mailbox_folder ON emails(mailbox_id, folder, received_at DESC);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_emails_message_id ON emails(message_id);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_emails_resend_id ON emails(resend_id);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_emails_thread_key ON emails(thread_key);")

    # Normaliza eventuais timestamps Unix
    conn.execute(
        """
        UPDATE emails
        SET received_at = datetime(CAST(received_at AS INTEGER), 'unixepoch')
        WHERE typeof(received_at) = 'integer'
           OR (typeof(received_at) = 'text' AND received_at GLOB '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]*')
        """
    )

    # Converte relatórios ZIP salvos como b'PK...' em anexos binários reais
    pk_rows = conn.execute(
        "SELECT id, body_text, attachments_json FROM emails WHERE body_text LIKE 'b''PK%' OR body_text LIKE 'b\"PK%'"
    ).fetchall()
    for pr in pk_rows:
        raw_zip = security_ai.extract_zip_from_python_bytes_repr(pr["body_text"])
        existing_atts = json.loads(pr["attachments_json"] or "[]")
        if raw_zip and not existing_atts:
            save_attachments(
                conn,
                pr["id"],
                [{"filename": "dmarc-report.zip", "content_type": "application/zip", "data": raw_zip}],
            )
        conn.execute(
            "UPDATE emails SET body_text = 'Relatório DMARC autenticado em anexo.', body_html = '<p>Relatório automático de entregabilidade DMARC em anexo (veja a tabela decodificada acima).</p>' WHERE id = ?",
            (pr["id"],),
        )

    # Preenche thread_key e análise anti-phishing para e-mails ainda sem thread_key
    unscored = conn.execute(
        "SELECT id, folder, sender, recipient, reply_to, subject, body_text, body_html, attachments_json FROM emails WHERE thread_key = ''"
    ).fetchall()
    if unscored:
        our_doms = {r[0].lower() for r in conn.execute("SELECT hostname FROM domains").fetchall()}
        for er in unscored:
            tkey = security_ai.compute_thread_key(er["subject"])
            if er["folder"] in ("sent", "drafts"):
                sec = {"risk_score": 0, "level": "safe", "reasons": []}
            else:
                atts = json.loads(er["attachments_json"] or "[]")
                has_dmarc = any(str(a.get("filename", "")).lower().endswith((".xml", ".zip", ".gz")) for a in atts)
                sec = security_ai.analyze_email_security(
                    sender=er["sender"],
                    recipient=er["recipient"],
                    subject=er["subject"],
                    body_text=er["body_text"],
                    body_html=er["body_html"],
                    reply_to=er["reply_to"],
                    our_domains=our_doms,
                    has_dmarc_attachment=has_dmarc,
                )
            conn.execute(
                "UPDATE emails SET thread_key = ?, risk_score = ?, risk_level = ?, risk_reasons_json = ? WHERE id = ?",
                (tkey, sec["risk_score"], sec["level"], json.dumps(sec["reasons"], ensure_ascii=False), er["id"]),
            )

    _init_fts_index(conn)
    import shield_ai

    shield_ai.bayes_shield._ensure_tables(conn)


def _init_fts_index(conn: sqlite3.Connection) -> None:
    """Inicializa índice Full-Text Search (FTS5) sincronizado via triggers para busca instantânea."""
    try:
        try:
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS emails_fts USING fts5(
                    email_id UNINDEXED,
                    subject,
                    sender,
                    recipient,
                    cc,
                    body_text,
                    tokenize='unicode61 remove_diacritics 2'
                );
                """
            )
        except sqlite3.OperationalError:
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS emails_fts USING fts5(
                    email_id UNINDEXED,
                    subject,
                    sender,
                    recipient,
                    cc,
                    body_text,
                    tokenize='unicode61 remove_diacritics 1'
                );
                """
            )

        conn.executescript(
            """
            CREATE TRIGGER IF NOT EXISTS trg_emails_fts_ai AFTER INSERT ON emails BEGIN
                INSERT INTO emails_fts(email_id, subject, sender, recipient, cc, body_text)
                VALUES (new.id, new.subject, new.sender, new.recipient, new.cc, new.body_text);
            END;

            CREATE TRIGGER IF NOT EXISTS trg_emails_fts_ad AFTER DELETE ON emails BEGIN
                DELETE FROM emails_fts WHERE email_id = old.id;
            END;

            CREATE TRIGGER IF NOT EXISTS trg_emails_fts_au AFTER UPDATE OF subject, sender, recipient, cc, body_text ON emails BEGIN
                DELETE FROM emails_fts WHERE email_id = old.id;
                INSERT INTO emails_fts(email_id, subject, sender, recipient, cc, body_text)
                VALUES (new.id, new.subject, new.sender, new.recipient, new.cc, new.body_text);
            END;
            """
        )

        total_emails = conn.execute("SELECT COUNT(*) FROM emails").fetchone()[0]
        total_fts = conn.execute("SELECT COUNT(*) FROM emails_fts").fetchone()[0]
        if total_emails != total_fts:
            conn.execute("DELETE FROM emails_fts;")
            conn.execute(
                """
                INSERT INTO emails_fts(email_id, subject, sender, recipient, cc, body_text)
                SELECT id, subject, sender, recipient, cc, body_text FROM emails;
                """
            )
    except sqlite3.OperationalError:
        pass


_SEARCH_OP_RE = re.compile(r'\b(from|to|subject|has|is|after|before|date):("([^"]+)"|(\S+))', re.IGNORECASE)


def build_search_filter_sql(conn: sqlite3.Connection, raw_query: str) -> tuple[str, list[Any]]:
    """Converte busca com operadores estilo Gmail + termos livres em SQL parametrizado com FTS5."""
    q = (raw_query or "").strip()
    if not q:
        return "", []

    clauses: list[str] = []
    params: list[Any] = []

    def _consume_op(match: re.Match[str]) -> str:
        op = match.group(1).lower()
        val = (match.group(3) or match.group(4) or "").strip().lower()
        if not val:
            return " "
        if op == "from":
            clauses.append("lower(e.sender) LIKE ?")
            params.append(f"%{val}%")
        elif op == "to":
            clauses.append("(lower(e.recipient) LIKE ? OR lower(e.cc) LIKE ?)")
            params.extend([f"%{val}%", f"%{val}%"])
        elif op == "subject":
            clauses.append("lower(e.subject) LIKE ?")
            params.append(f"%{val}%")
        elif op == "has" and val in ("attachment", "attachments", "att", "anexo"):
            clauses.append("e.attachments_json NOT IN ('', '[]')")
        elif op == "is":
            if val in ("unread", "naolido"):
                clauses.append("e.is_read = 0")
            elif val in ("read", "lido"):
                clauses.append("e.is_read = 1")
            elif val in ("starred", "fav", "favorito"):
                clauses.append("e.is_starred = 1")
            elif val == "dmarc":
                clauses.append("e.risk_level = 'dmarc'")
            elif val in ("risk", "suspicious", "suspeito", "phishing"):
                clauses.append("e.risk_level IN ('critical', 'warning')")
            elif val in ("today", "hoje"):
                clauses.append("substr(e.received_at, 1, 10) = ?")
                params.append(now_utc_str()[:10])
        elif op == "date" and val in ("today", "hoje"):
            clauses.append("substr(e.received_at, 1, 10) = ?")
            params.append(now_utc_str()[:10])
        elif op == "after":
            clauses.append("e.received_at >= ?")
            params.append(val)
        elif op == "before":
            clauses.append("e.received_at <= ?")
            params.append(val + " 23:59:59" if len(val) == 10 else val)
        return " "

    free_text = _SEARCH_OP_RE.sub(_consume_op, q).strip()
    if free_text:
        words = [w for w in re.findall(r"\w+", free_text, flags=re.UNICODE) if w]
        has_fts = bool(
            conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='emails_fts'").fetchone()
        )
        if words and has_fts:
            fts_expr = " AND ".join(f'"{w}"*' for w in words[:12])
            clauses.append("e.id IN (SELECT email_id FROM emails_fts WHERE emails_fts MATCH ?)")
            params.append(fts_expr)
        else:
            like = f"%{free_text.lower()}%"
            clauses.append(
                "(lower(e.subject) LIKE ? OR lower(e.sender) LIKE ? OR lower(e.recipient) LIKE ? OR lower(e.cc) LIKE ? OR lower(e.body_text) LIKE ?)"
            )
            params.extend([like, like, like, like, like])

    if not clauses:
        return "", []
    return " AND " + " AND ".join(clauses), params


def init_db(db_path: Path | None = None) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'member' CHECK(role IN ('admin', 'member')),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS domains (
                id TEXT PRIMARY KEY,
                hostname TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                routing_status TEXT NOT NULL DEFAULT 'manual',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS mailboxes (
                id TEXT PRIMARY KEY,
                address TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                signature TEXT NOT NULL DEFAULT '',
                is_shared INTEGER NOT NULL DEFAULT 0,
                owner_id TEXT REFERENCES users(id) ON DELETE SET NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS mailbox_members (
                mailbox_id TEXT NOT NULL REFERENCES mailboxes(id) ON DELETE CASCADE,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                can_send INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (mailbox_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS emails (
                id TEXT PRIMARY KEY,
                mailbox_id TEXT NOT NULL REFERENCES mailboxes(id) ON DELETE CASCADE,
                folder TEXT NOT NULL DEFAULT 'inbox' CHECK(folder IN ('inbox', 'sent', 'drafts', 'snoozed', 'archive', 'spam', 'trash')),
                message_id TEXT,
                resend_id TEXT,
                sender TEXT NOT NULL DEFAULT '',
                recipient TEXT NOT NULL DEFAULT '',
                cc TEXT NOT NULL DEFAULT '',
                bcc TEXT NOT NULL DEFAULT '',
                reply_to TEXT NOT NULL DEFAULT '',
                in_reply_to TEXT NOT NULL DEFAULT '',
                subject TEXT NOT NULL DEFAULT '',
                thread_key TEXT NOT NULL DEFAULT '',
                body_text TEXT NOT NULL DEFAULT '',
                body_html TEXT NOT NULL DEFAULT '',
                attachments_json TEXT NOT NULL DEFAULT '[]',
                labels_json TEXT NOT NULL DEFAULT '[]',
                risk_score INTEGER NOT NULL DEFAULT 0,
                risk_level TEXT NOT NULL DEFAULT 'safe',
                risk_reasons_json TEXT NOT NULL DEFAULT '[]',
                snooze_until DATETIME,
                is_read INTEGER NOT NULL DEFAULT 0,
                is_starred INTEGER NOT NULL DEFAULT 0,
                received_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS attachments (
                id TEXT PRIMARY KEY,
                email_id TEXT NOT NULL REFERENCES emails(id) ON DELETE CASCADE,
                filename TEXT NOT NULL,
                content_type TEXT NOT NULL DEFAULT 'application/octet-stream',
                size INTEGER NOT NULL DEFAULT 0,
                content_id TEXT,
                data BLOB NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_attachments_email_id ON attachments(email_id);

            CREATE TABLE IF NOT EXISTS contacts (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL DEFAULT 'auto',
                blocked INTEGER NOT NULL DEFAULT 0,
                last_seen_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS api_keys (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                prefix TEXT NOT NULL,
                key_sha256 TEXT UNIQUE NOT NULL,
                mailbox_id TEXT REFERENCES mailboxes(id) ON DELETE SET NULL,
                scopes TEXT NOT NULL DEFAULT '["send"]',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_used_at DATETIME
            );

            CREATE TABLE IF NOT EXISTS labels (
                id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                color TEXT NOT NULL DEFAULT '#38bdf8',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS templates (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                subject TEXT NOT NULL DEFAULT '',
                body_html TEXT NOT NULL DEFAULT '',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS rules (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                field TEXT NOT NULL DEFAULT 'subject',
                operator TEXT NOT NULL DEFAULT 'contains',
                pattern TEXT NOT NULL,
                action_folder TEXT NOT NULL DEFAULT '',
                action_label_id TEXT NOT NULL DEFAULT '',
                mark_read INTEGER NOT NULL DEFAULT 0,
                enabled INTEGER NOT NULL DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS deleted_emails (
                key TEXT PRIMARY KEY,
                deleted_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS webhook_replay_guard (
                event_key TEXT PRIMARY KEY,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS send_rate_limits (
                bucket_key TEXT NOT NULL,
                window_start INTEGER NOT NULL,
                count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (bucket_key, window_start)
            );
            """
        )
        _migrate_schema(conn)

        if conn.execute("SELECT COUNT(*) FROM labels").fetchone()[0] == 0:
            for lid, lname, lcol in DEFAULT_LABELS:
                conn.execute("INSERT OR IGNORE INTO labels (id, name, color) VALUES (?, ?, ?)", (lid, lname, lcol))

        if conn.execute("SELECT COUNT(*) FROM templates").fetchone()[0] == 0:
            for tid, ttitle, tsubj, thtml in DEFAULT_TEMPLATES:
                conn.execute(
                    "INSERT OR IGNORE INTO templates (id, title, subject, body_html) VALUES (?, ?, ?, ?)",
                    (tid, ttitle, tsubj, thtml),
                )

        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            admin_email = os.getenv("ADMIN_EMAIL", "admin@sentineldns.net").strip().lower()
            admin_pass = os.getenv("ADMIN_PASSWORD", "SentinelMail#2026").strip()
            default_box = os.getenv("DEFAULT_MAILBOX", admin_email).strip().lower()
            uid = str(uuid.uuid4())
            mid = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO users (id, email, name, password_hash, role) VALUES (?, ?, ?, ?, 'admin')",
                (uid, admin_email, "Administrador", hash_password(admin_pass)),
            )
            conn.execute(
                "INSERT INTO mailboxes (id, address, display_name, is_shared, owner_id) VALUES (?, ?, ?, 1, ?)",
                (mid, default_box, "Caixa Principal", uid),
            )
            conn.execute(
                "INSERT INTO mailbox_members (mailbox_id, user_id, can_send) VALUES (?, ?, 1)",
                (mid, uid),
            )
            if "@" in default_box:
                dom = default_box.split("@", 1)[1]
                conn.execute(
                    "INSERT OR IGNORE INTO domains (id, hostname, status, routing_status) VALUES (?, ?, 'active', 'manual')",
                    (str(uuid.uuid4()), dom),
                )
        conn.commit()


def get_branding(conn: sqlite3.Connection) -> dict[str, str]:
    rows = conn.execute("SELECT key, value FROM app_settings WHERE key IN ('brand_name', 'brand_color')").fetchall()
    cfg = {r["key"]: r["value"] for r in rows}
    return {
        "brand_name": (cfg.get("brand_name") or os.getenv("BRAND_NAME") or "Sentinel Mail").strip(),
        "brand_color": (cfg.get("brand_color") or os.getenv("BRAND_COLOR") or "#38bdf8").strip(),
    }


def set_branding(conn: sqlite3.Connection, brand_name: str, brand_color: str) -> None:
    if brand_name:
        conn.execute(
            "INSERT INTO app_settings (key, value) VALUES ('brand_name', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (brand_name.strip()[:60],),
        )
    if brand_color:
        conn.execute(
            "INSERT INTO app_settings (key, value) VALUES ('brand_color', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (brand_color.strip()[:20],),
        )
    conn.commit()


def upsert_contact(conn: sqlite3.Connection, raw_addr: str, source: str = "auto", blocked: int | None = None) -> None:
    for _, addr in email.utils.getaddresses([raw_addr or ""]):
        clean = (addr or "").strip().lower()
        if not clean or "@" not in clean:
            continue
        name, _ = extract_email_address(raw_addr)
        cid = f"cnt_{uuid.uuid4().hex[:16]}"
        blk_val = 1 if blocked else 0
        conn.execute(
            """
            INSERT INTO contacts (id, email, display_name, source, blocked, last_seen_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(email) DO UPDATE SET
                display_name = CASE WHEN excluded.display_name != '' THEN excluded.display_name ELSE contacts.display_name END,
                blocked = CASE WHEN ? IS NOT NULL THEN ? ELSE contacts.blocked END,
                last_seen_at = excluded.last_seen_at
            """,
            (cid, clean, name, source, blk_val, now_utc_str(), blocked, blk_val),
        )


def is_contact_blocked(conn: sqlite3.Connection, raw_sender: str) -> bool:
    _, clean = extract_email_address(raw_sender)
    if not clean:
        return False
    row = conn.execute("SELECT blocked FROM contacts WHERE lower(email) = ?", (clean,)).fetchone()
    return bool(row and row["blocked"])


def user_can_access_mailbox(conn: sqlite3.Connection, user: sqlite3.Row | dict[str, Any], mailbox_id: str) -> bool:
    if user["role"] == "admin":
        return True
    row = conn.execute(
        """
        SELECT 1 FROM mailboxes m
        LEFT JOIN mailbox_members mm ON mm.mailbox_id = m.id AND mm.user_id = ?
        WHERE m.id = ? AND (m.owner_id = ? OR mm.user_id IS NOT NULL)
        """,
        (user["id"], mailbox_id, user["id"]),
    ).fetchone()
    return row is not None


def list_accessible_mailboxes(conn: sqlite3.Connection, user: sqlite3.Row | dict[str, Any]) -> list[dict[str, Any]]:
    if user["role"] == "admin":
        rows = conn.execute(
            """
            SELECT m.*,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'inbox' AND e.is_read = 0) AS unread_count,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'inbox') AS inbox_count,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'sent') AS sent_count
            FROM mailboxes m ORDER BY m.created_at ASC
            """
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT DISTINCT m.*,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'inbox' AND e.is_read = 0) AS unread_count,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'inbox') AS inbox_count,
              (SELECT COUNT(*) FROM emails e WHERE e.mailbox_id = m.id AND e.folder = 'sent') AS sent_count
            FROM mailboxes m
            LEFT JOIN mailbox_members mm ON mm.mailbox_id = m.id AND mm.user_id = ?
            WHERE m.owner_id = ? OR mm.user_id IS NOT NULL
            ORDER BY m.created_at ASC
            """,
            (user["id"], user["id"]),
        ).fetchall()
    return [dict(r) for r in rows]


def get_folder_counts(conn: sqlite3.Connection, user: sqlite3.Row | dict[str, Any], mailbox_id: str = "") -> dict[str, Any]:
    if mailbox_id:
        if not user_can_access_mailbox(conn, user, mailbox_id):
            return {}
        allowed_ids = [mailbox_id]
    else:
        allowed_ids = [m["id"] for m in list_accessible_mailboxes(conn, user)]
    if not allowed_ids:
        return {f: {"total": 0, "unread": 0} for f in (*VALID_FOLDERS, "starred")}

    ph = ",".join("?" for _ in allowed_ids)
    rows = conn.execute(
        f"""
        SELECT folder,
               COUNT(*) AS total,
               SUM(CASE WHEN is_read = 0 THEN 1 ELSE 0 END) AS unread
        FROM emails
        WHERE mailbox_id IN ({ph})
        GROUP BY folder
        """,
        allowed_ids,
    ).fetchall()
    result: dict[str, Any] = {f: {"total": 0, "unread": 0} for f in VALID_FOLDERS}
    for r in rows:
        result[r["folder"]] = {"total": int(r["total"] or 0), "unread": int(r["unread"] or 0)}

    star_row = conn.execute(
        f"SELECT COUNT(*) AS total, SUM(CASE WHEN is_read = 0 THEN 1 ELSE 0 END) AS unread FROM emails WHERE mailbox_id IN ({ph}) AND is_starred = 1 AND folder != 'trash'",
        allowed_ids,
    ).fetchone()
    result["starred"] = {
        "total": int((star_row["total"] if star_row else 0) or 0),
        "unread": int((star_row["unread"] if star_row else 0) or 0),
    }
    return result


def record_deleted_email(conn: sqlite3.Connection, resend_id: str | None = None, message_id: str | None = None) -> None:
    """Registra tombstone de e-mail excluído definitivamente para nunca voltar na sincronização."""
    now = now_utc_str()
    if resend_id:
        conn.execute(
            "INSERT OR IGNORE INTO deleted_emails (key, deleted_at) VALUES (?, ?)",
            (f"resend:{resend_id.strip()}", now),
        )
    if message_id:
        conn.execute(
            "INSERT OR IGNORE INTO deleted_emails (key, deleted_at) VALUES (?, ?)",
            (f"mid:{message_id.strip()}", now),
        )


def is_email_deleted(conn: sqlite3.Connection, resend_id: str | None = None, message_id: str | None = None) -> bool:
    if resend_id:
        if conn.execute("SELECT 1 FROM deleted_emails WHERE key = ?", (f"resend:{resend_id.strip()}",)).fetchone():
            return True
    if message_id:
        if conn.execute("SELECT 1 FROM deleted_emails WHERE key = ?", (f"mid:{message_id.strip()}",)).fetchone():
            return True
    return False


def store_inbound_email(
    conn: sqlite3.Connection,
    sender: str,
    recipient: str,
    subject: str,
    body_text: str,
    body_html: str,
    message_id: str | None = None,
    resend_id: str | None = None,
    cc: str = "",
    reply_to: str = "",
    in_reply_to: str = "",
    attachments: list[dict[str, Any]] | None = None,
    received_at: str | None = None,
) -> str:
    _, clean_rcpt = extract_email_address(recipient)
    if not clean_rcpt:
        clean_rcpt = (recipient or "").strip().lower()
    if body_html:
        body_html = security_ai.sanitize_email_html(body_html)

    row = conn.execute("SELECT id FROM mailboxes WHERE lower(address) = ?", (clean_rcpt,)).fetchone()
    if not row:
        mid = f"mbx_{uuid.uuid4().hex[:20]}"
        admin_row = conn.execute("SELECT id FROM users WHERE role = 'admin' ORDER BY created_at ASC LIMIT 1").fetchone()
        owner_id = admin_row["id"] if admin_row else None
        local_part = clean_rcpt.split("@")[0] if "@" in clean_rcpt else clean_rcpt
        conn.execute(
            "INSERT INTO mailboxes (id, address, display_name, is_shared, owner_id) VALUES (?, ?, ?, 1, ?)",
            (mid, clean_rcpt, local_part, owner_id),
        )
        if owner_id:
            conn.execute(
                "INSERT OR IGNORE INTO mailbox_members (mailbox_id, user_id, can_send) VALUES (?, ?, 1)",
                (mid, owner_id),
            )
        if "@" in clean_rcpt:
            dom = clean_rcpt.split("@", 1)[1]
            conn.execute(
                "INSERT OR IGNORE INTO domains (id, hostname, status, routing_status) VALUES (?, ?, 'active', 'auto')",
                (f"dom_{uuid.uuid4().hex[:16]}", dom),
            )
        mailbox_id = mid
    else:
        mailbox_id = row["id"]

    if is_email_deleted(conn, resend_id=resend_id, message_id=message_id):
        return ""

    if resend_id:
        existing = conn.execute(
            "SELECT id FROM emails WHERE mailbox_id = ? AND resend_id = ? LIMIT 1",
            (mailbox_id, resend_id),
        ).fetchone()
        if existing:
            return existing["id"]
    if message_id:
        existing = conn.execute(
            "SELECT id FROM emails WHERE mailbox_id = ? AND message_id = ? LIMIT 1",
            (mailbox_id, message_id),
        ).fetchone()
        if existing:
            return existing["id"]

    import shield_ai

    our_doms = {r[0].lower() for r in conn.execute("SELECT hostname FROM domains").fetchall()}
    has_dmarc = any(str(a.get("filename", "")).lower().endswith((".xml", ".zip", ".gz")) for a in (attachments or []))
    blocked_hashes = shield_ai.get_blocked_hashes(conn)
    sec = security_ai.analyze_email_security(
        sender=sender,
        recipient=clean_rcpt,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        reply_to=reply_to,
        our_domains=our_doms,
        has_dmarc_attachment=has_dmarc,
        attachments=attachments,
        blocked_hashes=blocked_hashes,
        conn=conn,
    )
    auto_labels = ["lbl_dmarc"] if sec["level"] == "dmarc" else []
    recommended = sec.get("recommended_action", "allow")
    if is_contact_blocked(conn, sender) or sec.get("has_malware") or recommended in ("quarantine", "spam"):
        target_folder = "spam"
    else:
        target_folder = "inbox"
    ai_category = sec.get("category", "legitimo")
    tkey = security_ai.compute_thread_key(subject)
    eid = str(uuid.uuid4())
    ts = received_at or now_utc_str()

    conn.execute(
        """
        INSERT INTO emails (
            id, mailbox_id, folder, message_id, resend_id, sender, recipient,
            cc, reply_to, in_reply_to, subject, thread_key, body_text, body_html,
            attachments_json, labels_json, risk_score, risk_level, risk_reasons_json, ai_category, received_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, ?, ?, ?)
        """,
        (
            eid,
            mailbox_id,
            target_folder,
            message_id,
            resend_id,
            sender,
            clean_rcpt,
            cc or "",
            reply_to or "",
            in_reply_to or "",
            subject or "(Sem assunto)",
            tkey,
            body_text or "",
            body_html or "",
            json.dumps(auto_labels),
            sec["risk_score"],
            sec["level"],
            json.dumps(sec["reasons"], ensure_ascii=False),
            ai_category,
            ts,
        ),
    )
    if attachments:
        save_attachments(conn, eid, attachments)
    if sender and sec["level"] != "critical":
        upsert_contact(conn, sender, source="inbound")
    if target_folder == "inbox":
        apply_rules_to_email(conn, eid, sender=sender, recipient=clean_rcpt, subject=subject or "", body_text=body_text or "")
    conn.commit()
    return eid


def wake_due_snoozed_emails(conn: sqlite3.Connection) -> int:
    """Devolve para a Caixa de Entrada os e-mails adiados cujo horário já venceu."""
    now = now_utc_str()
    cur = conn.execute(
        """
        UPDATE emails
        SET folder = 'inbox', snooze_until = NULL, is_read = 0, received_at = ?
        WHERE folder = 'snoozed' AND snooze_until IS NOT NULL AND snooze_until <= ?
        """,
        (now, now),
    )
    if cur.rowcount:
        conn.commit()
    return int(cur.rowcount or 0)


def apply_rules_to_email(
    conn: sqlite3.Connection,
    email_id: str,
    sender: str,
    recipient: str,
    subject: str,
    body_text: str = "",
) -> bool:
    """Aplica regras automáticas ativas a um e-mail; retorna True se alguma regra casou."""
    rules = conn.execute("SELECT * FROM rules WHERE enabled = 1 ORDER BY created_at ASC").fetchall()
    if not rules:
        return False

    fields_map = {
        "sender": (sender or "").lower(),
        "recipient": (recipient or "").lower(),
        "subject": (subject or "").lower(),
        "body": (body_text or "").lower(),
    }
    matched_any = False
    for r in rules:
        pat = (r["pattern"] or "").strip().lower()
        if not pat:
            continue
        haystack = fields_map.get(r["field"], fields_map["subject"])
        is_match = (haystack == pat) if r["operator"] == "equals" else (pat in haystack)
        if not is_match:
            continue

        matched_any = True
        if r["action_folder"] in VALID_FOLDERS:
            conn.execute("UPDATE emails SET folder = ? WHERE id = ?", (r["action_folder"], email_id))
        if r["mark_read"]:
            conn.execute("UPDATE emails SET is_read = 1 WHERE id = ?", (email_id,))
        if r["action_label_id"]:
            row = conn.execute("SELECT labels_json FROM emails WHERE id = ?", (email_id,)).fetchone()
            cur_lbls = json.loads((row["labels_json"] if row else "[]") or "[]")
            if r["action_label_id"] not in cur_lbls:
                cur_lbls.append(r["action_label_id"])
                conn.execute("UPDATE emails SET labels_json = ? WHERE id = ?", (json.dumps(cur_lbls), email_id))
    return matched_any


def create_api_key(conn: sqlite3.Connection, name: str, mailbox_id: str | None = None) -> tuple[str, dict[str, Any]]:
    raw_key = f"ep_{secrets.token_urlsafe(24)}"
    prefix = raw_key[:12]
    key_sha256 = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
    kid = f"key_{uuid.uuid4().hex[:20]}"
    now = now_utc_str()
    conn.execute(
        """
        INSERT INTO api_keys (id, name, prefix, key_sha256, mailbox_id, scopes, created_at)
        VALUES (?, ?, ?, ?, ?, '["send"]', ?)
        """,
        (kid, name.strip() or "API Key", prefix, key_sha256, mailbox_id or None, now),
    )
    conn.commit()
    return raw_key, {"id": kid, "name": name, "prefix": prefix, "mailbox_id": mailbox_id, "created_at": now}


def verify_api_key(conn: sqlite3.Connection, raw_token: str) -> dict[str, Any] | None:
    tok = (raw_token or "").strip()
    if not tok:
        return None
    digest = hashlib.sha256(tok.encode("utf-8")).hexdigest()
    row = conn.execute("SELECT * FROM api_keys WHERE key_sha256 = ?", (digest,)).fetchone()
    if not row:
        return None
    conn.execute("UPDATE api_keys SET last_used_at = ? WHERE id = ?", (now_utc_str(), row["id"]))
    conn.commit()
    return dict(row)


def register_webhook_event(conn: sqlite3.Connection, event_key: str, ttl_seconds: int = 600) -> bool:
    """Registra event_key único (ex: svix-id) para bloquear replay de webhooks dentro da janela TTL."""
    key = (event_key or "").strip()
    if not key:
        return True
    now_ts = int(time.time())
    conn.execute("DELETE FROM webhook_replay_guard WHERE created_at < ?", (now_ts - max(60, ttl_seconds),))
    try:
        conn.execute("INSERT INTO webhook_replay_guard (event_key, created_at) VALUES (?, ?)", (key, now_ts))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def check_and_increment_send_rate(
    conn: sqlite3.Connection,
    bucket_key: str,
    limit: int,
    window_seconds: int = 60,
) -> tuple[bool, int]:
    """Controle de taxa (rate limit) por chave de API e por domínio remetente."""
    if limit <= 0:
        return True, 0
    now_ts = int(time.time())
    win_start = (now_ts // window_seconds) * window_seconds
    conn.execute("DELETE FROM send_rate_limits WHERE window_start < ?", (win_start - window_seconds,))
    conn.execute(
        """
        INSERT INTO send_rate_limits (bucket_key, window_start, count) VALUES (?, ?, 1)
        ON CONFLICT(bucket_key, window_start) DO UPDATE SET count = count + 1
        """,
        (bucket_key, win_start),
    )
    row = conn.execute(
        "SELECT count FROM send_rate_limits WHERE bucket_key = ? AND window_start = ?",
        (bucket_key, win_start),
    ).fetchone()
    conn.commit()
    cur_count = int(row["count"]) if row else 1
    return cur_count <= limit, cur_count
