"""Escudo Anti-Phishing/BEC, Leitor de Relatórios DMARC (XML/ZIP/GZ) e Co-Piloto Multi-LLM Gratuito."""

from __future__ import annotations

import email.utils
import gzip
import html
import io
import os
import re
import zipfile
from html.parser import HTMLParser
from typing import Any

try:
    import defusedxml.ElementTree as ET
    _HAS_DEFUSEDXML = True
except ImportError:  # pragma: no cover
    import xml.etree.ElementTree as ET
    _HAS_DEFUSEDXML = False

import httpx

MAX_DMARC_COMPRESSED_BYTES = 5 * 1024 * 1024   # 5 MB
MAX_DMARC_XML_BYTES = 10 * 1024 * 1024         # 10 MB descompactado (anti Zip-Bomb)

PHISHING_SUBJECT_PATTERNS = [
    (r"\b(disbursement|remittance|wire\s+transfer|payment\s+schedule|overdue\s+invoice)\b", 45, "Assunto típico de fraude financeira / boleto ou pagamento falso (BEC)."),
    (r"\b(new\s+voice\s*mail|recieved\s+a\s+new|voicemail\s+notification)\b", 55, "Isca clássica de falso correio de voz (phishing de credenciais)."),
    (r"\b(verify\s+your\s+account|password\s+expir|urgent\s+action\s+required|conta\s+suspensa)\b", 40, "Linguagem de urgência artificial comum em roubo de senha."),
]

TRUSTED_DMARC_SENDERS = {
    "noreply-dmarc-support@google.com",
    "dmarcreport@microsoft.com",
    "noreply@dmarc.yahoo.com",
    "dmarc-support@corp.mail.ru",
    "dmarc_support@corp.mail.ru",
}


def compute_thread_key(subject: str) -> str:
    s = (subject or "").strip()
    while True:
        cleaned = re.sub(r"^\s*(re|fw|fwd|enc|res)\s*:\s*", "", s, flags=re.IGNORECASE)
        if cleaned == s:
            break
        s = cleaned
    return re.sub(r"\s+", " ", s).strip().lower()[:140] or "(sem assunto)"


def analyze_email_security(
    sender: str,
    recipient: str,
    subject: str,
    body_text: str = "",
    body_html: str = "",
    reply_to: str = "",
    our_domains: set[str] | None = None,
    has_dmarc_attachment: bool = False,
    attachments: list[dict[str, Any]] | None = None,
    blocked_hashes: set[str] | None = None,
    conn: Any = None,
) -> dict[str, Any]:
    """Analisa sinais de phishing, BEC, vírus/malware em anexos, spam via IA local (Bayes/ONNX) e DMARC."""
    disp_name, sender_addr = email.utils.parseaddr(sender or "")
    sender_addr = (sender_addr or "").strip().lower()
    sender_dom = sender_addr.split("@", 1)[1] if "@" in sender_addr else ""
    disp_lower = (disp_name or "").strip().lower()
    subj = (subject or "").strip()
    owned = {d.lower() for d in (our_domains or set()) if d}

    # 1. Relatórios DMARC oficiais (sem anexos maliciosos)
    is_dmarc_candidate = sender_addr in TRUSTED_DMARC_SENDERS or (
        has_dmarc_attachment and re.search(r"report\s+domain\s*:", subj, re.IGNORECASE)
    )

    score = 0
    reasons: list[str] = []

    # 2. Detecção de domínio sósia / lookalike da própria marca (ex: Sentineldns.services vs sentineldns.net)
    for dom in owned:
        brand_root = dom.split(".")[0].lower()
        if len(brand_root) >= 5 and sender_dom and sender_dom != dom and not sender_dom.endswith("." + dom):
            if brand_root in sender_dom or brand_root in disp_lower:
                score += 85
                reasons.append(
                    f"Domínio externo ({sender_dom}) tentando se passar pela sua marca '{brand_root}'."
                )

    # 3. Reply-To apontando para domínio diferente do remetente
    if reply_to:
        _, rto_addr = email.utils.parseaddr(reply_to)
        rto_dom = rto_addr.split("@", 1)[1].lower() if "@" in rto_addr else ""
        if rto_dom and sender_dom and rto_dom != sender_dom:
            score += 35
            reasons.append(f"Endereço de resposta ({rto_dom}) diverge do domínio remetente ({sender_dom}).")

    # 4. Padrões clássicos de phishing / fraude financeira no assunto
    for pat, weight, msg in PHISHING_SUBJECT_PATTERNS:
        if re.search(pat, subj, re.IGNORECASE):
            score += weight
            reasons.append(msg)

    # 5. Punycode / IDN homograph ou links com IP bruto no HTML
    if "xn--" in sender_dom:
        score += 50
        reasons.append("Domínio remetente utiliza codificação Punycode (possível ataque homográfico).")

    if body_html and re.search(r'href=["\']https?://\d{1,3}(?:\.\d{1,3}){3}', body_html, re.IGNORECASE):
        score += 35
        reasons.append("Contém link apontando diretamente para endereço IP numérico.")

    # 6. Sentinel Shield Local (anexos/vírus + heurísticas extras + Bayes local + ONNX INT8 opcional)
    import shield_ai

    if is_dmarc_candidate:
        att_check = shield_ai.scan_attachments(attachments, blocked_hashes=blocked_hashes)
        if not att_check["has_malware"]:
            return {
                "risk_score": 0,
                "level": "dmarc",
                "reasons": ["Relatório autenticado de entregabilidade DMARC."],
                "category": "dmarc",
                "has_malware": False,
                "ml_spam_prob": 0.0,
                "onnx_active": False,
                "recommended_action": "allow",
            }
        score = max(score, att_check["risk_score"])
        reasons.extend(att_check["findings"])

    return shield_ai.evaluate_email_shield(
        sender=sender,
        sender_dom=sender_dom,
        disp_lower=disp_lower,
        subject=subj,
        body_text=body_text,
        body_html=body_html,
        owned_domains=owned,
        base_score=score,
        base_reasons=reasons,
        attachments=attachments,
        blocked_hashes=blocked_hashes,
        conn=conn,
    )


def extract_zip_from_python_bytes_repr(text: str) -> bytes | None:
    """Recupera bytes originais caso um relatório ZIP tenha sido salvo como repr string b'PK...'."""
    s = (text or "").strip()
    if not (s.startswith("b'PK") or s.startswith('b"PK')):
        return None
    try:
        import ast

        val = ast.literal_eval(s)
        if isinstance(val, bytes):
            return val
    except Exception:
        return None
    return None


def _read_stream_bounded(stream: io.BufferedIOBase | Any, max_bytes: int) -> bytes | None:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = stream.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            return None
        chunks.append(chunk)
    return b"".join(chunks)


def parse_dmarc_xml_bytes(raw: bytes, filename: str = "") -> dict[str, Any] | None:
    """Decodifica anexo .xml, .zip ou .gz de relatório DMARC com proteção contra Zip-Bomb e XXE."""
    if not raw or len(raw) > MAX_DMARC_COMPRESSED_BYTES:
        return None
    fn = (filename or "").lower()
    xml_bytes: bytes | None = None
    try:
        if fn.endswith(".gz") or raw[:2] == b"\x1f\x8b":
            with gzip.GzipFile(fileobj=io.BytesIO(raw)) as gz:
                xml_bytes = _read_stream_bounded(gz, MAX_DMARC_XML_BYTES)
        elif fn.endswith(".zip") or raw[:2] == b"PK":
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                infos = [i for i in zf.infolist() if not i.is_dir() and i.filename.lower().endswith(".xml")]
                if not infos:
                    infos = [i for i in zf.infolist() if not i.is_dir()]
                if infos:
                    info = infos[0]
                    if info.file_size <= MAX_DMARC_XML_BYTES:
                        with zf.open(info, "r") as zmember:
                            xml_bytes = _read_stream_bounded(zmember, MAX_DMARC_XML_BYTES)
        elif len(raw) <= MAX_DMARC_XML_BYTES and b"<feedback" in raw[:600]:
            xml_bytes = raw
    except Exception:
        return None

    if not xml_bytes or b"<feedback" not in xml_bytes[:1000]:
        return None

    # Bloqueia DTD e entidades externas antes do parse (proteção XXE / Billion Laughs)
    head_upper = xml_bytes[:8192].upper()
    if b"<!ENTITY" in head_upper or b"<!DOCTYPE" in head_upper:
        return None

    try:
        root = ET.fromstring(xml_bytes)
        org = (root.findtext(".//report_metadata/org_name") or "Provedor").strip()
        report_id = (root.findtext(".//report_metadata/report_id") or "").strip()
        domain = (root.findtext(".//policy_published/domain") or "").strip()
        policy = (root.findtext(".//policy_published/p") or "none").strip()

        records: list[dict[str, Any]] = []
        total_msgs = 0
        passed_msgs = 0
        for rec in root.findall(".//record"):
            ip = (rec.findtext(".//row/source_ip") or "").strip()
            cnt = int(rec.findtext(".//row/count") or "0")
            disp = (rec.findtext(".//row/policy_evaluated/disposition") or "none").strip()
            dkim = (rec.findtext(".//row/policy_evaluated/dkim") or "fail").strip().lower()
            spf = (rec.findtext(".//row/policy_evaluated/spf") or "fail").strip().lower()
            h_from = (rec.findtext(".//identifiers/header_from") or domain).strip()
            total_msgs += cnt
            if dkim == "pass" or spf == "pass":
                passed_msgs += cnt
            records.append(
                {
                    "source_ip": ip,
                    "count": cnt,
                    "dkim": dkim,
                    "spf": spf,
                    "disposition": disp,
                    "header_from": h_from,
                }
            )
        pass_rate = round((passed_msgs / total_msgs) * 100, 1) if total_msgs else 100.0
        return {
            "org_name": org,
            "report_id": report_id,
            "domain": domain,
            "policy": policy,
            "total_messages": total_msgs,
            "passed_messages": passed_msgs,
            "pass_rate": pass_rate,
            "records": records,
        }
    except Exception:
        return None


def _call_free_llm(system_prompt: str, user_prompt: str) -> tuple[bool, str, str]:
    """Chama provedores rápidos/gratuitos em cascata: Groq -> OpenRouter Free -> Gemini -> NVIDIA NIM."""
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            with httpx.Client(timeout=18.0) as cl:
                r = cl.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    json={
                        "model": "llama-3.3-70b-versatile",
                        "temperature": 0.3,
                        "max_tokens": 700,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
            if r.status_code == 200:
                txt = r.json()["choices"][0]["message"]["content"].strip()
                if txt:
                    return True, txt, "Groq Llama-3.3-70B"
        except Exception:
            pass

    or_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if or_key:
        for model in ("meta-llama/llama-3.3-70b-instruct:free", "google/gemma-3-27b-it:free"):
            try:
                with httpx.Client(timeout=20.0) as cl:
                    r = cl.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers={"Authorization": f"Bearer {or_key}"},
                        json={
                            "model": model,
                            "temperature": 0.3,
                            "max_tokens": 700,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                        },
                    )
                if r.status_code == 200:
                    txt = r.json()["choices"][0]["message"]["content"].strip()
                    if txt:
                        return True, txt, f"OpenRouter ({model.split('/')[1]})"
            except Exception:
                pass

    gem_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gem_key:
        try:
            with httpx.Client(timeout=20.0) as cl:
                r = cl.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gem_key}",
                    json={
                        "systemInstruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"parts": [{"text": user_prompt}]}],
                    },
                )
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                if txt:
                    return True, txt, "Gemini 2.5 Flash"
        except Exception:
            pass

    nv_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if nv_key:
        try:
            with httpx.Client(timeout=22.0) as cl:
                r = cl.post(
                    "https://integrate.api.nvidia.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {nv_key}"},
                    json={
                        "model": "nvidia/nemotron-3-ultra-550b-a55b",
                        "temperature": 0.3,
                        "max_tokens": 700,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
            if r.status_code == 200:
                txt = r.json()["choices"][0]["message"]["content"].strip()
                if txt:
                    return True, txt, "NVIDIA Nemotron"
        except Exception:
            pass

    return False, "Nenhuma chave LLM configurada (GROQ_API_KEY / OPENROUTER_API_KEY / GEMINI_API_KEY).", "none"


def ai_email_assist(
    action: str,
    subject: str = "",
    sender: str = "",
    body_text: str = "",
    draft_text: str = "",
    tone: str = "profissional",
) -> dict[str, Any]:
    """Executa resumo executivo, sugestão de resposta ou revisão de escrita via LLM gratuita."""
    sys_msg = (
        "Você é o assistente executivo integrado ao SentinelMail. "
        "Responda SEMPRE em português do Brasil, de forma clara, concisa, natural e sem rodeios."
    )
    snippet = (body_text or "")[:3500]

    if action == "summarize":
        prompt = (
            f"Resuma este e-mail em no máximo 3 tópicos curtos (bullet points) e indique em 1 linha se há alguma ação necessária ou risco.\n\n"
            f"Remetente: {sender}\nAssunto: {subject}\nConteúdo:\n{snippet}"
        )
    elif action == "reply":
        prompt = (
            f"Escreva uma resposta pronta em tom {tone} para o e-mail abaixo. "
            f"Retorne APENAS o corpo da resposta (sem linha de Assunto e sem explicações extras).\n\n"
            f"Remetente: {sender}\nAssunto: {subject}\nConteúdo recebido:\n{snippet}"
        )
    elif action == "polish":
        prompt = (
            f"Melhore a clareza, gramática e elegância profissional do rascunho de e-mail abaixo (tom {tone}), "
            f"mantendo exatamente a intenção original. Retorne APENAS o texto revisado.\n\nRascunho:\n{(draft_text or '')[:3500]}"
        )
    else:
        return {"ok": False, "error": "Ação de IA inválida."}

    ok, result, provider = _call_free_llm(sys_msg, prompt)
    if not ok:
        return {"ok": False, "error": result}
    return {"ok": True, "result": result, "provider": provider}


def _doh_query(name: str, rtype: str) -> list[str]:
    """Consulta registros DNS via Cloudflare DNS-over-HTTPS."""
    try:
        with httpx.Client(timeout=6.0) as cl:
            r = cl.get(
                "https://cloudflare-dns.com/dns-query",
                params={"name": name, "type": rtype},
                headers={"Accept": "application/dns-json"},
            )
        if r.status_code != 200:
            return []
        answers = r.json().get("Answer") or []
        return [str(a.get("data") or "").strip().strip('"') for a in answers if a.get("data")]
    except Exception:
        return []


def check_domain_dns_health(hostname: str) -> dict[str, Any]:
    """Verifica saúde de entregabilidade DNS: MX, SPF (inclui subdomínio send. da Resend), DKIM e DMARC."""
    dom = (hostname or "").strip().lower()
    mx = [m for m in _doh_query(dom, "MX") if " " in m or "." in m]
    if not mx:
        mx = [m for m in _doh_query(f"send.{dom}", "MX") if " " in m]

    txt_root = _doh_query(dom, "TXT")
    spf_records = [t for t in txt_root if "v=spf1" in t.lower()]
    if not spf_records:
        txt_send = _doh_query(f"send.{dom}", "TXT")
        spf_records = [t for t in txt_send if "v=spf1" in t.lower()]

    dmarc_records = [t for t in _doh_query(f"_dmarc.{dom}", "TXT") if "v=dmarc1" in t.lower()]
    if not dmarc_records and dom.count(".") >= 2:
        parent_dom = dom.split(".", 1)[1]
        dmarc_records = [t for t in _doh_query(f"_dmarc.{parent_dom}", "TXT") if "v=dmarc1" in t.lower()]

    dkim_records: list[str] = []
    for selector in ("resend._domainkey", "default._domainkey", "google._domainkey", "k1._domainkey"):
        found = _doh_query(f"{selector}.{dom}", "TXT")
        if found:
            dkim_records.extend(found)
            break

    score = 0
    if mx:
        score += 25
    if spf_records:
        score += 25
    if dkim_records:
        score += 25
    if dmarc_records:
        score += 25

    return {
        "domain": dom,
        "score": score,
        "mx": {"ok": bool(mx), "records": mx[:4]},
        "spf": {"ok": bool(spf_records), "records": spf_records[:2]},
        "dkim": {"ok": bool(dkim_records), "records": [r[:80] + "..." if len(r) > 80 else r for r in dkim_records[:1]]},
        "dmarc": {"ok": bool(dmarc_records), "records": dmarc_records[:2]},
    }


_DROP_TAG_WITH_BODY = {"script", "iframe", "object", "embed", "applet", "form", "svg"}
_DROP_VOID_TAGS = {"meta", "base", "link"}
_URI_ATTRS = {"href", "src", "action", "formaction", "poster", "xlink:href"}
_DANGEROUS_URI_RE = re.compile(r"^\s*(?:javascript|vbscript|data\s*:\s*text/html)\s*:", re.IGNORECASE)


class _EmailHtmlSanitizer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._out: list[str] = []
        self._skip_stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in _DROP_TAG_WITH_BODY:
            self._skip_stack.append(t)
            return
        if self._skip_stack or t in _DROP_VOID_TAGS:
            return
        clean_attrs: list[str] = []
        for k, v in attrs:
            kl = (k or "").lower().strip()
            if not kl or kl.startswith("on") or kl in {"srcdoc", "formaction"}:
                continue
            val = v or ""
            if kl in _URI_ATTRS and _DANGEROUS_URI_RE.match(val):
                continue
            if v is None:
                clean_attrs.append(kl)
            else:
                clean_attrs.append(f'{kl}="{html.escape(val, quote=True)}"')
        attr_str = (" " + " ".join(clean_attrs)) if clean_attrs else ""
        self._out.append(f"<{t}{attr_str}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in _DROP_TAG_WITH_BODY or t in _DROP_VOID_TAGS or self._skip_stack:
            return
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self._skip_stack:
            if t in self._skip_stack:
                idx = len(self._skip_stack) - 1 - self._skip_stack[::-1].index(t)
                del self._skip_stack[idx:]
            return
        if t in _DROP_VOID_TAGS:
            return
        self._out.append(f"</{t}>")

    def handle_data(self, data: str) -> None:
        if not self._skip_stack:
            self._out.append(data)

    def handle_entityref(self, name: str) -> None:
        if not self._skip_stack:
            self._out.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if not self._skip_stack:
            self._out.append(f"&#{name};")


def sanitize_email_html(raw_html: str) -> str:
    """Remove scripts, iframes, objetos, formulários e handlers inline antes de salvar/renderizar."""
    if not raw_html:
        return ""
    parser = _EmailHtmlSanitizer()
    parser.feed(raw_html)
    parser.close()
    return "".join(parser._out)
