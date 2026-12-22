"""Sentinel Shield Local — Motor Híbrido de IA (≤ 220 MB RAM) para Anti-Malware, Spam, Phishing e Triagem.

Camadas:
1. Scanner estático de anexos / vírus (magic bytes, extensões duplas, inspeção ZIP em memória,
   macros Office, PDFs com JS/OpenAction/Launch e blocklist SHA-256).
2. Heurísticas avançadas (typosquatting Levenshtein, anchor != href, encurtadores, PT-BR golpes).
3. Classificador ML local leve (Naive Bayes + aprendizado contínuo no SQLite, < 20 MB RAM, < 2 ms).
4. Motor semântico ONNX INT8 opcional (`onnxruntime` + `tokenizers`, ~150–220 MB RAM) com fallback seguro.
5. Triagem automática de categoria (`malware`, `phishing`, `spam`, `dmarc`, `financeiro`, `newsletter`, `legitimo`).
"""

from __future__ import annotations

import hashlib
import io
import math
import os
import re
import sqlite3
import threading
import unicodedata
import zipfile
from pathlib import Path
from typing import Any

# --- Limites de segurança (Anti Zip-Bomb / DoS) ---
MAX_SCAN_ATTACHMENT_BYTES = 15 * 1024 * 1024
MAX_ZIP_ENTRIES = 120
MAX_ZIP_SCAN_BYTES = 5 * 1024 * 1024

# --- Extensões perigosas / executáveis / macros ---
DANGEROUS_EXTENSIONS = {
    ".exe", ".scr", ".bat", ".cmd", ".com", ".pif", ".vbs", ".vbe",
    ".js", ".jse", ".wsf", ".wsh", ".ps1", ".psm1", ".hta", ".msi",
    ".msp", ".dll", ".cpl", ".jar", ".lnk", ".reg", ".iso", ".img",
    ".vhd", ".vhdx", ".chm", ".msc", ".gadget", ".application",
}
MACRO_OFFICE_EXTENSIONS = {".docm", ".xlsm", ".pptm", ".dotm", ".xltm", ".potm"}
BENIGN_EXTENSIONS = {
    ".pdf", ".txt", ".csv", ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".bmp", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".mp3", ".mp4",
}

URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "is.gd",
    "goo.gl", "ow.ly", "shorturl.at", "tiny.cc", "encurtador.com.br",
    "migre.me", "rebrand.ly", "buff.ly",
}

# --- Padrões heurísticos PT-BR / EN ---
EXTRA_PHISHING_PATTERNS = [
    (r"\b(pix\s+bloqueado|chave\s+pix\s+suspensa|estorno\s+de\s+pix|devolu[cç][aã]o\s+pix)\b", 40, "Isca de golpe envolvendo Pix / falso estorno."),
    (r"\b(cpf\s+suspenso|cpf\s+cancelado|receita\s+federal|malha\s+fina|regularize\s+seu\s+cpf)\b", 45, "Possível golpe se passando por órgão fiscal (CPF/Receita)."),
    (r"\b(cart[aã]o\s+bloqueado|compra\s+suspeita|compra\s+n[aã]o\s+reconhecida|limite\s+cancelado)\b", 35, "Linguagem típica de phishing bancário/cartão."),
    (r"\b(boleto\s+vencido|2[ªa]\s+via\s+de\s+boleto|fatura\s+em\s+atraso|protesto\s+em\s+cart[oó]rio)\b", 30, "Alerta de cobrança/boleto — confirme o remetente antes de pagar."),
    (r"\b(ganhe\s+dinheiro|renda\s+extra|voc[eê]\s+ganhou|sorteio\s+exclusivo|pr[eê]mio\s+dispon[ií]vel|lucro\s+garantido)\b", 35, "Sinal forte de spam promocional / promessa financeira."),
    (r"\b(clique\s+aqui\s+para\s+desbloquear|acesse\s+agora\s+e\s+evite|em\s+at[eé]\s+24\s*horas|conta\s+ser[aá]\s+encerrada)\b", 35, "Gatilho de urgência artificial típico de roubo de credenciais."),
    (r"\b(bitcoin|crypto|usdt|wallet\s+suspended|seed\s+phrase|airdrop\s+claim)\b", 30, "Termo frequente em golpes de criptoativos."),
]

PDF_DANGEROUS_MARKERS = (
    (b"/JavaScript", "PDF contém código /JavaScript embutido."),
    (b"/JS", "PDF contém ação /JS executável."),
    (b"/OpenAction", "PDF possui /OpenAction (execução automática ao abrir)."),
    (b"/Launch", "PDF contém comando /Launch (pode tentar executar arquivo externo)."),
)

# --- Vocabulário semente leve (PT-BR + EN) para Naive Bayes inicial ---
_SEED_SPAM_TOKENS = {
    "gratis": 4.0, "gratuito": 2.5, "promocao": 3.0, "desconto": 2.2, "oferta": 2.5,
    "imperdivel": 3.5, "premio": 4.0, "sorteio": 4.0, "ganhador": 4.5, "parabens": 2.5,
    "ganhe": 3.5, "dinheiro": 3.0, "lucro": 3.2, "renda": 3.0, "extra": 2.0,
    "urgente": 3.2, "imediato": 2.8, "suspensa": 3.8, "suspenso": 3.8, "bloqueada": 3.8,
    "bloqueado": 3.8, "cancelada": 3.0, "regularize": 4.0, "cpf": 2.8, "clique": 3.0,
    "verifique": 2.8, "atualize": 2.8, "senha": 3.5, "credencial": 4.0, "voicemail": 4.5,
    "voice": 3.0, "recieved": 4.5, "disbursement": 4.5, "remittance": 4.5, "overdue": 3.8,
    "invoice": 2.2, "wire": 3.5, "lottery": 5.0, "casino": 5.0, "viagra": 5.5,
    "bitcoin": 3.2, "crypto": 3.2, "airdrop": 4.5, "wallet": 2.8, "unsubscribe": 1.6,
    "pix": 1.8, "estorno": 3.0, "protesto": 3.8, "cartorio": 3.8, "24horas": 3.5,
    "desbloqueio": 3.5, "exclusiva": 2.2, "bonus": 3.0, "free": 2.8, "winner": 4.5,
    "claim": 3.5, "verify": 3.2, "expired": 3.5, "suspended": 3.8, "password": 3.2,
    "urgent": 3.2, "click": 2.8, "now": 1.8, "limited": 2.2, "act": 1.8,
}

_SEED_HAM_TOKENS = {
    "reuniao": 3.5, "agenda": 3.0, "projeto": 3.2, "equipe": 3.0, "relatorio": 2.8,
    "suporte": 2.5, "chamado": 3.0, "ticket": 2.8, "obrigado": 3.2, "agradeco": 3.2,
    "bom": 2.0, "dia": 1.8, "tarde": 2.0, "ola": 2.2, "prezado": 2.2,
    "segue": 3.0, "anexo": 2.2, "contrato": 2.8, "proposta": 2.8, "orcamento": 3.0,
    "pedido": 2.5, "confirmacao": 2.2, "entrega": 2.2, "nota": 2.0, "fiscal": 2.0,
    "re": 2.2, "enc": 2.0, "fwd": 2.0, "meeting": 3.2, "schedule": 2.8,
    "project": 3.0, "team": 2.8, "thanks": 3.0, "hello": 2.5, "hi": 2.0,
    "regards": 3.2, "atenciosamente": 3.8, "abs": 2.5, "abraço": 2.5, "dmarc": 4.0,
    "spf": 3.5, "dkim": 3.5, "deploy": 3.0, "server": 2.2, "servidor": 2.5,
    "cliente": 2.5, "duvida": 2.8, "ajuda": 2.5, "retorno": 2.8, "conversa": 2.5,
}

_TOKEN_RE = re.compile(r"[a-z0-9]{2,32}")
_HREF_TAG_RE = re.compile(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>', re.IGNORECASE)
_DOMAIN_IN_TEXT_RE = re.compile(r"(?:https?://)?([a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)+)", re.IGNORECASE)
_TAG_STRIP_RE = re.compile(r"<[^>]+>")


def _normalize_text(text: str) -> str:
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_ish = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return ascii_ish.lower()


def tokenize_email(text: str, limit: int = 400) -> list[str]:
    norm = _normalize_text(text)
    if not norm:
        return []
    tokens = _TOKEN_RE.findall(norm)
    return tokens[:limit]


def _edit_distance(a: str, b: str, max_dist: int = 2) -> int:
    """Levenshtein limitado para detecção rápida de typosquatting."""
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > max_dist:
        return max_dist + 1
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * lb
        row_min = i
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            val = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
            curr[j] = val
            if val < row_min:
                row_min = val
        if row_min > max_dist:
            return max_dist + 1
        prev = curr
    return prev[lb]


def _check_magic_bytes(raw: bytes, ext: str) -> str | None:
    if not raw or len(raw) < 4:
        return None
    if raw[:2] == b"MZ" and ext in BENIGN_EXTENSIONS:
        return "Arquivo disfarçado: extensão segura, mas conteúdo é executável Windows (PE/MZ)."
    if raw[:4] == b"\x7fELF" and ext in BENIGN_EXTENSIONS:
        return "Arquivo disfarçado: extensão segura, mas conteúdo é binário executável Linux (ELF)."
    if raw[:4] in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xca\xfe\xba\xbe") and ext in BENIGN_EXTENSIONS:
        return "Arquivo disfarçado: conteúdo é executável Mach-O."
    if raw[:2] == b"#!" and ext in {".pdf", ".jpg", ".jpeg", ".png", ".gif", ".docx", ".xlsx"}:
        return "Arquivo disfarçado: conteúdo começa com script executável (#!)."
    return None


def scan_attachments(
    attachments: list[dict[str, Any]] | None,
    blocked_hashes: set[str] | None = None,
) -> dict[str, Any]:
    """Escaneia anexos em memória sem gravar em disco (anti-vírus/malware estático)."""
    if not attachments:
        return {"risk_score": 0, "has_malware": False, "findings": [], "hashes": []}

    blocked = {h.lower() for h in (blocked_hashes or set()) if h}
    findings: list[str] = []
    hashes: list[str] = []
    score = 0
    has_malware = False

    for att in attachments:
        fname = str(att.get("filename") or "").strip()
        fname_l = fname.lower()
        raw = att.get("data")
        if isinstance(raw, memoryview):
            raw = raw.tobytes()
        elif not isinstance(raw, (bytes, bytearray)):
            raw = b""
        else:
            raw = bytes(raw)

        # Hash SHA-256
        if raw and len(raw) <= MAX_SCAN_ATTACHMENT_BYTES:
            digest = hashlib.sha256(raw).hexdigest()
            hashes.append(digest)
            if digest in blocked:
                score += 95
                has_malware = True
                findings.append(f"Anexo '{fname}' corresponde a hash SHA-256 bloqueado (malware conhecido).")
                continue

        # Extensão dupla (ex.: fatura.pdf.exe)
        parts = [p for p in fname_l.split(".") if p]
        ext = f".{parts[-1]}" if len(parts) >= 2 else ""
        if len(parts) >= 3:
            prev_ext = f".{parts[-2]}"
            if prev_ext in BENIGN_EXTENSIONS and ext in DANGEROUS_EXTENSIONS:
                score += 90
                has_malware = True
                findings.append(f"Anexo '{fname}' usa extensão dupla suspeita ({prev_ext}{ext}).")

        if ext in DANGEROUS_EXTENSIONS:
            score += 85
            has_malware = True
            findings.append(f"Anexo executável/script perigoso detectado: '{fname}' ({ext}).")
        elif ext in MACRO_OFFICE_EXTENSIONS:
            score += 65
            has_malware = True
            findings.append(f"Documento Office com suporte a macros detectado: '{fname}' ({ext}).")

        # Magic bytes
        if raw:
            mb_issue = _check_magic_bytes(raw, ext)
            if mb_issue:
                score += 95
                has_malware = True
                findings.append(f"'{fname}': {mb_issue}")

        # Inspeção de PDF
        if raw and (ext == ".pdf" or raw[:4] == b"%PDF"):
            head_sample = raw[:200_000]
            for marker, msg in PDF_DANGEROUS_MARKERS:
                if marker in head_sample:
                    score += 45
                    if marker in (b"/Launch", b"/JavaScript"):
                        has_malware = True
                    findings.append(f"'{fname}': {msg}")
                    break

        # Inspeção ZIP / DOCX / XLSX em memória
        if raw and len(raw) <= MAX_ZIP_SCAN_BYTES and (ext in {".zip", ".docx", ".xlsx", ".pptx", ".docm", ".xlsm", ".pptm"} or raw[:2] == b"PK"):
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                    infos = zf.infolist()[:MAX_ZIP_ENTRIES]
                    for info in infos:
                        if info.is_dir():
                            continue
                        inner = info.filename.lower()
                        if "vbaproject.bin" in inner or "macrosheets/" in inner:
                            score += 75
                            has_malware = True
                            findings.append(f"'{fname}': contém macro interna Office ({info.filename}).")
                            break
                        inner_parts = [p for p in inner.split("/")[-1].split(".") if p]
                        inner_ext = f".{inner_parts[-1]}" if len(inner_parts) >= 2 else ""
                        if inner_ext in DANGEROUS_EXTENSIONS and ext == ".zip":
                            score += 80
                            has_malware = True
                            findings.append(f"Arquivo compactado '{fname}' contém executável/script interno: '{info.filename}'.")
                            break
            except Exception:
                # ZIP corrompido ou protegido por senha — não trava o pipeline
                pass

    return {
        "risk_score": min(100, score),
        "has_malware": has_malware,
        "findings": findings,
        "hashes": hashes,
    }


def analyze_heuristics(
    sender_dom: str,
    disp_lower: str,
    subject: str,
    body_text: str,
    body_html: str,
    owned_domains: set[str],
) -> tuple[int, list[str]]:
    """Heurísticas extras: typosquatting Levenshtein, link spoofado, encurtadores e golpes PT-BR."""
    score = 0
    reasons: list[str] = []

    # 1. Typosquatting via distância de edição
    sender_root = sender_dom.split(".")[0].lower() if sender_dom else ""
    for dom in owned_domains:
        brand_root = dom.split(".")[0].lower()
        if len(brand_root) >= 6 and sender_dom and sender_dom != dom and not sender_dom.endswith("." + dom):
            if sender_root != brand_root and _edit_distance(sender_root, brand_root, max_dist=2) <= 1:
                score += 80
                reasons.append(
                    f"Possível typosquatting: domínio '{sender_dom}' é quase idêntico à sua marca '{brand_root}'."
                )
                break

    # 2. Padrões PT-BR / EN no assunto + início do corpo
    combined = f"{subject}\n{(body_text or '')[:1500]}"
    for pat, weight, msg in EXTRA_PHISHING_PATTERNS:
        if re.search(pat, combined, re.IGNORECASE):
            score += weight
            reasons.append(msg)

    # 3. Link HTML cujo texto visível parece um domínio diferente do href real
    if body_html:
        for m in _HREF_TAG_RE.finditer(body_html):
            href = (m.group(1) or "").strip()
            anchor_raw = _TAG_STRIP_RE.sub("", m.group(2) or "").strip()
            if not href.lower().startswith(("http://", "https://")):
                continue
            hm = _DOMAIN_IN_TEXT_RE.search(href)
            if not hm:
                continue
            href_dom = hm.group(1).lower().lstrip("www.")
            if href_dom in URL_SHORTENERS and score >= 25:
                score += 20
                reasons.append(f"Link encurtado suspeito ({href_dom}) combinado com alertas de risco.")
                break
            if re.match(r"^(?:https?://)?[a-z0-9\-]+\.[a-z]{2,}", anchor_raw, re.IGNORECASE):
                am = _DOMAIN_IN_TEXT_RE.search(anchor_raw)
                if am:
                    anchor_dom = am.group(1).lower().lstrip("www.")
                    if anchor_dom and href_dom and not href_dom.endswith(anchor_dom) and not anchor_dom.endswith(href_dom):
                        score += 45
                        reasons.append(
                            f"Link mascarado: texto exibe '{anchor_dom}', mas aponta para '{href_dom}'."
                        )
                        break

    return min(100, score), reasons


class LocalBayesShield:
    """Classificador Naive Bayes leve com aprendizado contínuo persistido em SQLite."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.spam_counts: dict[str, float] = dict(_SEED_SPAM_TOKENS)
        self.ham_counts: dict[str, float] = dict(_SEED_HAM_TOKENS)
        self.spam_docs: float = 20.0
        self.ham_docs: float = 20.0
        self._loaded_db: str | None = None

    def _ensure_tables(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shield_model_tokens (
                token TEXT PRIMARY KEY,
                spam_count REAL NOT NULL DEFAULT 0,
                ham_count REAL NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shield_model_meta (
                key TEXT PRIMARY KEY,
                value REAL NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shield_blocked_hashes (
                sha256 TEXT PRIMARY KEY,
                reason TEXT NOT NULL DEFAULT '',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def sync_from_db(self, conn: sqlite3.Connection | None) -> None:
        if conn is None:
            return
        self._ensure_tables(conn)
        db_row = conn.execute("PRAGMA database_list").fetchone()
        db_id = str(db_row[2]) if db_row and len(db_row) > 2 else ":memory:"
        with self._lock:
            self.spam_counts = dict(_SEED_SPAM_TOKENS)
            self.ham_counts = dict(_SEED_HAM_TOKENS)
            self.spam_docs = 20.0
            self.ham_docs = 20.0
            for tok, sc, hc in conn.execute("SELECT token, spam_count, ham_count FROM shield_model_tokens").fetchall():
                self.spam_counts[tok] = self.spam_counts.get(tok, 0.0) + float(sc)
                self.ham_counts[tok] = self.ham_counts.get(tok, 0.0) + float(hc)
            for k, v in conn.execute("SELECT key, value FROM shield_model_meta").fetchall():
                if k == "spam_docs":
                    self.spam_docs += float(v)
                elif k == "ham_docs":
                    self.ham_docs += float(v)
            self._loaded_db = db_id

    def predict_spam_prob(self, text: str, conn: sqlite3.Connection | None = None) -> float:
        if conn is not None:
            self.sync_from_db(conn)
        tokens = tokenize_email(text)
        if not tokens:
            return 0.0
        with self._lock:
            vocab = set(self.spam_counts) | set(self.ham_counts)
            v_size = max(1, len(vocab))
            total_spam_tok = sum(self.spam_counts.values())
            total_ham_tok = sum(self.ham_counts.values())
            prior_spam = self.spam_docs / max(1.0, self.spam_docs + self.ham_docs)
            log_spam = math.log(max(1e-6, prior_spam))
            log_ham = math.log(max(1e-6, 1.0 - prior_spam))
            for tok in tokens:
                sc = self.spam_counts.get(tok, 0.0)
                hc = self.ham_counts.get(tok, 0.0)
                if sc == 0.0 and hc == 0.0:
                    continue
                log_spam += math.log((sc + 1.0) / (total_spam_tok + v_size))
                log_ham += math.log((hc + 1.0) / (total_ham_tok + v_size))
        diff = log_spam - log_ham
        if diff > 40:
            return 1.0
        if diff < -40:
            return 0.0
        return 1.0 / (1.0 + math.exp(-diff))

    def train(self, conn: sqlite3.Connection, text: str, label: str, weight: float = 1.0) -> int:
        """Treina incrementalmente o classificador local no SQLite ('spam' ou 'ham')."""
        lbl = label.strip().lower()
        if lbl not in ("spam", "ham"):
            return 0
        self._ensure_tables(conn)
        tokens = list(dict.fromkeys(tokenize_email(text, limit=180)))
        if not tokens:
            return 0
        s_inc = float(weight) if lbl == "spam" else 0.0
        h_inc = float(weight) if lbl == "ham" else 0.0
        for tok in tokens:
            conn.execute(
                """
                INSERT INTO shield_model_tokens (token, spam_count, ham_count)
                VALUES (?, ?, ?)
                ON CONFLICT(token) DO UPDATE SET
                    spam_count = spam_count + excluded.spam_count,
                    ham_count = ham_count + excluded.ham_count
                """,
                (tok, s_inc, h_inc),
            )
        meta_key = "spam_docs" if lbl == "spam" else "ham_docs"
        conn.execute(
            """
            INSERT INTO shield_model_meta (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = value + excluded.value
            """,
            (meta_key, float(weight)),
        )
        self.sync_from_db(conn)
        return len(tokens)

    def stats(self, conn: sqlite3.Connection | None = None) -> dict[str, Any]:
        learned_tokens = 0
        learned_spam = 0
        learned_ham = 0
        blocked_hashes = 0
        if conn is not None:
            self._ensure_tables(conn)
            learned_tokens = int(conn.execute("SELECT COUNT(*) FROM shield_model_tokens").fetchone()[0])
            for k, v in conn.execute("SELECT key, value FROM shield_model_meta").fetchall():
                if k == "spam_docs":
                    learned_spam = int(v)
                elif k == "ham_docs":
                    learned_ham = int(v)
            blocked_hashes = int(conn.execute("SELECT COUNT(*) FROM shield_blocked_hashes").fetchone()[0])
        return {
            "engine": "local-bayes-v1",
            "seed_tokens": len(_SEED_SPAM_TOKENS) + len(_SEED_HAM_TOKENS),
            "learned_tokens": learned_tokens,
            "learned_spam_docs": learned_spam,
            "learned_ham_docs": learned_ham,
            "blocked_hashes": blocked_hashes,
        }


class OnnxSemanticShield:
    """Camada opcional de IA semântica via ONNX Runtime INT8 (~150–220 MB RAM)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._session: Any = None
        self._tokenizer: Any = None
        self._loaded_path: str | None = None
        self._last_error: str | None = None

    def model_path(self) -> Path:
        env_p = os.getenv("SENTINEL_ONNX_MODEL_PATH", "").strip()
        if env_p:
            return Path(env_p)
        return Path(__file__).resolve().parent / "data" / "models" / "shield_int8.onnx"

    def _has_deps(self) -> tuple[bool, list[str]]:
        missing: list[str] = []
        for mod in ("onnxruntime", "tokenizers", "numpy"):
            try:
                __import__(mod)
            except ImportError:
                missing.append(mod)
        return len(missing) == 0, missing

    def _ensure_loaded(self) -> bool:
        mpath = self.model_path()
        if not mpath.exists():
            self._last_error = f"Modelo ONNX não encontrado em {mpath}"
            return False
        tpath = mpath.parent / "tokenizer.json"
        if not tpath.exists():
            self._last_error = f"tokenizer.json não encontrado em {tpath}"
            return False
        ok_deps, missing = self._has_deps()
        if not ok_deps:
            self._last_error = f"Dependências opcionais ausentes: {', '.join(missing)}"
            return False

        with self._lock:
            if self._session is not None and self._loaded_path == str(mpath):
                return True
            try:
                import onnxruntime as ort
                from tokenizers import Tokenizer

                opts = ort.SessionOptions()
                opts.intra_op_num_threads = max(1, min(2, os.cpu_count() or 1))
                opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                self._session = ort.InferenceSession(
                    str(mpath),
                    sess_options=opts,
                    providers=["CPUExecutionProvider"],
                )
                self._tokenizer = Tokenizer.from_file(str(tpath))
                self._tokenizer.enable_truncation(max_length=256)
                self._loaded_path = str(mpath)
                self._last_error = None
                return True
            except Exception as exc:
                self._last_error = str(exc)
                self._session = None
                self._tokenizer = None
                return False

    def score_text(self, text: str) -> dict[str, Any]:
        if os.getenv("SENTINEL_ONNX_ENABLED", "1").strip().lower() in ("0", "false", "no"):
            return {"available": False, "spam_prob": None, "reason": "disabled"}
        if not text or not self._ensure_loaded():
            return {"available": False, "spam_prob": None, "reason": self._last_error or "unavailable"}
        try:
            import numpy as np

            enc = self._tokenizer.encode(text[:1800])
            input_ids = np.array([enc.ids], dtype=np.int64)
            attention_mask = np.array([enc.attention_mask], dtype=np.int64)
            input_names = {i.name for i in self._session.get_inputs()}
            feed: dict[str, Any] = {"input_ids": input_ids}
            if "attention_mask" in input_names:
                feed["attention_mask"] = attention_mask
            if "token_type_ids" in input_names:
                feed["token_type_ids"] = np.zeros_like(input_ids, dtype=np.int64)
            logits = self._session.run(None, feed)[0][0]
            if len(logits) >= 2:
                m = float(np.max(logits))
                exps = np.exp(logits - m)
                probs = exps / float(np.sum(exps))
                spam_prob = float(probs[1])
            else:
                z = float(logits[0])
                spam_prob = 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, z))))
            return {"available": True, "spam_prob": round(spam_prob, 4), "model_path": self._loaded_path}
        except Exception as exc:
            self._last_error = str(exc)
            return {"available": False, "spam_prob": None, "reason": str(exc)}

    def status(self) -> dict[str, Any]:
        ok_deps, missing = self._has_deps()
        mpath = self.model_path()
        tpath = mpath.parent / "tokenizer.json"
        active = False
        if ok_deps and mpath.exists() and tpath.exists():
            active = self._session is not None and self._loaded_path == str(mpath)
        return {
            "enabled": os.getenv("SENTINEL_ONNX_ENABLED", "1").strip().lower() not in ("0", "false", "no"),
            "active": active,
            "deps_installed": ok_deps,
            "missing_deps": missing,
            "model_path": str(mpath),
            "model_exists": mpath.exists(),
            "tokenizer_exists": tpath.exists(),
            "ram_budget_mb": 220,
            "last_error": self._last_error,
        }


bayes_shield = LocalBayesShield()
onnx_shield = OnnxSemanticShield()


def get_blocked_hashes(conn: sqlite3.Connection | None) -> set[str]:
    if conn is None:
        return set()
    bayes_shield._ensure_tables(conn)
    return {r[0].lower() for r in conn.execute("SELECT sha256 FROM shield_blocked_hashes").fetchall()}


def add_blocked_hash(conn: sqlite3.Connection, sha256_hex: str, reason: str = "") -> bool:
    digest = (sha256_hex or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        return False
    bayes_shield._ensure_tables(conn)
    conn.execute(
        "INSERT OR REPLACE INTO shield_blocked_hashes (sha256, reason) VALUES (?, ?)",
        (digest, (reason or "Bloqueado manualmente")[:200]),
    )
    return True


def classify_email_category(
    subject: str,
    body_text: str,
    base_level: str,
    has_malware: bool,
    ml_spam_prob: float,
) -> str:
    if has_malware:
        return "malware"
    if base_level == "dmarc":
        return "dmarc"
    if base_level == "critical":
        return "phishing"
    if base_level == "warning" or ml_spam_prob >= 0.78:
        return "spam"
    low = _normalize_text(f"{subject}\n{(body_text or '')[:800]}")
    if any(k in low for k in ("unsubscribe", "descadastrar", "cancelar inscricao", "newsletter", "boletim")):
        return "newsletter"
    if any(k in low for k in ("nota fiscal", "fatura", "boleto", "recibo", "comprovante", "pagamento", "pix")):
        return "financeiro"
    if any(k in low for k in ("alerta", "notificacao", "codigo de verificacao", "token", "login", "backup")):
        return "notificacao"
    return "legitimo"


def get_shield_status(conn: sqlite3.Connection | None = None) -> dict[str, Any]:
    """Retorna telemetria do Sentinel Shield Local (Bayes + Scanner Estático + ONNX INT8)."""
    return {
        "ram_target_mb": 500,
        "auto_spam_enabled": os.getenv("SENTINEL_SHIELD_AUTO_SPAM", "0").strip() == "1",
        "bayes": bayes_shield.stats(conn),
        "onnx": onnx_shield.status(),
    }


def evaluate_email_shield(
    sender: str,
    sender_dom: str,
    disp_lower: str,
    subject: str,
    body_text: str,
    body_html: str,
    owned_domains: set[str],
    base_score: int,
    base_reasons: list[str],
    attachments: list[dict[str, Any]] | None = None,
    blocked_hashes: set[str] | None = None,
    conn: sqlite3.Connection | None = None,
) -> dict[str, Any]:
    """Executa todas as camadas do Sentinel Shield Local e retorna veredito unificado."""
    score = base_score
    reasons = list(base_reasons)

    # 1. Scanner estático de anexos / malware
    att_res = scan_attachments(attachments, blocked_hashes=blocked_hashes)
    if att_res["risk_score"] > 0:
        score = max(score, att_res["risk_score"]) if att_res["has_malware"] else score + att_res["risk_score"]
        reasons.extend(att_res["findings"])

    # 2. Heurísticas extras (typosquatting, link spoofado, golpes PT-BR)
    h_score, h_reasons = analyze_heuristics(
        sender_dom=sender_dom,
        disp_lower=disp_lower,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        owned_domains=owned_domains,
    )
    if h_score > 0:
        score += h_score
        reasons.extend(h_reasons)

    # 3. Classificador ML local leve (Bayes + aprendizado contínuo no SQLite)
    ml_input = f"{subject}\n{subject}\n{sender}\n{(body_text or '')[:2200]}"
    ml_prob = bayes_shield.predict_spam_prob(ml_input, conn=conn)
    if ml_prob >= 0.85:
        score += 40
        reasons.append(f"IA local (Bayes) identificou alta probabilidade de spam/golpe ({int(ml_prob * 100)}%).")
    elif ml_prob >= 0.68:
        score += 20
        reasons.append(f"IA local (Bayes) detectou sinais moderados de spam ({int(ml_prob * 100)}%).")

    # 4. Camada semântica ONNX INT8 (opcional)
    onnx_res = onnx_shield.score_text(ml_input)
    if onnx_res.get("available") and onnx_res.get("spam_prob") is not None:
        op = float(onnx_res["spam_prob"])
        if op >= 0.82:
            score += 45
            reasons.append(f"IA semântica local (ONNX INT8) sinalizou spam/phishing ({int(op * 100)}%).")
        elif op >= 0.62:
            score += 22
            reasons.append(f"IA semântica local (ONNX INT8) detectou risco moderado ({int(op * 100)}%).")

    score = min(100, score)
    if score >= 65 or att_res["has_malware"]:
        level = "critical"
    elif score >= 35:
        level = "warning"
    else:
        level = "safe"

    category = classify_email_category(
        subject=subject,
        body_text=body_text,
        base_level=level,
        has_malware=att_res["has_malware"],
        ml_spam_prob=ml_prob,
    )

    auto_spam = os.getenv("SENTINEL_SHIELD_AUTO_SPAM", "0").strip() == "1"
    if att_res["has_malware"]:
        recommended_action = "quarantine"
    elif auto_spam and score >= 65:
        recommended_action = "spam"
    elif score >= 35:
        recommended_action = "warn"
    else:
        recommended_action = "allow"

    # Remove mensagens duplicadas mantendo a ordem
    dedup_reasons = list(dict.fromkeys(reasons))

    return {
        "risk_score": score,
        "level": level,
        "reasons": dedup_reasons,
        "category": category,
        "has_malware": att_res["has_malware"],
        "attachment_hashes": att_res["hashes"],
        "ml_spam_prob": round(ml_prob, 4),
        "onnx_active": bool(onnx_res.get("available")),
        "recommended_action": recommended_action,
    }
