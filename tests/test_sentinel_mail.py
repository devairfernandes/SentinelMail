import base64
import hashlib
import hmac
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from email.message import EmailMessage
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from starlette.testclient import TestClient  # noqa: E402
import db  # noqa: E402
import ui  # noqa: E402
import app as mail_app  # noqa: E402


class TestSentinelMail(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test_mail.sqlite"
        os.environ["SENTINEL_MAIL_DB"] = str(self.db_path)
        os.environ["INBOUND_WEBHOOK_SECRET"] = "test-webhook-secret"
        raw_wh_key = base64.b64encode(b"0123456789abcdef0123456789abcdef").decode("ascii")
        self.wh_secret = f"whsec_{raw_wh_key}"
        self.wh_key_bytes = b"0123456789abcdef0123456789abcdef"
        os.environ["RESEND_WEBHOOK_SECRET"] = self.wh_secret
        os.environ["ADMIN_EMAIL"] = "admin@sentineldns.net"
        os.environ["ADMIN_PASSWORD"] = "TestPass#123"
        db.init_db(self.db_path)
        self.client = TestClient(mail_app.create_app())

    def tearDown(self):
        self.tmp.cleanup()

    def _login(self, password: str = "TestPass#123"):
        r = self.client.post("/api/login", json={"email": "admin@sentineldns.net", "password": password})
        self.assertEqual(r.status_code, 200)

    def test_rendered_javascript_syntax_valid(self):
        for page_name, html_str in [("app", ui.render_app_html()), ("login", ui.render_login_html())]:
            m = re.search(r"<script>([\s\S]*?)</script>", html_str)
            self.assertIsNotNone(m, f"Missing script in {page_name}")
            js_file = Path(self.tmp.name) / f"{page_name}.js"
            js_file.write_text(m.group(1), encoding="utf-8")
            proc = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"JS syntax error in {page_name}: {proc.stderr}")

    def test_auth_inbound_rfc822_shared_mailbox_and_send(self):
        r_home = self.client.get("/", follow_redirects=False)
        self.assertEqual(r_home.status_code, 302)

        r_bad = self.client.post("/api/inbound", headers={"X-Webhook-Secret": "wrong"}, json={"recipient": "a@b.com"})
        self.assertEqual(r_bad.status_code, 401)

        raw = "From: cliente@empresa.com\r\nTo: suporte@sentineldns.net\r\nSubject: Ajuda urgente\r\nContent-Type: text/html\r\n\r\n<p>Ola <script>alert(1)</script></p>"
        r_in = self.client.post(
            "/api/v1/inbound",
            headers={"Authorization": "Bearer test-webhook-secret"},
            json={"sender": "cliente@empresa.com", "recipient": "suporte@sentineldns.net", "raw_email": raw},
        )
        self.assertEqual(r_in.status_code, 200)
        email_id = r_in.json()["email_id"]

        self._login()
        mboxes = self.client.get("/api/mailboxes").json()
        suporte_box = next(m for m in mboxes if m["address"] == "suporte@sentineldns.net")

        emails = self.client.get(f"/api/emails?mailbox_id={suporte_box['id']}&folder=inbox").json()
        self.assertEqual(len(emails), 1)

        with patch("mail_transport.send_outbound_email", return_value=(True, "Enviado via Resend (id_1)")):
            r_send = self.client.post(
                "/api/send",
                json={
                    "mailbox_id": suporte_box["id"],
                    "to": "cliente@empresa.com",
                    "subject": "Re: Ajuda urgente",
                    "body_text": "Recebido!",
                    "body_html": "<p>Recebido!</p>",
                    "attachments": [
                        {
                            "filename": "comprovante.txt",
                            "content_type": "text/plain",
                            "content_base64": base64.b64encode(b"Comprovante OK").decode("ascii"),
                        }
                    ],
                },
            )
            self.assertEqual(r_send.status_code, 200)
            sent_id = r_send.json()["email_id"]

        # Verify thread_messages links inbound + sent reply
        detail = self.client.get(f"/api/emails/{sent_id}").json()
        self.assertEqual(len(detail["thread_messages"]), 2)

    def test_antiphishing_shield_dmarc_zip_bulk_ai_and_pwa(self):
        # 1. Phishing lookalike brand attack (Sentineldns.services -> critical!)
        r_phish = self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret"},
            json={
                "sender": "Sentineldns Voice Mail <Noreply@Sentineldns.services>",
                "recipient": "security@sentineldns.net",
                "subject": "Security You've Recieved A New voice Mail.",
                "text": "Click here",
            },
        )
        phish_id = r_phish.json()["email_id"]

        # 2. Single-part ZIP DMARC report (like Google's)
        dmarc_xml = b"""<?xml version="1.0"?>
        <feedback>
          <report_metadata><org_name>google.com</org_name><report_id>123</report_id></report_metadata>
          <policy_published><domain>sentineldns.net</domain><p>quarantine</p></policy_published>
          <record>
            <row><source_ip>23.249.215.55</source_ip><count>4</count>
              <policy_evaluated><disposition>none</disposition><dkim>pass</dkim><spf>pass</spf></policy_evaluated>
            </row>
            <identifiers><header_from>sentineldns.net</header_from></identifiers>
          </record>
        </feedback>"""
        zbuf = io.BytesIO()
        with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("google!sentineldns.net!1.xml", dmarc_xml)
        msg = EmailMessage()
        msg["From"] = "noreply-dmarc-support@google.com"
        msg["To"] = "dmarc@sentineldns.net"
        msg["Subject"] = "Report domain: sentineldns.net Submitter: google.com"
        msg.set_content(zbuf.getvalue(), maintype="application", subtype="zip", filename="report.zip")

        r_dm = self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret", "Content-Type": "message/rfc822"},
            content=msg.as_bytes(),
        )
        dmarc_id = r_dm.json()["email_id"]

        self._login()

        phish_detail = self.client.get(f"/api/emails/{phish_id}").json()
        self.assertEqual(phish_detail["risk_level"], "critical")
        self.assertGreaterEqual(phish_detail["risk_score"], 85)

        # Block sender in 1 click -> moves to spam
        r_blk = self.client.post(f"/api/emails/{phish_id}/block-sender")
        self.assertEqual(r_blk.status_code, 200)
        self.assertEqual(self.client.get(f"/api/emails/{phish_id}").json()["folder"], "spam")

        # Verify DMARC decoded scorecard
        dm_detail = self.client.get(f"/api/emails/{dmarc_id}").json()
        self.assertEqual(dm_detail["risk_level"], "dmarc")
        self.assertEqual(dm_detail["dmarc_report"]["org_name"], "google.com")
        self.assertEqual(dm_detail["dmarc_report"]["pass_rate"], 100.0)

        # Bulk label + AI assist + PWA
        r_bulk = self.client.post("/api/emails/bulk", json={"ids": [dmarc_id], "action": "label", "label_id": "lbl_urgente"})
        self.assertEqual(r_bulk.status_code, 200)

        with patch("security_ai._call_free_llm", return_value=(True, "• Resumo pronto", "Groq Test")):
            r_ai = self.client.post("/api/ai/assist", json={"action": "summarize", "email_id": dmarc_id})
            self.assertEqual(r_ai.status_code, 200)
            self.assertEqual(r_ai.json()["provider"], "Groq Test")

        self.assertEqual(self.client.get("/manifest.json").status_code, 200)
        self.assertEqual(self.client.get("/sw.js").status_code, 200)

    def test_cloudflare_relay_and_resend_svix_and_v1_send(self):
        msg = EmailMessage()
        msg["From"] = "Fornecedor <fornecedor@parceiro.com>"
        msg["To"] = "contato@sentineldns.net"
        msg["Subject"] = "Nota Fiscal PDF"
        msg["Message-ID"] = "<nf-1001@parceiro.com>"
        msg.set_content("Segue nota fiscal.")
        raw_bytes = msg.as_bytes()

        ts = str(int(time.time()))
        prefix = f"v2\n{ts}\nfornecedor@parceiro.com\ncontato@sentineldns.net\n{{}}\n".encode("utf-8")
        sig = hmac.new(b"test-webhook-secret", prefix + raw_bytes, hashlib.sha256).hexdigest()

        r = self.client.post(
            "/api/inbound",
            content=raw_bytes,
            headers={
                "Content-Type": "message/rfc822",
                "x-mailflare-from": "fornecedor@parceiro.com",
                "x-mailflare-to": "contato@sentineldns.net",
                "x-mailflare-timestamp": ts,
                "x-mailflare-headers": "{}",
                "x-mailflare-signature": sig,
            },
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["action"], "accept")

        self._login()
        r_key = self.client.post("/api/api-keys", json={"name": "GeracaoEmpregos"})
        raw_api_key = r_key.json()["api_key"]

        anon_client = TestClient(mail_app.create_app())
        with patch("mail_transport.send_outbound_email", return_value=(True, "Enviado via Resend (re_tx_1)")):
            r_v1 = anon_client.post(
                "/api/v1/send",
                headers={"Authorization": f"Bearer {raw_api_key}"},
                json={"to": "candidato@teste.com", "subject": "Cadastro", "html": "<p>Oi</p>"},
            )
        self.assertEqual(r_v1.status_code, 200)

    def test_snooze_auto_rules_and_dns_health(self):
        self._login()
        # 1. Create auto-rule for DMARC reports
        r_rule = self.client.post(
            "/api/rules",
            json={
                "name": "Arquivar DMARC",
                "field": "subject",
                "pattern": "Report domain:",
                "action_folder": "archive",
                "action_label_id": "lbl_dmarc",
                "mark_read": True,
            },
        )
        self.assertEqual(r_rule.status_code, 200)

        # 2. Inbound email matching rule -> auto-archived + marked read
        r_in = self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret"},
            json={
                "sender": "noreply-dmarc-support@google.com",
                "recipient": "dmarc@sentineldns.net",
                "subject": "Report domain: sentineldns.net",
                "text": "DMARC",
            },
        )
        eid = r_in.json()["email_id"]
        detail = self.client.get(f"/api/emails/{eid}").json()
        self.assertEqual(detail["folder"], "archive")
        self.assertEqual(detail["is_read"], 1)

        # 3. Snooze to past timestamp -> stats wakes it back to inbox
        r_snz = self.client.post(f"/api/emails/{eid}/snooze", json={"until": "2020-01-01 00:00:00"})
        self.assertEqual(r_snz.status_code, 200)
        stats = self.client.get("/api/stats").json()
        self.assertGreaterEqual(stats["woken"], 1)
        self.assertEqual(self.client.get(f"/api/emails/{eid}").json()["folder"], "inbox")

        # 4. DNS Health endpoint
        fake_dns = {"domain": "sentineldns.net", "score": 100, "mx": {"ok": True, "records": []}, "spf": {"ok": True, "records": []}, "dkim": {"ok": True, "records": []}, "dmarc": {"ok": True, "records": []}}
        with patch("security_ai.check_domain_dns_health", return_value=fake_dns):
            r_dns = self.client.get("/api/domains/health")
            self.assertEqual(r_dns.status_code, 200)
            self.assertEqual(r_dns.json()[0]["score"], 100)

    def test_deleted_email_never_returns_on_resend_sync(self):
        self._login()
        fake_list = [{"id": "re_del_777", "message_id": "<del-777@example.com>"}]
        fake_parsed = {
            "sender": "bot@example.com",
            "recipient": "admin@sentineldns.net",
            "recipients": ["admin@sentineldns.net"],
            "subject": "Email para deletar",
            "message_id": "<del-777@example.com>",
            "resend_id": "re_del_777",
            "body_text": "Ola",
            "body_html": "<p>Ola</p>",
            "attachments": [],
        }
        with patch("mail_transport.list_resend_received_emails", return_value=fake_list), patch(
            "mail_transport.fetch_resend_received_email", return_value=fake_parsed
        ):
            r1 = self.client.post("/api/inbound/sync")
            self.assertEqual(r1.json()["imported"], 1)

            inb = self.client.get("/api/emails?folder=inbox").json()
            self.assertEqual(len(inb), 1)
            eid = inb[0]["id"]

            # Move to trash and empty trash permanently
            self.client.patch(f"/api/emails/{eid}", json={"folder": "trash"})
            self.client.post("/api/trash/empty", json={})
            self.assertEqual(len(self.client.get("/api/emails?folder=trash").json()), 0)

            # Re-syncing MUST NOT bring back the deleted email!
            r2 = self.client.post("/api/inbound/sync")
            self.assertEqual(r2.json()["imported"], 0)
            self.assertEqual(len(self.client.get("/api/emails?folder=inbox").json()), 0)

    def test_attachment_inline_preview_xss_guard_and_zip_download(self):
        self._login()
        mboxes = self.client.get("/api/mailboxes").json()
        mb_id = mboxes[0]["id"]
        with patch("mail_transport.send_outbound_email", return_value=(True, "ok")):
            r_send = self.client.post(
                "/api/send",
                json={
                    "mailbox_id": mb_id,
                    "to": "dest@teste.com",
                    "subject": "Multi Anexos",
                    "body_text": "Anexos",
                    "body_html": "<p>Anexos</p>",
                    "attachments": [
                        {"filename": "doc.pdf", "content_type": "application/pdf", "content_base64": base64.b64encode(b"%PDF-1.4").decode()},
                        {"filename": "page.html", "content_type": "text/html", "content_base64": base64.b64encode(b"<script>x</script>").decode()},
                    ],
                },
            )
        eid = r_send.json()["email_id"]
        atts = json.loads(self.client.get(f"/api/emails/{eid}").json()["attachments_json"])
        pdf_att = next(a for a in atts if a["filename"] == "doc.pdf")
        html_att = next(a for a in atts if a["filename"] == "page.html")

        # PDF allowed inline, HTML forced attachment (XSS guard)
        r_pdf = self.client.get(f"/api/attachments/{pdf_att['id']}?inline=1")
        self.assertIn("inline", r_pdf.headers["content-disposition"])
        r_html = self.client.get(f"/api/attachments/{html_att['id']}?inline=1")
        self.assertIn("attachment", r_html.headers["content-disposition"])

        # ZIP download bundles both attachments
        r_zip = self.client.get(f"/api/emails/{eid}/attachments.zip")
        self.assertEqual(r_zip.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(r_zip.content)) as zf:
            self.assertEqual(sorted(zf.namelist()), ["doc.pdf", "page.html"])

    def test_resend_multi_account_routing_and_429_failover(self):
        import mail_transport

        os.environ["RESEND_API_KEY"] = "re_acc1_primary"
        os.environ["RESEND_DOMAINS"] = "sentineldns.net,geracaoemprego.com"
        os.environ["RESEND_API_KEY_2"] = "re_acc2_backup"
        os.environ["RESEND_DOMAIN_2"] = "mcp.sentineldns.net"

        calls = []

        class FakeResp:
            def __init__(self, status_code, body):
                self.status_code = status_code
                self._body = body
                self.text = json.dumps(body)

            def json(self):
                return self._body

        class FakeClient:
            def __init__(self, *a, **kw):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *a):
                pass

            def post(self, url, headers=None, json=None):
                calls.append({"auth": headers["Authorization"], "payload": json})
                if headers["Authorization"] == "Bearer re_acc1_primary":
                    return FakeResp(429, {"message": "daily_quota_exceeded"})
                return FakeResp(200, {"id": "re_ok_2"})

        with patch("mail_transport.httpx.Client", FakeClient):
            ok, msg = mail_transport.send_outbound_email(
                from_addr="Geração Emprego <contato@geracaoemprego.com>",
                to_addr="cliente@teste.com",
                subject="Aviso",
                body_html="<p>Oi</p>",
            )
        self.assertTrue(ok)
        self.assertIn("failover Resend #2", msg)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1]["auth"], "Bearer re_acc2_backup")
        self.assertIn("contato@mcp.sentineldns.net", calls[1]["payload"]["from"])
        self.assertEqual(calls[1]["payload"]["reply_to"], "contato@geracaoemprego.com")

    def test_security_hardening_dmarc_replay_ratelimit_html(self):
        import gzip
        import security_ai

        # 1. DMARC XXE / DOCTYPE rejection + Zip-Bomb cap
        xxe_xml = b'<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><feedback><report_metadata><org_name>&xxe;</org_name></report_metadata></feedback>'
        self.assertIsNone(security_ai.parse_dmarc_xml_bytes(xxe_xml, "dmarc.xml"))

        huge_xml = b"<feedback>" + (b"A" * (11 * 1024 * 1024)) + b"</feedback>"
        gz_bomb = gzip.compress(huge_xml)
        self.assertIsNone(security_ai.parse_dmarc_xml_bytes(gz_bomb, "bomb.xml.gz"))

        # 2. HTML sanitizer removes script/iframe/onload/javascript:
        dirty = '<p onclick="alert(1)">Oi</p><script>alert(2)</script><iframe src="https://evil.com"></iframe><a href="javascript:alert(3)">link</a><img src="https://track.me/px.gif">'
        clean = security_ai.sanitize_email_html(dirty)
        self.assertNotIn("<script", clean.lower())
        self.assertNotIn("<iframe", clean.lower())
        self.assertNotIn("onclick", clean.lower())
        self.assertNotIn("javascript:", clean.lower())
        self.assertIn("<p>Oi</p>", clean)
        self.assertIn("https://track.me/px.gif", clean)

        # 3. Webhook replay guard + /api/v1/send rate limit
        with db.get_conn() as conn:
            self.assertTrue(db.register_webhook_event(conn, "svix:msg_unique_1"))
            self.assertFalse(db.register_webhook_event(conn, "svix:msg_unique_1"))

        self._login()
        r_key = self.client.post("/api/api-keys", json={"name": "RateTest"})
        raw_key = r_key.json()["api_key"]
        anon = TestClient(mail_app.create_app())
        with patch.dict(os.environ, {"API_SEND_RATE_LIMIT_PER_KEY": "2"}), patch(
            "mail_transport.send_outbound_email", return_value=(True, "ok")
        ):
            for _ in range(2):
                ok_r = anon.post(
                    "/api/v1/send",
                    headers={"Authorization": f"Bearer {raw_key}"},
                    json={"to": "a@b.com", "subject": "S", "html": "<p>1</p>"},
                )
                self.assertEqual(ok_r.status_code, 200)
            blocked_r = anon.post(
                "/api/v1/send",
                headers={"Authorization": f"Bearer {raw_key}"},
                json={"to": "a@b.com", "subject": "S", "html": "<p>1</p>"},
            )
            self.assertEqual(blocked_r.status_code, 429)

    def test_fts5_search_and_gmail_operators(self):
        self._login()
        self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret"},
            json={
                "sender": "Maria Silva <maria@empresa.com>",
                "recipient": "admin@sentineldns.net",
                "subject": "Currículo Geração Emprego",
                "text": "Segue documento em anexo para vaga de tecnologia.",
                "attachments": [{"filename": "cv.pdf", "content_type": "application/pdf", "data": "dGVzdA=="}],
            },
        )
        self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret"},
            json={
                "sender": "pedro@outro.com",
                "recipient": "admin@sentineldns.net",
                "subject": "Aviso simples",
                "text": "Mensagem sem arquivo.",
            },
        )

        # 1. Diacritic-insensitive FTS5 prefix query ("geracao" matches "Geração")
        r_fts = self.client.get("/api/emails?folder=inbox&q=geracao")
        self.assertEqual(r_fts.status_code, 200)
        self.assertEqual(len(r_fts.json()), 1)
        self.assertIn("Geração", r_fts.json()[0]["subject"])

        # 2. Combined operator + FTS ("from:maria has:attachment is:unread tecnologia")
        r_ops = self.client.get("/api/emails?folder=inbox&q=from:maria+has:attachment+is:unread+tecnologia")
        self.assertEqual(r_ops.status_code, 200)
        self.assertEqual(len(r_ops.json()), 1)

        # 3. has:attachment excludes message without attachment
        r_att = self.client.get("/api/emails?folder=inbox&q=has:attachment")
        self.assertEqual(len(r_att.json()), 1)
        self.assertEqual(r_att.json()[0]["subject"], "Currículo Geração Emprego")

    def test_local_shield_malware_heuristics_and_online_learning(self):
        import shield_ai

        self._login()

        # 1. Static malware scanner: double extension, disguised MZ, ZIP payload, Office macro, PDF JS
        res_ext = shield_ai.scan_attachments([{"filename": "fatura.pdf.exe", "data": b"hello"}])
        self.assertTrue(res_ext["has_malware"])
        self.assertGreaterEqual(res_ext["risk_score"], 85)

        res_mz = shield_ai.scan_attachments([{"filename": "comprovante.pdf", "data": b"MZ\x90\x00fake"}])
        self.assertTrue(res_mz["has_malware"])

        z_exe = io.BytesIO()
        with zipfile.ZipFile(z_exe, "w") as zf:
            zf.writestr("boleto.vbs", b"MsgBox 1")
        self.assertTrue(shield_ai.scan_attachments([{"filename": "docs.zip", "data": z_exe.getvalue()}])["has_malware"])

        z_macro = io.BytesIO()
        with zipfile.ZipFile(z_macro, "w") as zf:
            zf.writestr("word/vbaProject.bin", b"macro")
        self.assertTrue(shield_ai.scan_attachments([{"filename": "contrato.docx", "data": z_macro.getvalue()}])["has_malware"])

        res_pdf = shield_ai.scan_attachments([{"filename": "aviso.pdf", "data": b"%PDF-1.7 /JavaScript (alert(1))"}])
        self.assertTrue(res_pdf["has_malware"])

        # 2. Inbound disguised malware auto-quarantines to spam
        msg = EmailMessage()
        msg["From"] = "atacante@externo.example"
        msg["To"] = "admin@sentineldns.net"
        msg["Subject"] = "Boleto atualizado"
        msg.set_content("Segue arquivo.")
        msg.add_attachment(b"MZ\x90\x00payload", maintype="application", subtype="pdf", filename="boleto.pdf")
        r_mal = self.client.post(
            "/api/inbound",
            headers={"X-Webhook-Secret": "test-webhook-secret", "Content-Type": "message/rfc822"},
            content=msg.as_bytes(),
        )
        mal_id = r_mal.json()["email_id"]
        mal_detail = self.client.get(f"/api/emails/{mal_id}").json()
        self.assertEqual(mal_detail["folder"], "spam")
        self.assertEqual(mal_detail["risk_level"], "critical")
        self.assertEqual(mal_detail["ai_category"], "malware")

        # 3. SHA-256 blocklist API
        bad_payload = b"evil-sample-123"
        bad_hash = hashlib.sha256(bad_payload).hexdigest()
        r_hash = self.client.post("/api/shield/hashes", json={"sha256": bad_hash, "reason": "Trojan teste"})
        self.assertEqual(r_hash.status_code, 200)
        self.assertTrue(shield_ai.scan_attachments([{"filename": "nota.txt", "data": bad_payload}], blocked_hashes={bad_hash})["has_malware"])

        # 4. Heuristics: typosquatting + spoofed link + PT-BR Pix lure
        h_score, h_reasons = shield_ai.analyze_heuristics(
            sender_dom="sent1neldns.net",
            disp_lower="suporte",
            subject="Pix bloqueado urgente",
            body_text="Regularize seu CPF agora.",
            body_html='<a href="http://evil.example/login">https://banco.com.br</a>',
            owned_domains={"sentineldns.net"},
        )
        self.assertGreaterEqual(h_score, 80)
        self.assertTrue(any("typosquatting" in r.lower() for r in h_reasons))
        self.assertTrue(any("mascarado" in r.lower() for r in h_reasons))

        # 5. Shield status & online feedback training
        r_stat = self.client.get("/api/shield/status")
        self.assertEqual(r_stat.status_code, 200)
        self.assertEqual(r_stat.json()["ram_target_mb"], 500)
        self.assertIn("onnx", r_stat.json())

        r_fb = self.client.post("/api/shield/feedback", json={"email_id": mal_id, "label": "spam"})
        self.assertEqual(r_fb.status_code, 200)
        self.assertGreater(r_fb.json()["trained_tokens"], 0)
        r_stat2 = self.client.get("/api/shield/status").json()
        self.assertGreaterEqual(r_stat2["bayes"]["learned_spam_docs"], 1)


if __name__ == "__main__":
    unittest.main()
